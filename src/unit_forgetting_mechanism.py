"""Controlled unit verification decomposing the exact mathematical mechanisms of
traffic-induced collateral forgetting under global vs. localized memory decay.

Verifies five distinct regimes when a model serves q=0..700 orthogonal/unrelated
queries after observing n0=20 clean records (mean score 0.80) in a rare target domain:
  (A) kNN + absolute-weight bonus + 0.05 alive-cutoff (Pilot v2 behavior: jump at step 598)
  (B) kNN + absolute-weight bonus + NO cutoff (mean invariant, bonus still inflates)
  (C) kNN + Kish scale-invariant n_eff + NO cutoff BEFORE rare domain reappears (strictly invariant!)
  (D) kNN + Kish scale-invariant n_eff + NO cutoff UPON rare domain reappearance with 1 noisy obs y=0
      (relative weight shock: 1 fresh obs overwhelms 20 intact records, collapsing Kish n_eff 20 -> 3.77!)
  (E) Discounted LinUCB with intercept (ParetoBandit-style): shrinks mean toward 0 & inflates UCB
      on the orthogonal rare subspace even BEFORE reappearance due to fixed prior reg*I!
  (F) Local Access-Clock Decay & Calibrated Localized Decay: zero drift on all metrics across q=0..700,
      and stable 20:1 equal-weight update (0.80 -> 0.762, n_eff 20 -> 21) upon reappearance!
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "docs" / "forgetting_mechanism_unit_proof.json"


def run_unit_proof() -> dict:
    gamma = 0.995
    beta = 0.25
    n0 = 20
    # 16 ones + 4 zeros -> exact mean 0.80
    y_rare = np.array([1.0] * 16 + [0.0] * 4, dtype=np.float64)
    # Orthogonal unit vectors in R^16: rare domain along e_0, unrelated traffic along e_1
    dim = 16
    e_rare = np.zeros(dim, dtype=np.float64); e_rare[0] = 1.0
    e_other = np.zeros(dim, dtype=np.float64); e_other[1] = 1.0

    # --- 1. kNN mechanisms across q = 0..700 unrelated updates ---
    cutoff_jump_step = None
    trace_steps = [0, 100, 300, 597, 598, 600, 700]
    knn_traces = {s: {} for s in trace_steps}

    for q in range(701):
        w_old = (gamma ** q) * np.ones(n0, dtype=np.float64)
        # (A) Absolute-weight bonus + 0.05 cutoff (if alive < k, unrelated neighbors with y=0.20 fill in)
        alive_mask = w_old > 0.05
        if alive_mask.sum() > 0:
            q_A = float(np.sum(w_old[alive_mask] * y_rare[alive_mask]) / np.sum(w_old[alive_mask]))
            bonus_A = float(beta / np.sqrt(np.sum(w_old[alive_mask]) + 1.0))
        else:
            # All rare records dropped below 0.05 -> fallback to unrelated records (say score 0.20)
            q_A = 0.20
            bonus_A = float(beta / np.sqrt(1.0))
            if cutoff_jump_step is None:
                cutoff_jump_step = q

        # (B) Absolute-weight bonus + NO cutoff
        q_B = float(np.sum(w_old * y_rare) / np.sum(w_old))
        bonus_B = float(beta / np.sqrt(np.sum(w_old) + 1.0))

        # (C) Kish scale-invariant n_eff + NO cutoff (before reappearance)
        q_C = q_B
        kish_C = float((np.sum(w_old) ** 2) / np.sum(w_old ** 2))
        bonus_C = float(beta / np.sqrt(kish_C + 1.0))

        # (D) Reappearance shock: 1 single fresh rare-domain obs y_new=0 arrives at step q with weight 1.0
        w_reapp = np.append(w_old, 1.0)
        y_reapp = np.append(y_rare, 0.0)
        q_D_global = float(np.sum(w_reapp * y_reapp) / np.sum(w_reapp))
        kish_D_global = float((np.sum(w_reapp) ** 2) / np.sum(w_reapp ** 2))
        fresh_weight_share_global = float(1.0 / np.sum(w_reapp))

        # (F) Local access-clock / localized decay: old rare records kept at weight 1.0 during unrelated traffic
        w_loc = np.append(np.ones(n0, dtype=np.float64), 1.0)
        q_F_local = float(np.sum(w_loc * y_reapp) / np.sum(w_loc))
        kish_F_local = float((np.sum(w_loc) ** 2) / np.sum(w_loc ** 2))
        fresh_weight_share_local = float(1.0 / np.sum(w_loc))

        if q in knn_traces:
            knn_traces[q] = {
                "weight_factor_gamma_q": round(float(gamma ** q), 6),
                "A_abs_cutoff_mean": round(q_A, 4),
                "A_abs_cutoff_bonus": round(bonus_A, 4),
                "B_abs_nocutoff_mean": round(q_B, 4),
                "B_abs_nocutoff_bonus": round(bonus_B, 4),
                "C_kish_nocutoff_mean": round(q_C, 4),
                "C_kish_nocutoff_neff": round(kish_C, 4),
                "C_kish_nocutoff_bonus": round(bonus_C, 4),
                "D_global_reapp_mean_after_1_zero": round(q_D_global, 4),
                "D_global_reapp_kish_neff": round(kish_D_global, 4),
                "D_global_reapp_1obs_weight_share": round(fresh_weight_share_global, 4),
                "F_local_reapp_mean_after_1_zero": round(q_F_local, 4),
                "F_local_reapp_kish_neff": round(kish_F_local, 4),
                "F_local_reapp_1obs_weight_share": round(fresh_weight_share_local, 4),
            }

    # --- 2. Discounted LinUCB with explicit intercept [e, 1] (ParetoBandit-style) ---
    # Regularized discounted update: A_t = gamma * A_{t-1} + (1 - gamma) * reg * I + x x^T; b_t = gamma * b_{t-1} + y x
    d_lin = dim + 1
    reg = 1.0
    x_rare = np.append(e_rare, 1.0)
    x_other = np.append(e_other, 1.0)
    A = reg * np.eye(d_lin, dtype=np.float64)
    b = np.zeros(d_lin, dtype=np.float64)
    # Initial 20 rare observations (mean 0.80) + 20 other observations (mean 0.30)
    for y in y_rare:
        A += np.outer(x_rare, x_rare)
        b += y * x_rare
    for _ in range(20):
        A += np.outer(x_other, x_other)
        b += 0.30 * x_other

    lin_traces = {}
    for q in range(701):
        if q in trace_steps:
            A_inv = np.linalg.inv(A)
            theta = A_inv @ b
            pred_rare = float(theta @ x_rare)
            ucb_rad_rare = float(np.sqrt(x_rare @ A_inv @ x_rare))
            lin_traces[q] = {
                "pred_mean_rare": round(pred_rare, 4),
                "ucb_radius_rare": round(ucb_rad_rare, 4),
            }
        # Exact ParetoBandit regularized geometric forgetting on unrelated query (y=0.30)
        A = gamma * A + (1.0 - gamma) * reg * np.eye(d_lin) + np.outer(x_other, x_other)
        b = gamma * b + 0.30 * x_other

    result = {
        "params": {"gamma": gamma, "beta": beta, "n0_rare": n0, "true_rare_mean": 0.80, "cutoff": 0.05},
        "verified_cutoff_jump_step": cutoff_jump_step,
        "knn_mechanism_traces": knn_traces,
        "discounted_linucb_with_intercept_traces": lin_traces,
        "key_takeaways": [
            f"1. Under cutoff=0.05, gamma=0.995 drops all clean rare records at exact step q={cutoff_jump_step} (0.995^598=0.0499), causing sudden mean discontinuity.",
            "2. Removing cutoff alone preserves mean=0.80 before reappearance, yet absolute-weight bonus still inflates monotonically (0.0546 -> 0.1773 at q=600).",
            "3. Using Kish n_eff + NO cutoff makes pre-reappearance prediction and uncertainty strictly invariant (mean=0.8000, n_eff=20.0000 for all q).",
            "4. HOWEVER, the instant a single fresh noisy rare-domain sample arrives at q=600 (y=0), global decay gives that 1 sample 50.29% of normalized retrieval weight, crashing mean 0.80->0.3976 and collapsing Kish n_eff 20.0->3.77 (vs. localized decay: 0.80->0.7619, n_eff 20->21).",
            "5. Parametric Discounted LinUCB (even WITH explicit intercept) drifts on the rare domain BEFORE reappearance (mean pulls from 0.779 toward unrelated intercept 0.30 and UCB radius inflates) because global discounting relaxes A_m toward reg*I along unvisited subspaces.",
        ],
    }
    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_unit_proof()
