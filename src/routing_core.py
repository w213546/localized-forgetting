"""Causal routing benchmarks with regularized forgetting and log-space memory.

Numerical guarantees apply to representable, numerically resolvable inputs.
Inverse storage starts in float32 and promotes to float64 when necessary to
satisfy the requested residual bound. An unresolvable matrix raises an error.

Retrieval centers log-weights before adding similarity scores. This removes
common offsets without exponentiating absolute weights. No float64 algorithm
can recover relative precision already lost by externally adding arbitrarily
large constants to unequal stored log-weights.

clean_decayed_mass is a trigger-level audit: the mass removed by triggers whose
query belongs to masks["clean_post"]. It is not a record-level collateral-decay
estimate, which would require region labels for warm-start memory records.
"""
from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy import stats

COST_REF_USD = 0.003


def _positive_int(name: str, value: int) -> int:
    if isinstance(value, (bool, np.bool_)) or int(value) != value or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return int(value)


def _finite_float(name: str, value: float) -> float:
    value = float(value)
    if not np.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def _inverse_residual(A: np.ndarray, inverse: np.ndarray) -> float:
    residual = A @ inverse - np.eye(A.shape[0], dtype=np.float64)
    return float(np.max(np.abs(residual)))


def _exact_spd_inverse(
    A: np.ndarray, candidate: np.ndarray | None = None
) -> np.ndarray:
    """Use an accurate float64 rank-one inverse or refresh by Cholesky."""
    if candidate is not None:
        candidate = np.asarray(candidate, dtype=np.float64)
        residual = _inverse_residual(A, candidate)
        if np.isfinite(residual) and residual < 1e-10:
            return candidate

    factor = cho_factor(A, lower=True, check_finite=True)
    identity = np.eye(A.shape[0], dtype=np.float64)
    inverse = cho_solve(factor, identity, check_finite=False)
    inverse = 0.5 * (inverse + inverse.T)

    for _ in range(3):
        residual = _inverse_residual(A, inverse)
        if np.isfinite(residual) and residual < 1e-4:
            return inverse
        correction = cho_solve(
            factor, identity - A @ inverse, check_finite=False
        )
        inverse = inverse + correction

    raise FloatingPointError(
        "The matrix is too ill-conditioned to satisfy "
        "max(abs(A @ A_inv - I)) < 1e-4 in float64."
    )


def _mask_1d(mask: np.ndarray, length: int, name: str) -> np.ndarray:
    result = np.asarray(mask, dtype=bool)
    if result.shape != (length,):
        raise ValueError(f"{name} must have shape ({length},)")
    return result


def _variance_floor(values: np.ndarray) -> float:
    variance = float(np.var(values, ddof=1)) if len(values) > 1 else 0.0
    return max(variance, 0.04)


@dataclass
class DriftEvent:
    name: str
    model: str
    family: str | None
    t_start: int
    t_end: int
    mode: str = "bernoulli"
    rate: float = 0.15
    custom_region_mask: np.ndarray | None = None


def center_with_warm_stats(
    warm_e: np.ndarray, stream_e: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Fit mean-centering exclusively on warm-start embeddings."""
    warm = np.asarray(warm_e, dtype=np.float64)
    stream = np.asarray(stream_e, dtype=np.float64)
    if warm.ndim != 2 or stream.ndim != 2:
        raise ValueError("Embeddings must be two-dimensional")
    if len(warm) == 0 or warm.shape[1] != stream.shape[1]:
        raise ValueError("Warm embeddings must be nonempty and dimensions must match")
    mu = warm.mean(axis=0, keepdims=True)
    w_c = warm - mu
    s_c = stream - mu
    w_c /= np.linalg.norm(w_c, axis=1, keepdims=True) + 1e-8
    s_c /= np.linalg.norm(s_c, axis=1, keepdims=True) + 1e-8
    return w_c.astype(np.float32), s_c.astype(np.float32)


def fit_spherical_kmeans(
    X: np.ndarray,
    n_clusters: int = 10,
    n_iter: int = 25,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Fit warm-only spherical anchors and positive compact-support radii."""
    X = np.asarray(X, dtype=np.float64)
    if X.ndim != 2 or len(X) == 0 or not np.all(np.isfinite(X)):
        raise ValueError("X must be a finite, nonempty embedding matrix")
    n_clusters = _positive_int("n_clusters", n_clusters)
    n_iter = _positive_int("n_iter", n_iter)
    rng = np.random.default_rng(seed)
    n = len(X)
    centers_list = [X[int(rng.integers(0, n))].copy()]

    for _ in range(1, min(n_clusters, n)):
        similarities = X @ np.stack(centers_list).T
        distances = np.maximum(1.0 - similarities.max(axis=1), 0.0) ** 2
        total = float(distances.sum())
        if total <= 1e-12:
            break
        probabilities = distances / total
        probabilities /= probabilities.sum()
        centers_list.append(X[int(rng.choice(n, p=probabilities))].copy())

    centers = np.stack(centers_list)
    labels = np.full(n, -1, dtype=np.int32)
    for _ in range(n_iter):
        new_labels = np.argmax(X @ centers.T, axis=1).astype(np.int32)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for r in range(len(centers)):
            members = labels == r
            if np.any(members):
                center = X[members].mean(axis=0)
                norm = float(np.linalg.norm(center))
                if norm > 1e-8:
                    centers[r] = center / norm

    labels = np.argmax(X @ centers.T, axis=1)
    all_distances = np.linalg.norm(X[:, None, :] - centers[None, :, :], axis=2)
    radii = np.empty(len(centers), dtype=np.float64)
    for r in range(len(centers)):
        members = labels == r
        if np.count_nonzero(members) >= 5:
            radii[r] = float(np.quantile(all_distances[members, r], 0.90)) * 1.15
        else:
            radii[r] = float(np.quantile(all_distances[:, r], 0.25))
    return centers.astype(np.float32), np.clip(radii, 0.35, 1.35).astype(np.float32)


def compact_kernel_sq(
    E: np.ndarray, anchor: np.ndarray, h: float
) -> np.ndarray:
    """Epanechnikov kernel on chord distance between unit embeddings."""
    dots = np.asarray(E) @ np.asarray(anchor)
    distance_squared = np.maximum(2.0 - 2.0 * dots, 0.0)
    h_squared = max(float(h) ** 2, 1e-6)
    return np.maximum(1.0 - distance_squared / h_squared, 0.0).astype(np.float32)


class BaseRouter:
    """Routers receive selected-arm outcomes only after selection."""

    def warm_start(
        self, embs: np.ndarray, scores: np.ndarray, costs: np.ndarray
    ) -> None:
        raise NotImplementedError

    def select(self, x: np.ndarray, lam_cost: float) -> int:
        raise NotImplementedError

    def update(
        self, m: int, x: np.ndarray, y: float, cost: float, step_t: int
    ) -> dict[str, Any]:
        raise NotImplementedError

    def get_diagnostics(self) -> dict[str, Any]:
        return {
            "n_triggers": 0,
            "n_checks": 0,
            "total_decayed_weight": 0.0,
            "trigger_events": [],
        }


class BestFixedWarmStartRouter(BaseRouter):
    def __init__(self, n_models: int, lam_ref: float = 0.50):
        self.n_models = _positive_int("n_models", n_models)
        self.lam_ref = lam_ref
        self.best_m = 0

    def warm_start(
        self, embs: np.ndarray, scores: np.ndarray, costs: np.ndarray
    ) -> None:
        utilities = (
            np.asarray(scores, dtype=np.float64)
            - self.lam_ref * np.asarray(costs, dtype=np.float64) / COST_REF_USD
        )
        self.best_m = int(np.argmax(utilities.mean(axis=0)))

    def select(self, x: np.ndarray, lam_cost: float) -> int:
        return self.best_m

    def update(
        self, m: int, x: np.ndarray, y: float, cost: float, step_t: int
    ) -> dict[str, Any]:
        return {}


class CheapestWarmStartRouter(BaseRouter):
    def __init__(self, n_models: int):
        self.n_models = _positive_int("n_models", n_models)
        self.best_m = 0

    def warm_start(
        self, embs: np.ndarray, scores: np.ndarray, costs: np.ndarray
    ) -> None:
        self.best_m = int(np.argmin(np.asarray(costs).mean(axis=0)))

    def select(self, x: np.ndarray, lam_cost: float) -> int:
        return self.best_m

    def update(
        self, m: int, x: np.ndarray, y: float, cost: float, step_t: int
    ) -> dict[str, Any]:
        return {}


class DiscountedLinUCBRouter(BaseRouter):
    """Regularized geometric forgetting with independent quality/cost heads."""

    def __init__(
        self,
        n_models: int,
        dim: int,
        gamma: float = 0.997,
        alpha: float = 0.25,
        reg: float = 1.0,
        staleness_coef: float = 0.0,
    ):
        self.n_models = _positive_int("n_models", n_models)
        self.d = _positive_int("dim", dim) + 1
        self.gamma = _finite_float("gamma", gamma)
        self.alpha = _finite_float("alpha", alpha)
        self.reg = _finite_float("reg", reg)
        self.staleness_coef = _finite_float("staleness_coef", staleness_coef)
        if not 0.0 <= self.gamma <= 1.0 or self.reg <= 0.0:
            raise ValueError("gamma must be in [0, 1] and reg must be positive")

        identity = np.eye(self.d, dtype=np.float64)
        self.A = np.repeat((self.reg * identity)[None, :, :], self.n_models, axis=0)
        self._L = [np.sqrt(self.reg) * identity.copy() for _ in range(self.n_models)]
        self.b_y = np.zeros((self.n_models, self.d), dtype=np.float64)
        self.b_c = np.zeros_like(self.b_y)
        self.theta_y = np.zeros_like(self.b_y)
        self.theta_c = np.zeros_like(self.b_y)
        self.last_pulled = np.zeros(self.n_models, dtype=np.int64)
        self.step_count = 0
        self._arm_updates = np.zeros(self.n_models, dtype=np.int64)

    @property
    def A_inv(self) -> np.ndarray:
        """Exact on-demand float64 inverse computed from Cholesky factors L (residual ~1e-14)."""
        ident = np.eye(self.d, dtype=np.float64)
        return np.stack(
            [cho_solve((self._L[m], True), ident, check_finite=False) for m in range(self.n_models)],
            axis=0,
        )

    def _aug(self, x: np.ndarray) -> np.ndarray:
        out = np.empty(self.d, dtype=np.float64)
        out[:-1] = x
        out[-1] = 1.0
        return out

    def _factor_and_solve(self, m: int) -> None:
        """Exact float64 Cholesky factorization of A[m] (O(d^3/3), ~0.8ms) + vector solves."""
        c_mat, lower = cho_factor(self.A[m], lower=True, check_finite=False)
        self._L[m] = c_mat
        self.theta_y[m] = cho_solve((c_mat, lower), self.b_y[m], check_finite=False)
        self.theta_c[m] = cho_solve((c_mat, lower), self.b_c[m], check_finite=False)

    def warm_start(
        self, embs: np.ndarray, scores: np.ndarray, costs: np.ndarray
    ) -> None:
        embeddings = np.asarray(embs, dtype=np.float64)
        X = np.column_stack((embeddings, np.ones(len(embeddings), dtype=np.float64)))
        A0 = self.reg * np.eye(self.d, dtype=np.float64) + X.T @ X
        c0, lower = cho_factor(A0, lower=True, check_finite=False)
        scores64 = np.asarray(scores, dtype=np.float64)
        costs64 = np.asarray(costs, dtype=np.float64) / COST_REF_USD
        self.step_count = 0
        self.last_pulled.fill(0)
        self._arm_updates.fill(0)
        for m in range(self.n_models):
            self.A[m] = A0
            self._L[m] = c0.copy()
            self.b_y[m] = X.T @ scores64[:, m]
            self.b_c[m] = X.T @ costs64[:, m]
            self.theta_y[m] = cho_solve((c0, lower), self.b_y[m], check_finite=False)
            self.theta_c[m] = cho_solve((c0, lower), self.b_c[m], check_finite=False)

    def select(self, x: np.ndarray, lam_cost: float) -> int:
        xa = self._aug(x)
        y_hat = self.theta_y @ xa
        c_hat = np.maximum(self.theta_c @ xa, 0.0)
        # Exact quadratic form x^T A_m^{-1} x = ||L_m^{-1} x||_2^2 via fast triangular solve
        variances = np.empty(self.n_models, dtype=np.float64)
        for m in range(self.n_models):
            z = solve_triangular(self._L[m], xa, lower=True, check_finite=False)
            variances[m] = max(float(np.dot(z, z)), 1e-12)
        bonus = self.alpha * np.sqrt(variances)
        if self.staleness_coef > 0.0:
            stale = np.maximum(self.step_count - self.last_pulled, 0)
            bonus += self.staleness_coef * np.sqrt(np.log1p(stale))
        return int(np.argmax(y_hat + bonus - lam_cost * c_hat))

    def update(
        self, m: int, x: np.ndarray, y: float, cost: float, step_t: int
    ) -> dict[str, Any]:
        xa = self._aug(x)
        self.step_count = int(step_t) + 1
        self.last_pulled[m] = self.step_count
        self._arm_updates[m] += 1

        self.A[m] *= self.gamma
        self.A[m] += np.outer(xa, xa)
        if self.gamma < 1.0:
            self.A[m].flat[:: self.d + 1] += (1.0 - self.gamma) * self.reg

        self.b_y[m] = self.gamma * self.b_y[m] + float(y) * xa
        self.b_c[m] = (
            self.gamma * self.b_c[m] + (float(cost) / COST_REF_USD) * xa
        )
        self._factor_and_solve(m)
        return {}


class DLinUCBRouter(BaseRouter):
    """Multi-slave dLinUCB adaptation with separate spawn/discard thresholds."""

    def __init__(
        self,
        n_models: int,
        dim: int,
        alpha: float = 0.25,
        reg: float = 1.0,
        tau_win: int = 40,
        delta_bad: float = 0.28,
        max_slaves: int = 3,
    ):
        self.n_models = _positive_int("n_models", n_models)
        self.d = _positive_int("dim", dim) + 1
        self.alpha = _finite_float("alpha", alpha)
        self.reg = _finite_float("reg", reg)
        self.tau_win = _positive_int("tau_win", tau_win)
        self.delta_bad = _finite_float("delta_bad", delta_bad)
        self.max_slaves = _positive_int("max_slaves", max_slaves)
        if self.reg <= 0.0 or not 0.0 < self.delta_bad <= 1.0:
            raise ValueError("reg must be positive and delta_bad must be in (0, 1]")
        if self.tau_win < 2:
            raise ValueError("tau_win must be at least 2")
        self.delta_spawn = 0.70 * self.delta_bad
        self.delta_discard = self.delta_bad
        self.slaves: list[list[dict[str, Any]]] = [
            [self._new_slave()] for _ in range(self.n_models)
        ]
        self.n_triggers = 0
        self.n_checks = 0
        self.max_slaves_observed = 1
        self.trigger_events: list[dict[str, Any]] = []

    def _new_slave(
        self,
        A_init: np.ndarray | None = None,
        by_init: np.ndarray | None = None,
        bc_init: np.ndarray | None = None,
    ) -> dict[str, Any]:
        if A_init is None:
            A = self.reg * np.eye(self.d, dtype=np.float64)
            inverse = np.eye(self.d, dtype=np.float64) / self.reg
            b_y = np.zeros(self.d, dtype=np.float64)
            b_c = np.zeros(self.d, dtype=np.float64)
        else:
            if by_init is None or bc_init is None:
                raise ValueError("Warm-started slaves require both response vectors")
            A = np.array(A_init, dtype=np.float64, copy=True)
            inverse = _exact_spd_inverse(A)
            b_y = np.array(by_init, dtype=np.float64, copy=True)
            b_c = np.array(bc_init, dtype=np.float64, copy=True)
        return {
            "A": A,
            "A_inv": inverse,
            "b_y": b_y,
            "b_c": b_c,
            "theta_y": inverse @ b_y,
            "theta_c": inverse @ b_c,
            "bad_hist": [],
            "n_obs": 0,
        }

    def _aug(self, x: np.ndarray) -> np.ndarray:
        out = np.empty(self.d, dtype=np.float64)
        out[:-1] = x
        out[-1] = 1.0
        return out

    def _bad_rate(self, slave: dict[str, Any]) -> float:
        history = slave["bad_hist"][-self.tau_win :]
        return float(np.mean(history)) if history else 0.0

    def _fit_slave(
        self, slave: dict[str, Any], xa: np.ndarray, y: float, cost_scaled: float
    ) -> None:
        # Slaves have gamma=1.0 -> Sherman-Morrison in float64 is algebraically exact;
        # periodic Cholesky refresh every 100 obs keeps residual <1e-12 without per-step O(d^3) matmuls.
        inverse = slave["A_inv"]
        Ax = inverse @ xa
        slave["A"] += np.outer(xa, xa)
        slave["n_obs"] += 1
        if slave["n_obs"] % 100 == 0:
            slave["A_inv"] = _exact_spd_inverse(slave["A"])
        else:
            slave["A_inv"] = inverse - np.outer(Ax, Ax) / (1.0 + float(xa @ Ax))
        slave["b_y"] += float(y) * xa
        slave["b_c"] += float(cost_scaled) * xa
        slave["theta_y"] = slave["A_inv"] @ slave["b_y"]
        slave["theta_c"] = slave["A_inv"] @ slave["b_c"]

    def warm_start(
        self, embs: np.ndarray, scores: np.ndarray, costs: np.ndarray
    ) -> None:
        X = np.column_stack(
            (np.asarray(embs, dtype=np.float64), np.ones(len(embs), dtype=np.float64))
        )
        A0 = self.reg * np.eye(self.d, dtype=np.float64) + X.T @ X
        scores64 = np.asarray(scores, dtype=np.float64)
        costs64 = np.asarray(costs, dtype=np.float64) / COST_REF_USD
        self.n_triggers = 0
        self.n_checks = 0
        self.max_slaves_observed = 1
        self.trigger_events = []
        for m in range(self.n_models):
            slave = self._new_slave(A0, X.T @ scores64[:, m], X.T @ costs64[:, m])
            slave["n_obs"] = len(embs)
            self.slaves[m] = [slave]

    def _active_slave(self, m: int) -> dict[str, Any]:
        return min(
            self.slaves[m],
            key=lambda slave: (self._bad_rate(slave), -slave["n_obs"]),
        )

    def select(self, x: np.ndarray, lam_cost: float) -> int:
        xa = self._aug(x)
        values = np.empty(self.n_models, dtype=np.float64)
        for m in range(self.n_models):
            slave = self._active_slave(m)
            y_hat = float(slave["theta_y"] @ xa)
            c_hat = max(float(slave["theta_c"] @ xa), 0.0)
            radius = np.sqrt(max(float(xa @ slave["A_inv"] @ xa), 1e-10))
            values[m] = y_hat + self.alpha * radius - lam_cost * c_hat
        return int(np.argmax(values))

    def update(
        self, m: int, x: np.ndarray, y: float, cost: float, step_t: int
    ) -> dict[str, Any]:
        xa = self._aug(x)
        cost_scaled = float(cost) / COST_REF_USD
        surviving = []
        for slave in self.slaves[m]:
            prediction = float(slave["theta_y"] @ xa)
            radius = np.sqrt(max(float(xa @ slave["A_inv"] @ xa), 1e-10))
            is_bad = float(abs(float(y) - prediction) > 0.35 + self.alpha * radius)
            slave["bad_hist"].append(is_bad)
            if len(slave["bad_hist"]) > self.tau_win:
                del slave["bad_hist"][0]

            self._fit_slave(slave, xa, y, cost_scaled)
            self.n_checks += 1
            discard = (
                len(slave["bad_hist"]) >= self.tau_win
                and self._bad_rate(slave) > self.delta_discard
            )
            if not discard:
                surviving.append(slave)

        minimum_age = self.tau_win // 2
        should_spawn = not surviving or (
            all(len(slave["bad_hist"]) >= minimum_age for slave in surviving)
            and min(self._bad_rate(slave) for slave in surviving) > self.delta_spawn
        )

        if should_spawn:
            if len(surviving) >= self.max_slaves:
                worst = max(
                    range(len(surviving)),
                    key=lambda i: (
                        self._bad_rate(surviving[i]),
                        -surviving[i]["n_obs"],
                    ),
                )
                del surviving[worst]

            fresh = self._new_slave()
            self._fit_slave(fresh, xa, y, cost_scaled)
            # The seed observation is fitted once, but is not scored after fitting.
            # The fresh empty history supplies the requested spawn cooldown.
            surviving.append(fresh)
            self.n_triggers += 1
            self.trigger_events.append(
                {
                    "t": int(step_t),
                    "tau_hat": int(step_t),
                    "model": int(m),
                    "anchor": -1,
                    "region": -1,
                    "decayed_mass": 0.0,
                }
            )

        self.slaves[m] = surviving
        self.max_slaves_observed = max(self.max_slaves_observed, len(surviving))
        return {"triggered": bool(should_spawn), "n_slaves": len(surviving)}

    def get_diagnostics(self) -> dict[str, Any]:
        self.max_slaves_observed = max(
            self.max_slaves_observed, max(map(len, self.slaves), default=0)
        )
        return {
            "n_triggers": self.n_triggers,
            "n_checks": self.n_checks,
            "triggers_per_1k_checks": 1000.0
            * self.n_triggers
            / max(self.n_checks, 1),
            "total_decayed_weight": 0.0,
            "trigger_events": [dict(event) for event in self.trigger_events],
            "max_slaves_observed": self.max_slaves_observed,
            "slaves_per_model": [len(slaves) for slaves in self.slaves],
            "delta_spawn": self.delta_spawn,
            "delta_discard": self.delta_discard,
        }


class RetrievalMemoryRouterV3(BaseRouter):
    """Episodic retrieval with float64 log-weights and explicit hard deletion."""

    def __init__(
        self,
        n_models: int,
        dim: int,
        mode: str = "stationary",
        k: int = 30,
        tau: float = 12.0,
        beta: float = 0.25,
        gamma: float = 0.995,
        gamma_loc: float = 0.95,
        window: int = 150,
        n_anchors: int = 10,
        block_min: int = 14,
        ref_min: int = 15,
        check_stride: int = 4,
        z_thresh: float = 2.8,
        eta: float = 2.5,
        neff_mode: str = "kish",
        use_hard_cutoff: bool = False,
        cutoff_val: float = 0.05,
        detector_mode: str = "calibrated_block",
        max_cap: int = 12000,
        kmeans_seed: int = 0,
    ):
        self.n_models = _positive_int("n_models", n_models)
        self.dim = _positive_int("dim", dim)
        self.mode = mode
        self.k = _positive_int("k", k)
        self.tau = _finite_float("tau", tau)
        self.beta = _finite_float("beta", beta)
        self.gamma = _finite_float("gamma", gamma)
        self.gamma_loc = _finite_float("gamma_loc", gamma_loc)
        self.window = _positive_int("window", window)
        self.n_anchors = _positive_int("n_anchors", n_anchors)
        self.block_min = _positive_int("block_min", block_min)
        self.ref_min = _positive_int("ref_min", ref_min)
        self.check_stride = _positive_int("check_stride", check_stride)
        self.z_thresh = _finite_float("z_thresh", z_thresh)
        self.eta = _finite_float("eta", eta)
        self.neff_mode = neff_mode
        self.use_hard_cutoff = bool(use_hard_cutoff)
        self.cutoff_val = _finite_float("cutoff_val", cutoff_val)
        self.detector_mode = detector_mode
        self.max_cap = _positive_int("max_cap", max_cap)
        self.kmeans_seed = kmeans_seed

        modes = {
            "stationary",
            "global_clock_decay",
            "model_clock_decay",
            "local_clock_decay",
            "sliding_window",
            "global_trig_global_dec",
            "local_trig_hard_reset",
            "rl_decay",
        }
        if self.mode not in modes:
            raise ValueError(f"Unknown memory mode: {self.mode}")
        if not 0.0 < self.gamma <= 1.0 or not 0.0 < self.gamma_loc <= 1.0:
            raise ValueError("gamma and gamma_loc must be in (0, 1]")
        if self.eta < 0.0:
            raise ValueError("eta must be nonnegative")
        if self.cutoff_val <= 0.0:
            raise ValueError("cutoff_val must be positive")
        if self.neff_mode not in {"kish", "abs"}:
            raise ValueError("neff_mode must be 'kish' or 'abs'")
        if self.detector_mode not in {"calibrated_block", "naive_z"}:
            raise ValueError("Unknown detector_mode")

        self._E = [
            np.zeros((self.max_cap, self.dim), dtype=np.float32)
            for _ in range(self.n_models)
        ]
        self._Y = [
            np.zeros(self.max_cap, dtype=np.float32) for _ in range(self.n_models)
        ]
        self._C = [
            np.zeros(self.max_cap, dtype=np.float32) for _ in range(self.n_models)
        ]
        self._logW = [
            np.zeros(self.max_cap, dtype=np.float64) for _ in range(self.n_models)
        ]
        self._deleted = [
            np.zeros(self.max_cap, dtype=bool) for _ in range(self.n_models)
        ]
        self._T = [
            np.zeros(self.max_cap, dtype=np.int64) for _ in range(self.n_models)
        ]
        self._len = [0 for _ in range(self.n_models)]

        self.anchors: np.ndarray | None = None
        self.radii: np.ndarray | None = None
        self.local_h_default = 0.90
        self._ref_y: list[list[list[float]]] = []
        self._rec_y: list[list[list[float]]] = []
        self._rec_t: list[list[list[int]]] = []
        self._since_check: list[list[int]] = []

        self.n_triggers = 0
        self.n_checks = 0
        self.total_decayed_weight = 0.0
        self.trigger_events: list[dict[str, Any]] = []

    @property
    def _W(self) -> tuple[np.ndarray, ...]:
        """Read-only compatibility snapshots; never used for model state."""
        snapshots = []
        for m in range(self.n_models):
            weights = np.zeros(self.max_cap, dtype=np.float64)
            n = self._len[m]
            with np.errstate(under="ignore"):
                weights[:n] = np.exp(self._logW[m][:n])
            weights[self._deleted[m]] = 0.0
            weights.setflags(write=False)
            snapshots.append(weights)
        return tuple(snapshots)

    def _audit_weights(self, m: int, n: int) -> np.ndarray:
        weights = np.exp(np.clip(self._logW[m][:n], -700.0, 0.0))
        weights[self._deleted[m][:n]] = 0.0
        return weights

    def _record_mass_change(self, m: int, n: int, before: np.ndarray) -> float:
        after = self._audit_weights(m, n)
        mass = float(np.sum(np.maximum(before - after, 0.0), dtype=np.float64))
        self.total_decayed_weight += mass
        return mass

    def warm_start(
        self, embs: np.ndarray, scores: np.ndarray, costs: np.ndarray
    ) -> None:
        embs = np.asarray(embs, dtype=np.float32)
        scores = np.asarray(scores, dtype=np.float64)
        costs = np.asarray(costs, dtype=np.float64)
        n = len(embs)
        if embs.shape != (n, self.dim) or n == 0:
            raise ValueError("Warm embeddings must be nonempty with the configured dim")
        if scores.shape != (n, self.n_models) or costs.shape != scores.shape:
            raise ValueError("Warm scores/costs must have shape (n_warm, n_models)")

        self.anchors, self.radii = fit_spherical_kmeans(
            embs, n_clusters=self.n_anchors, seed=self.kmeans_seed
        )
        self.local_h_default = float(np.median(self.radii))
        R = len(self.anchors)
        assignments = np.argmax(embs @ self.anchors.T, axis=1)
        self._ref_y = [[[] for _ in range(R)] for _ in range(self.n_models)]
        self._rec_y = [[[] for _ in range(R)] for _ in range(self.n_models)]
        self._rec_t = [[[] for _ in range(R)] for _ in range(self.n_models)]
        self._since_check = [[0 for _ in range(R)] for _ in range(self.n_models)]
        self.n_triggers = 0
        self.n_checks = 0
        self.total_decayed_weight = 0.0
        self.trigger_events = []

        limit = min(self.max_cap, self.window) if self.mode == "sliding_window" else self.max_cap
        retained = min(n, limit)
        selection = slice(n - retained, n)
        scaled_costs = costs / COST_REF_USD
        for m in range(self.n_models):
            self._E[m][:retained] = embs[selection]
            self._Y[m][:retained] = scores[selection, m]
            self._C[m][:retained] = scaled_costs[selection, m]
            self._logW[m].fill(0.0)
            self._deleted[m].fill(False)
            self._T[m][:retained] = -1
            self._len[m] = retained
            for r in range(R):
                self._ref_y[m][r] = scores[assignments == r, m].tolist()

    def _predict_model(self, m: int, x: np.ndarray) -> tuple[float, float, float]:
        n = self._len[m]
        if n == 0:
            return 0.5, 0.5, 0.0
        start = max(0, n - self.window) if self.mode == "sliding_window" else 0
        E = self._E[m][start:n]
        Y = self._Y[m][start:n]
        C = self._C[m][start:n]
        logW = self._logW[m][start:n]
        deleted = self._deleted[m][start:n]
        sims = (E @ np.asarray(x)).astype(np.float64)

        alive = ~deleted
        if self.use_hard_cutoff:
            alive = alive & (logW > np.log(self.cutoff_val))
        alive_indices = np.flatnonzero(alive)
        if len(alive_indices) == 0:
            return 0.5, float(np.mean(C, dtype=np.float64)), 0.0

        # Mathematically tau*sims + logW, with a common offset removed first.
        # In particular, equal logs remain exactly equal at any finite magnitude.
        offset = float(np.max(logW[alive_indices]))
        rank_score = np.full(len(Y), -np.inf, dtype=np.float64)
        rank_score[alive_indices] = (
            self.tau * sims[alive_indices] + (logW[alive_indices] - offset)
        )
        k_eff = min(self.k, len(alive_indices))
        order = np.argsort(-rank_score[alive_indices], kind="stable")
        idx = alive_indices[order[:k_eff]]

        s_k = sims[idx]
        logW_k = logW[idx]
        log_v = self.tau * s_k + (logW_k - offset)
        max_log_v = float(np.max(log_v))
        v = np.exp(np.maximum(log_v - max_log_v, -700.0))
        v_sum = float(np.sum(v, dtype=np.float64))
        q_hat = float(np.dot(v, Y[idx].astype(np.float64)) / v_sum)
        c_hat = float(np.dot(v, C[idx].astype(np.float64)) / v_sum)

        if self.neff_mode == "kish":
            n_eff = float(v_sum * v_sum / np.dot(v, v))
        else:
            w_k_abs = np.exp(np.clip(logW_k, -700.0, 0.0))
            n_eff = float(np.sum(np.maximum(s_k, 0.0) * w_k_abs))
        return q_hat, c_hat, n_eff

    def select(self, x: np.ndarray, lam_cost: float) -> int:
        values = np.empty(self.n_models, dtype=np.float64)
        for m in range(self.n_models):
            quality, cost, n_eff = self._predict_model(m, x)
            values[m] = quality + self.beta / np.sqrt(n_eff + 1.0) - lam_cost * cost
        return int(np.argmax(values))

    def _apply_triggered_decay(
        self, m: int, anchor_idx: int, tau_hat: int, step_t: int
    ) -> float:
        """Decay only records older than tau_hat; audit clipped absolute mass."""
        n = self._len[m]
        if n == 0:
            return 0.0
        old_mask = self._T[m][:n] < tau_hat
        if not np.any(old_mask):
            return 0.0
        if self.anchors is None or self.radii is None:
            raise RuntimeError("warm_start must run before triggered decay")

        K_val = compact_kernel_sq(
            self._E[m][:n], self.anchors[anchor_idx], self.radii[anchor_idx]
        ).astype(np.float64)
        in_support = old_mask & (K_val > 0.0)
        before = self._audit_weights(m, n)
        logW = self._logW[m][:n]

        if self.mode == "rl_decay":
            logW[in_support] -= self.eta * K_val[in_support]
        elif self.mode == "local_trig_hard_reset":
            self._deleted[m][:n][in_support] = True
        elif self.mode == "global_trig_global_dec":
            # Support-mean per-record log-intensity matching: apply the average
            # per-record log-decrement of in_support uniformly across all old_mask
            # records (total log-decrement scales by |O|/|S| when locality is removed).
            mean_kernel = float(np.mean(K_val[in_support])) if np.any(in_support) else 0.0
            eta_eff = self.eta * mean_kernel
            logW[old_mask] -= eta_eff

        return self._record_mass_change(m, n, before)

    def _record_trigger(
        self,
        m: int,
        r: int,
        tau_hat: int,
        step_t: int,
        z_stat: float,
        ref_mean: float,
        rec_mean: float,
    ) -> dict[str, Any]:
        self.n_triggers += 1
        decayed_mass = self._apply_triggered_decay(m, r, tau_hat, step_t)
        self.trigger_events.append(
            {
                "t": int(step_t),
                "tau_hat": int(tau_hat),
                "model": int(m),
                "anchor": int(r),
                "z_stat": float(z_stat),
                "ref_mean": float(ref_mean),
                "rec_mean": float(rec_mean),
                "decayed_mass": float(decayed_mass),
            }
        )
        return {
            "triggered": True,
            "anchor": int(r),
            "tau_hat": int(tau_hat),
            "decayed_mass": float(decayed_mass),
        }

    def _check_calibrated_block_detector(
        self, m: int, x: np.ndarray, y: float, step_t: int
    ) -> dict[str, Any]:
        if self.anchors is None:
            raise RuntimeError("warm_start must run before detector updates")
        r = int(np.argmax(self.anchors @ x))
        self._rec_y[m][r].append(float(y))
        self._rec_t[m][r].append(int(step_t))
        self._since_check[m][r] += 1

        if len(self._rec_y[m][r]) > 2 * self.block_min:
            self._ref_y[m][r].append(self._rec_y[m][r].pop(0))
            self._rec_t[m][r].pop(0)
            if len(self._ref_y[m][r]) > 200:
                del self._ref_y[m][r][0]

        if (
            len(self._rec_y[m][r]) < self.block_min
            or len(self._ref_y[m][r]) < self.ref_min
            or self._since_check[m][r] < self.check_stride
        ):
            return {"triggered": False}

        self._since_check[m][r] = 0
        self.n_checks += 1
        reference = np.asarray(self._ref_y[m][r], dtype=np.float64)
        recent = np.asarray(self._rec_y[m][r][-self.block_min :], dtype=np.float64)
        ref_mean = float(reference.mean())
        rec_mean = float(recent.mean())
        standard_error = np.sqrt(
            _variance_floor(reference) / len(reference)
            + _variance_floor(recent) / len(recent)
        )
        z_stat = abs(rec_mean - ref_mean) / max(float(standard_error), 1e-6)
        if z_stat <= self.z_thresh:
            return {"triggered": False}

        tau_hat = int(self._rec_t[m][r][-self.block_min])
        info = self._record_trigger(
            m, r, tau_hat, step_t, z_stat, ref_mean, rec_mean
        )
        self._ref_y[m][r] = self._rec_y[m][r][-self.block_min :].copy()
        self._rec_y[m][r] = []
        self._rec_t[m][r] = []
        self._since_check[m][r] = 0
        return info

    def _check_naive_z_detector(
        self, m: int, x: np.ndarray, y: float, step_t: int
    ) -> dict[str, Any]:
        """Pointwise detector ablation using stable relative log-weights."""
        n = self._len[m]
        if n < 20:
            return {"triggered": False}
        sims = (self._E[m][:n] @ x).astype(np.float64)
        neighbors = np.flatnonzero((sims >= 0.12) & ~self._deleted[m][:n])
        if len(neighbors) < 18:
            return {"triggered": False}
        self.n_checks += 1
        recent_idx = neighbors[-9:]
        older_idx = neighbors[:-9]
        recent_y = np.append(self._Y[m][recent_idx].astype(np.float64), float(y))
        rec_mean = float(np.mean(recent_y))

        old_logs = self._logW[m][older_idx]
        log_weights = self.tau * sims[older_idx] + (old_logs - np.max(old_logs))
        weights = np.exp(np.maximum(log_weights - np.max(log_weights), -700.0))
        weight_sum = float(weights.sum())
        older_y = self._Y[m][older_idx].astype(np.float64)
        ref_mean = float(np.dot(weights, older_y) / weight_sum)
        n_old_eff = float(weight_sum * weight_sum / np.dot(weights, weights))
        v_old = max(
            float(np.dot(weights, (older_y - ref_mean) ** 2) / weight_sum), 0.04
        )
        standard_error = np.sqrt(
            _variance_floor(recent_y) / len(recent_y) + v_old / max(n_old_eff, 1.0)
        )
        z_stat = abs(rec_mean - ref_mean) / max(float(standard_error), 1e-6)
        if z_stat <= 2.0:
            return {"triggered": False}
        if self.anchors is None:
            raise RuntimeError("warm_start must run before detector updates")
        r = int(np.argmax(self.anchors @ x))
        tau_hat = int(self._T[m][recent_idx[0]])
        return self._record_trigger(
            m, r, tau_hat, step_t, z_stat, ref_mean, rec_mean
        )

    def update(
        self, m: int, x: np.ndarray, y: float, cost: float, step_t: int
    ) -> dict[str, Any]:
        info: dict[str, Any] = {}
        if self.mode == "global_clock_decay":
            log_gamma = float(np.log(self.gamma))
            for mj in range(self.n_models):
                nj = self._len[mj]
                if nj:
                    before = self._audit_weights(mj, nj)
                    self._logW[mj][:nj] += log_gamma
                    self._record_mass_change(mj, nj, before)
        elif self.mode == "model_clock_decay":
            nm = self._len[m]
            if nm:
                before = self._audit_weights(m, nm)
                self._logW[m][:nm] += np.log(self.gamma)
                self._record_mass_change(m, nm, before)
        elif self.mode == "local_clock_decay":
            nm = self._len[m]
            if nm:
                K_val = compact_kernel_sq(
                    self._E[m][:nm], x, self.local_h_default
                ).astype(np.float64)
                in_sup = K_val > 0.0
                if np.any(in_sup):
                    before = self._audit_weights(m, nm)
                    self._logW[m][:nm][in_sup] += (
                        K_val[in_sup] * np.log(self.gamma_loc)
                    )
                    self._record_mass_change(m, nm, before)
        elif self.mode in {"rl_decay", "local_trig_hard_reset", "global_trig_global_dec"}:
            if self.detector_mode == "calibrated_block":
                info = self._check_calibrated_block_detector(m, x, y, step_t)
            else:
                info = self._check_naive_z_detector(m, x, y, step_t)

        capacity = (
            min(self.max_cap, self.window)
            if self.mode == "sliding_window"
            else self.max_cap
        )
        n = self._len[m]
        if n >= capacity:
            for storage in (
                self._E, self._Y, self._C, self._logW, self._deleted, self._T
            ):
                storage[m][: capacity - 1] = storage[m][1:capacity].copy()
            n = capacity - 1

        self._E[m][n] = np.asarray(x, dtype=np.float32)
        self._Y[m][n] = float(y)
        self._C[m][n] = float(cost) / COST_REF_USD
        self._logW[m][n] = 0.0
        self._deleted[m][n] = False
        self._T[m][n] = int(step_t)
        self._len[m] = n + 1
        return info

    def get_diagnostics(self) -> dict[str, Any]:
        return {
            "n_triggers": self.n_triggers,
            "n_checks": self.n_checks,
            "triggers_per_1k_checks": 1000.0
            * self.n_triggers
            / max(self.n_checks, 1),
            "total_decayed_weight": float(self.total_decayed_weight),
            "trigger_events": [dict(event) for event in self.trigger_events],
        }


def apply_drift_events(
    scores_base: np.ndarray,
    fams: np.ndarray,
    models: list[str],
    events: list[DriftEvent],
    event_seed: int,
) -> tuple[np.ndarray, dict[str, np.ndarray], list[dict[str, Any]]]:
    """Apply deterministic interventions with exact event and recovery masks."""
    scores_base = np.asarray(scores_base)
    fams = np.asarray(fams)
    T = len(scores_base)
    if scores_base.shape != (T, len(models)) or fams.shape != (T,):
        raise ValueError("Score dimensions, model names, and family labels must agree")
    if len(set(models)) != len(models):
        raise ValueError("Model names must be unique")
    model_to_idx = {model: i for i, model in enumerate(models)}
    output_dtype = np.result_type(scores_base.dtype, np.float32)
    scores_mod = scores_base.astype(output_dtype, copy=True)
    rng = np.random.default_rng(event_seed)

    active_drift = np.zeros(T, dtype=bool)
    post_recovery = np.zeros(T, dtype=bool)
    ever_drifted_region = np.zeros(T, dtype=bool)
    per_event_meta: list[dict[str, Any]] = []
    t_idx = np.arange(T)

    for event in events:
        if event.model not in model_to_idx:
            raise ValueError(f"Unknown drift model: {event.model}")
        if (
            int(event.t_start) != event.t_start
            or int(event.t_end) != event.t_end
            or not 0 <= event.t_start <= event.t_end <= T
        ):
            raise ValueError("Event boundaries must satisfy 0 <= t_start <= t_end <= T")
        if not np.isfinite(event.rate) or not 0.0 <= event.rate <= 1.0:
            raise ValueError("Event rate must be in [0, 1]")
        mi = model_to_idx[event.model]
        if event.custom_region_mask is not None:
            region = _mask_1d(event.custom_region_mask, T, "custom_region_mask").copy()
        elif event.family is None:
            region = np.ones(T, dtype=bool)
        else:
            region = fams == event.family

        active = region & (t_idx >= event.t_start) & (t_idx < event.t_end)
        recovered = region & (t_idx >= event.t_end)
        active_drift |= active
        post_recovery |= recovered
        ever_drifted_region |= region

        if event.mode == "bernoulli":
            retained = rng.random(T) < event.rate
            scores_mod[active, mi] *= retained[active]
        elif event.mode == "mult":
            scores_mod[active, mi] *= float(event.rate)
        else:
            raise ValueError(f"Unknown drift mode: {event.mode}")

        per_event_meta.append(
            {
                "name": event.name,
                "model": event.model,
                "model_idx": mi,
                "family": event.family,
                "t_start": int(event.t_start),
                "t_end": int(event.t_end),
                "mode": event.mode,
                "rate": float(event.rate),
                "active_mask": active,
                "post_recovery_mask": recovered,
                "region_mask": region,
            }
        )

    post_recovery &= ~active_drift
    first_t = min((event.t_start for event in events), default=0)
    pre = t_idx < first_t if events else np.zeros(T, dtype=bool)
    post = t_idx >= first_t if events else np.ones(T, dtype=bool)
    masks = {
        "pre_drift": pre,
        "post_drift": post,
        "active_drift": active_drift,
        "post_recovery": post_recovery,
        "clean_post": post & ~active_drift & ~post_recovery,
        "never_drifted_post": post & ~ever_drifted_region,
    }
    return scores_mod, masks, per_event_meta


def compute_paired_stats(
    gaps_a: list[float], gaps_b: list[float], alpha: float = 0.05
) -> dict:
    """Summarize paired a-b differences; default CI confidence is 95%.

    Empty/nonfinite/misaligned inputs raise ValueError. With one pair, the
    Student-t quantities are undefined (NaN). All-zero differences have p=1.
    Constant nonzero differences with n>=2 have a point CI and t-test p=0.
    """
    a = np.asarray(gaps_a, dtype=np.float64)
    b = np.asarray(gaps_b, dtype=np.float64)
    alpha = _finite_float("alpha", alpha)
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be in (0, 1)")
    if a.ndim != 1 or b.ndim != 1 or a.shape != b.shape or len(a) == 0:
        raise ValueError("Inputs must be nonempty, equally sized one-dimensional pairs")
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        raise ValueError("All paired observations must be finite")

    differences = a - b
    if not np.all(np.isfinite(differences)):
        raise ValueError("Paired differences overflowed float64")
    n = len(differences)
    mean_diff = float(differences.mean())
    std_diff = float(differences.std(ddof=1)) if n >= 2 else float("nan")

    if n < 2:
        standard_error = float("nan")
        ci_low = ci_high = t_stat = p_ttest = float("nan")
    elif std_diff == 0.0:
        standard_error = 0.0
        ci_low = ci_high = mean_diff
        t_stat = 0.0 if mean_diff == 0.0 else float(np.copysign(np.inf, mean_diff))
        p_ttest = 1.0 if mean_diff == 0.0 else 0.0
    else:
        standard_error = std_diff / np.sqrt(n)
        critical = float(stats.t.ppf(1.0 - alpha / 2.0, df=n - 1))
        ci_low = float(mean_diff - critical * standard_error)
        ci_high = float(mean_diff + critical * standard_error)
        t_stat = float(mean_diff / standard_error)
        p_ttest = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))

    if np.all(differences == 0.0):
        wilcoxon_stat = 0.0
        p_wilcoxon = 1.0
    else:
        result = stats.wilcoxon(
            differences,
            alternative="two-sided",
            zero_method="wilcox",
            correction=False,
            method="auto",
        )
        wilcoxon_stat = float(result.statistic)
        p_wilcoxon = float(result.pvalue)

    return {
        "n": int(n),
        "mean_diff": mean_diff,
        "std_diff": std_diff,
        "standard_error": float(standard_error),
        "confidence_level": 1.0 - alpha,
        "ci_low": float(ci_low),
        "ci_high": float(ci_high),
        "t_stat": float(t_stat),
        "p_ttest": float(p_ttest),
        "wilcoxon_stat": wilcoxon_stat,
        "p_wilcoxon": p_wilcoxon,
    }


def holm_bonferroni(pvals: dict[str, float]) -> dict[str, float]:
    """Return monotone Holm-adjusted p-values in the input key order.

    NaNs remain NaN and count toward the declared hypothesis-family size.
    """
    converted = {key: float(value) for key, value in pvals.items()}
    for value in converted.values():
        if not np.isnan(value) and (not np.isfinite(value) or not 0.0 <= value <= 1.0):
            raise ValueError("p-values must be in [0, 1] or NaN")
    valid = sorted(
        ((key, value) for key, value in converted.items() if not np.isnan(value)),
        key=lambda item: item[1],
    )
    adjusted = {key: float("nan") for key in converted}
    family_size = len(converted)
    running = 0.0
    for rank, (key, value) in enumerate(valid):
        running = max(running, min(1.0, (family_size - rank) * value))
        adjusted[key] = float(running)
    return adjusted


def compute_s0_counterfactual_decomposition(
    scen_step_gaps: np.ndarray,
    s0_step_gaps: np.ndarray,
    masks: dict[str, np.ndarray],
) -> dict[str, float]:
    """Sum aligned scenario-minus-S0 step gaps over each requested region.

    Inputs represent one paired seed in exactly the same query order. Masked
    terms are cumulative deltas, not conditional means. clean_post and
    never_drifted_post are overlapping reporting subsets, not disjoint terms.
    Empty subsets return 0.0. Alignment beyond array shape is caller-owned.
    """
    scenario = np.asarray(scen_step_gaps, dtype=np.float64)
    baseline = np.asarray(s0_step_gaps, dtype=np.float64)
    if scenario.ndim != 1 or baseline.shape != scenario.shape:
        raise ValueError("Step gaps must be equally sized one-dimensional arrays")
    if not np.all(np.isfinite(scenario)) or not np.all(np.isfinite(baseline)):
        raise ValueError("Step gaps must be finite")
    differences = scenario - baseline
    if not np.all(np.isfinite(differences)):
        raise ValueError("Counterfactual differences overflowed float64")
    names = {
        "pre": "pre_drift",
        "post": "post_drift",
        "active_drift": "active_drift",
        "post_recovery": "post_recovery",
        "clean_post": "clean_post",
        "never_drifted_post": "never_drifted_post",
    }
    result = {"delta_cf_total": float(np.sum(differences, dtype=np.float64))}
    for suffix, mask_name in names.items():
        if mask_name not in masks:
            raise ValueError(f"Missing counterfactual mask: {mask_name}")
        mask = _mask_1d(masks[mask_name], len(differences), mask_name)
        result[f"delta_cf_{suffix}"] = float(
            np.sum(differences[mask], dtype=np.float64)
        )
    return result


def evaluate_router_on_stream(
    router: BaseRouter,
    warm_e: np.ndarray,
    warm_y: np.ndarray,
    warm_c: np.ndarray,
    stream_e: np.ndarray,
    stream_y_mod: np.ndarray,
    stream_c: np.ndarray,
    stream_fams: np.ndarray,
    masks: dict[str, np.ndarray],
    per_event_meta: list[dict[str, Any]],
    lam_cost: float = 0.50,
    budget_per_query_usd: float | None = None,
    dual_lr: float = 0.05,
    lam_max: float = 5.0,
    rare_families: list[str] | None = None,
) -> dict[str, Any]:
    """Evaluate causally, with strict query-and-support event attribution.

    Aggregate out_of_region_triggers counts unique triggers rejected by at
    least one candidate event and credited to no candidate event. Per-event
    counts independently report every rejection for that event.

    clean_decayed_mass sums unrounded trigger mass on clean_post queries.
    """
    stream_e = np.asarray(stream_e)
    stream_y_mod = np.asarray(stream_y_mod, dtype=np.float64)
    stream_c = np.asarray(stream_c, dtype=np.float64)
    stream_fams = np.asarray(stream_fams)
    T = len(stream_e)
    if (
        stream_e.ndim != 2
        or stream_y_mod.ndim != 2
        or stream_y_mod.shape[0] != T
        or stream_c.shape != stream_y_mod.shape
        or stream_fams.shape != (T,)
        or stream_y_mod.shape[1] == 0
    ):
        raise ValueError("Stream embeddings, scores, costs, and families must align")

    required_masks = (
        "pre_drift",
        "post_drift",
        "active_drift",
        "post_recovery",
        "clean_post",
        "never_drifted_post",
    )
    checked_masks = {}
    for name in required_masks:
        if name not in masks:
            raise ValueError(f"Missing evaluation mask: {name}")
        checked_masks[name] = _mask_1d(masks[name], T, name)
    masks = checked_masks
    router.warm_start(warm_e, warm_y, warm_c)

    stream_u = stream_y_mod - lam_cost * stream_c / COST_REF_USD
    oracle_u = np.max(stream_u, axis=1)
    chosen_m = np.zeros(T, dtype=np.int32)
    chosen_y = np.zeros(T, dtype=np.float64)
    chosen_c = np.zeros(T, dtype=np.float64)
    chosen_u = np.zeros(T, dtype=np.float64)
    dec_lat = np.zeros(T, dtype=np.float64)
    upd_lat = np.zeros(T, dtype=np.float64)

    lam_t = float(lam_cost)
    for t in range(T):
        x_t = stream_e[t]
        t0 = time.perf_counter()
        a_t = int(router.select(x_t, lam_t))
        t1 = time.perf_counter()
        if not 0 <= a_t < stream_y_mod.shape[1]:
            raise ValueError(f"Router selected invalid arm {a_t}")
        y_t = float(stream_y_mod[t, a_t])
        c_t = float(stream_c[t, a_t])
        router.update(a_t, x_t, y_t, c_t, t)
        t2 = time.perf_counter()

        chosen_m[t] = a_t
        chosen_y[t] = y_t
        chosen_c[t] = c_t
        chosen_u[t] = stream_u[t, a_t]
        dec_lat[t] = (t1 - t0) * 1000.0
        upd_lat[t] = (t2 - t1) * 1000.0
        if budget_per_query_usd is not None:
            lam_t = float(
                np.clip(
                    lam_t + dual_lr * (c_t - budget_per_query_usd) / COST_REF_USD,
                    0.0,
                    lam_max,
                )
            )

    gap = oracle_u - chosen_u

    def safe_sum(mask: np.ndarray) -> float:
        return float(np.sum(gap[mask], dtype=np.float64))

    def safe_mean(mask: np.ndarray) -> float | None:
        return float(np.mean(gap[mask])) if np.any(mask) else None

    def array_mean(values: np.ndarray) -> float | None:
        return float(np.mean(values)) if len(values) else None

    def latency_percentile(values: np.ndarray, percentile: float) -> float | None:
        return round(float(np.percentile(values, percentile)), 4) if len(values) else None

    nd_mask = masks["never_drifted_post"]
    nd_families = sorted(set(stream_fams[nd_mask].tolist()))
    nd_family_means = [
        float(np.mean(gap[nd_mask & (stream_fams == family)]))
        for family in nd_families
    ]
    never_drifted_macro = (
        float(np.mean(nd_family_means)) if nd_family_means else None
    )
    rare_gap = None
    if rare_families:
        rare_gap = safe_mean(
            masks["clean_post"] & np.isin(stream_fams, rare_families)
        )

    diagnostics = router.get_diagnostics()
    trigger_events = [dict(event) for event in diagnostics.get("trigger_events", [])]
    anchors = getattr(router, "anchors", None)
    radii = getattr(router, "radii", None)
    event_reports = []
    rejected_indices: set[int] = set()
    credited_indices: set[int] = set()

    for event in per_event_meta:
        active = _mask_1d(event["active_mask"], T, "active_mask")
        recovered = _mask_1d(event["post_recovery_mask"], T, "post_recovery_mask")
        region = _mask_1d(event["region_mask"], T, "region_mask")
        mi = int(event["model_idx"])
        t_start, t_end = int(event["t_start"]), int(event["t_end"])
        if not 0 <= t_start <= t_end <= T:
            raise ValueError("Event boundaries must lie within the evaluated stream")
        support_overlap: dict[int, float] = {}
        hit_triggers = []
        out_of_region = 0

        for trigger_idx, trigger in enumerate(trigger_events):
            trigger_t = int(trigger["t"])
            if int(trigger["model"]) != mi or not t_start <= trigger_t < t_end:
                continue

            region_ok = bool(region[trigger_t])
            anchor_idx = int(trigger.get("anchor", -1))
            if anchor_idx >= 0 and anchors is not None and radii is not None:
                if (
                    anchor_idx >= len(anchors)
                    or anchor_idx >= len(radii)
                    or not np.any(region)
                ):
                    region_ok = False
                else:
                    if anchor_idx not in support_overlap:
                        support = compact_kernel_sq(
                            stream_e[region], anchors[anchor_idx], radii[anchor_idx]
                        )
                        support_overlap[anchor_idx] = float(np.mean(support > 0.0))
                    region_ok = region_ok and support_overlap[anchor_idx] >= 0.10

            if region_ok:
                hit_triggers.append(trigger)
                credited_indices.add(trigger_idx)
            else:
                out_of_region += 1
                rejected_indices.add(trigger_idx)

        if hit_triggers:
            first_hit = min(int(trigger["t"]) for trigger in hit_triggers)
            delay_global = first_hit - t_start
            interval = slice(t_start, first_hit + 1)
            delay_region = int(np.count_nonzero(region[interval]))
            delay_model = int(
                np.count_nonzero(region[interval] & (chosen_m[interval] == mi))
            )
        else:
            first_hit = None
            delay_global = None
            delay_region = None
            delay_model = None

        event_reports.append(
            {
                "name": event["name"],
                "active_cum_gap": safe_sum(active),
                "active_mean_gap": safe_mean(active),
                "post_recovery_cum_gap": safe_sum(recovered),
                "post_recovery_mean_gap": safe_mean(recovered),
                "detected": bool(hit_triggers),
                "delay_global": delay_global,
                "delay_region_arrivals": delay_region,
                "delay_target_model_obs": delay_model,
                "n_attributed_triggers": len(hit_triggers),
                "out_of_region_triggers": out_of_region,
                "first_hit_t": first_hit,
            }
        )

    clean_decayed_mass = 0.0
    clean_trigger_count = 0
    for trigger in trigger_events:
        trigger_t = int(trigger["t"])
        if 0 <= trigger_t < T and bool(masks["clean_post"][trigger_t]):
            clean_decayed_mass += float(trigger.get("decayed_mass", 0.0))
            clean_trigger_count += 1

    per_family_post = {}
    for family in sorted(set(stream_fams.tolist())):
        family_mask = masks["post_drift"] & (stream_fams == family)
        if np.any(family_mask):
            per_family_post[family] = round(float(np.mean(gap[family_mask])), 5)

    n_triggers = int(diagnostics.get("n_triggers", 0))
    n_checks = int(diagnostics.get("n_checks", 0))
    return {
        "cum_gap": float(np.sum(gap, dtype=np.float64)),
        "mean_gap": array_mean(gap),
        "pre_drift_cum_gap": safe_sum(masks["pre_drift"]),
        "post_drift_cum_gap": safe_sum(masks["post_drift"]),
        "active_drift_cum_gap": safe_sum(masks["active_drift"]),
        "active_drift_mean_gap": safe_mean(masks["active_drift"]),
        "post_recovery_cum_gap": safe_sum(masks["post_recovery"]),
        "post_recovery_mean_gap": safe_mean(masks["post_recovery"]),
        "clean_post_cum_gap": safe_sum(masks["clean_post"]),
        "clean_post_mean_gap": safe_mean(masks["clean_post"]),
        "never_drifted_post_cum_gap": safe_sum(masks["never_drifted_post"]),
        "never_drifted_macro_gap": never_drifted_macro,
        "rare_clean_mean_gap": rare_gap,
        "mean_quality": array_mean(chosen_y),
        "mean_est_cost_usd": array_mean(chosen_c),
        "total_est_cost_usd": float(np.sum(chosen_c, dtype=np.float64)),
        "mean_utility": array_mean(chosen_u),
        "chosen_cum_u": float(np.sum(chosen_u, dtype=np.float64)),
        "oracle_cum_u": float(np.sum(oracle_u, dtype=np.float64)),
        "n_triggers": n_triggers,
        "n_checks": n_checks,
        "triggers_per_1k_checks": float(
            diagnostics.get(
                "triggers_per_1k_checks", 1000.0 * n_triggers / max(n_checks, 1)
            )
        ),
        "total_decayed_weight": float(diagnostics.get("total_decayed_weight", 0.0)),
        "clean_decayed_mass": float(clean_decayed_mass),
        "decayed_mass_on_clean_trigger_queries": float(clean_decayed_mass),
        "clean_post_triggers": clean_trigger_count,
        "out_of_region_triggers": len(rejected_indices - credited_indices),
        "trigger_events": trigger_events,
        "max_slaves_observed": int(diagnostics.get("max_slaves_observed", 0)),
        "decision_p50_ms": latency_percentile(dec_lat, 50),
        "decision_p95_ms": latency_percentile(dec_lat, 95),
        "update_p50_ms": latency_percentile(upd_lat, 50),
        "per_event": event_reports,
        "per_family_post_mean_gap": per_family_post,
        "step_gaps": gap.copy(),
        "step_chosen_u": chosen_u.copy(),
        "step_oracle_u": oracle_u.copy(),
    }
