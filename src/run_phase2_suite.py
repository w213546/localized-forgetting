#!/usr/bin/env python3
"""Phase 2 formal experiment runner.

Run from the repository root:

    python src/run_phase2_suite.py --suite core --workers 6
    python src/run_phase2_suite.py --suite ablations --workers 6

All router implementations, preprocessing functions, drift application, evaluation,
and counterfactual evaluation are imported from routing_core. This runner does not
substitute independently reimplemented experimental algorithms.

The configuration may contain:
    shared / common / common_params: shared constructor parameters
    methods: method-specific frozen parameter dictionaries

A method entry may alternatively describe its implementation explicitly:
    {
        "class": "ExportedRouterClass",
        "kwargs": {...}
    }

Unsupported routing_core signatures or ambiguous data layouts fail explicitly.
"""

from __future__ import annotations

import os

# Set these before importing NumPy, pandas, or routing_core, including in workers.
for _thread_variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_thread_variable] = "1"

import argparse
import ast
import concurrent.futures
import hashlib
import importlib
import inspect
import json
import math
import multiprocessing as mp
import queue
import sys
import time
import traceback
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


SEEDS = tuple(range(201, 211))
EXPECTED_TEST_SIZE = 33_478

MAJOR_FAMS = ("gsm8k", "mmlu", "hellaswag", "arc", "winogrande")
RARE_FAMS = ("arc", "winogrande", "mbpp", "consensus_summary", "bias_detection")

LT_WARM_COUNTS = {
    "mmlu": 150,
    "hellaswag": 120,
    "gsm8k": 100,
    "arc": 60,
    "winogrande": 60,
    "mbpp": 40,
    "consensus_summary": 35,
    "bias_detection": 35,
}
LT_STREAM_COUNTS = {
    "mmlu": 1800,
    "hellaswag": 1400,
    "gsm8k": 1000,
    "arc": 260,
    "winogrande": 200,
    "mbpp": 140,
    "consensus_summary": 100,
    "bias_detection": 100,
}
MIX_FIRST_COUNTS = {
    "mmlu": 340,
    "hellaswag": 340,
    "gsm8k": 260,
    "arc": 90,
    "winogrande": 90,
}

CORE_METHODS = (
    "BestFixed",
    "Cheapest",
    "Stationary_kNN",
    "GlobalClock_kNN",
    "ModelClock_kNN_dev",
    "ModelClock_kNN_drift",
    "SlidingWindow_kNN",
    "LocalClock_kNN_dev",
    "LocalClock_kNN_drift",
    "GlobalTrig_GlobalDec_matched",
    "GlobalTrig_GlobalDec_dev",
    "LocalTrig_HardReset_kNN",
    "RL_Decay_kNN",
    "DiscountedLinUCB_Fixed",
    "ParetoBanditStyle",
    "dLinUCB_MultiSlave",
)
ABLATIONS = {
    "ModelClock_drift_abs_neff": (
        "ModelClock_kNN_drift",
        {"neff_mode": "abs", "use_hard_cutoff": False},
    ),
    "ModelClock_drift_cutoff005": (
        "ModelClock_kNN_drift",
        {"neff_mode": "kish", "use_hard_cutoff": True, "cutoff_val": 0.05},
    ),
    "ModelClock_drift_abs_and_cutoff005": (
        "ModelClock_kNN_drift",
        {"neff_mode": "abs", "use_hard_cutoff": True, "cutoff_val": 0.05},
    ),
    "RL_Decay_abs_neff": (
        "RL_Decay_kNN",
        {"neff_mode": "abs", "use_hard_cutoff": False},
    ),
    "RL_Decay_cutoff005": (
        "RL_Decay_kNN",
        {"neff_mode": "kish", "use_hard_cutoff": True, "cutoff_val": 0.05},
    ),
    "RL_Decay_eta2.5": ("RL_Decay_kNN", {"eta": 2.5}),
    "RL_Decay_eta5.0": ("RL_Decay_kNN", {"eta": 5.0}),
    "RL_Decay_eta8.0": ("RL_Decay_kNN", {"eta": 8.0}),
    "RL_Decay_naive_z": ("RL_Decay_kNN", {"detector_mode": "naive_z"}),
    "RL_Decay_uncentered": ("RL_Decay_kNN", {}),
    "Stationary_kNN_uncentered": ("Stationary_kNN", {}),
    "ModelClock_drift_uncentered": ("ModelClock_kNN_drift", {}),
}

CONFIG_NAMES = {
    "ModelClock_kNN_dev": "ModelClock_kNN_dev_best",
    "ModelClock_kNN_drift": "ModelClock_kNN_drift_tuned",
    "LocalClock_kNN_dev": "LocalClock_kNN_dev_best",
    "LocalClock_kNN_drift": "LocalClock_kNN_drift_tuned",
    "dLinUCB_MultiSlave": "dLinUCB",
}

KNN_MODE_MAP = {
    "Stationary_kNN": "stationary",
    "GlobalClock_kNN": "global_clock_decay",
    "ModelClock_kNN_dev": "model_clock_decay",
    "ModelClock_kNN_drift": "model_clock_decay",
    "SlidingWindow_kNN": "sliding_window",
    "LocalClock_kNN_dev": "local_clock_decay",
    "LocalClock_kNN_drift": "local_clock_decay",
    "GlobalTrig_GlobalDec_matched": "global_trig_global_dec",
    "GlobalTrig_GlobalDec_dev": "global_trig_global_dec",
    "LocalTrig_HardReset_kNN": "local_trig_hard_reset",
    "RL_Decay_kNN": "rl_decay",
}

TRIGGER_METHODS = frozenset(
    (
        "GlobalTrig_GlobalDec_matched",
        "GlobalTrig_GlobalDec_dev",
        "LocalTrig_HardReset_kNN",
        "RL_Decay_kNN",
    )
)

REQUIRED_PARAMS = {
    "GlobalClock_kNN": ("gamma",),
    "ModelClock_kNN_dev": ("gamma",),
    "ModelClock_kNN_drift": ("gamma",),
    "SlidingWindow_kNN": ("window",),
    "LocalClock_kNN_dev": ("gamma_loc",),
    "LocalClock_kNN_drift": ("gamma_loc",),
    "GlobalTrig_GlobalDec_matched": ("z_thresh", "eta"),
    "GlobalTrig_GlobalDec_dev": ("z_thresh", "eta"),
    "LocalTrig_HardReset_kNN": ("z_thresh",),
    "RL_Decay_kNN": ("z_thresh", "eta"),
    "DiscountedLinUCB_Fixed": ("gamma", "alpha", "reg"),
    "ParetoBanditStyle": ("gamma", "alpha", "reg", "staleness_coef"),
    "dLinUCB_MultiSlave": ("alpha", "reg", "tau_win", "delta_bad"),
}

CLASS_NAMES = {
    "BestFixed": ("BestFixed", "BestFixedRouter"),
    "Cheapest": ("Cheapest", "CheapestRouter"),
    "Stationary_kNN": ("Stationary_kNN", "StationaryKNNRouter"),
    "GlobalClock_kNN": ("GlobalClock_kNN", "GlobalClockKNNRouter"),
    "ModelClock_kNN_dev": ("ModelClock_kNN", "ModelClockKNNRouter"),
    "ModelClock_kNN_drift": ("ModelClock_kNN", "ModelClockKNNRouter"),
    "SlidingWindow_kNN": ("SlidingWindow_kNN", "SlidingWindowKNNRouter"),
    "LocalClock_kNN_dev": ("LocalClock_kNN", "LocalClockKNNRouter"),
    "LocalClock_kNN_drift": ("LocalClock_kNN", "LocalClockKNNRouter"),
    "GlobalTrig_GlobalDec_kNN": (
        "GlobalTrig_GlobalDec_kNN",
        "GlobalTrigGlobalDecKNNRouter",
    ),
    "LocalTrig_HardReset_kNN": (
        "LocalTrig_HardReset_kNN",
        "LocalTrigHardResetKNNRouter",
    ),
    "RL_Decay_kNN": ("RL_Decay_kNN", "RLDecayKNNRouter"),
    "DiscountedLinUCB_Fixed": (
        "DiscountedLinUCB_Fixed",
        "DiscountedLinUCB",
        "DiscountedLinUCBRouter",
    ),
    "ParetoBanditStyle": ("ParetoBanditStyle", "ParetoBanditStyleRouter"),
    "dLinUCB_MultiSlave": ("dLinUCB_MultiSlave", "DLinUCBMultiSlave"),
}

SCENARIOS_A = (
    "S0",
    "S0_mix",
    "S1_sev",
    "S1_mod",
    "S1_unseen",
    "S2_seq",
    "S3_global",
    "Recovery",
)
SCENARIOS_B = ("LT_S0", "LT_clean", "LT_drift")
ABLATION_SCENARIOS = frozenset(("S0", "S1_sev", "S3_global", "LT_S0", "LT_clean"))

# Explicit, stable, zero-based scenario IDs; never derived from hash() or task order.
SCENARIO_IDS = {
    name: index for index, name in enumerate(SCENARIOS_A + SCENARIOS_B)
}

EVENT_SPECS = {
    "S0": (),
    "S0_mix": (),
    "S1_sev": (
        ("yi_hella_sev", "zero-one-ai/Yi-34B-Chat", "hellaswag",
         840, 2800, "bernoulli", 0.15),
    ),
    "S1_mod": (
        ("yi_hella_mod", "zero-one-ai/Yi-34B-Chat", "hellaswag",
         840, 2800, "bernoulli", 0.70),
    ),
    "S1_unseen": (
        ("gpt4_wino_sev", "gpt-4-1106-preview", "winogrande",
         840, 2800, "bernoulli", 0.15),
    ),
    "S2_seq": (
        ("yi_hella_seq", "zero-one-ai/Yi-34B-Chat", "hellaswag",
         840, 2800, "bernoulli", 0.15),
        ("gpt35_gsm_seq", "gpt-3.5-turbo-1106", "gsm8k",
         1680, 2800, "bernoulli", 0.15),
    ),
    "S3_global": (
        ("yi_global_sev", "zero-one-ai/Yi-34B-Chat", None,
         840, 2800, "bernoulli", 0.15),
    ),
    "Recovery": (
        ("yi_hella_rec", "zero-one-ai/Yi-34B-Chat", "hellaswag",
         840, 1820, "bernoulli", 0.15),
    ),
    "LT_S0": (),
    "LT_clean": (
        ("lt_yi_hella", "zero-one-ai/Yi-34B-Chat", "hellaswag",
         1500, 5000, "bernoulli", 0.15),
    ),
    "LT_drift": (
        ("lt_gpt35_mbpp", "gpt-3.5-turbo-1106", "mbpp",
         1500, 5000, "bernoulli", 0.15),
        ("lt_mixtral_cons", "mistralai/mixtral-8x7b-chat", "consensus_summary",
         1500, 5000, "bernoulli", 0.15),
    ),
}

_WORKER: dict[str, Any] = {}


class ContractError(RuntimeError):
    """An experimental or compatibility contract was violated."""


def require(condition: bool, message: str) -> None:
    # Unlike a bare assert, this remains active under python -O.
    if not condition:
        raise ContractError(message)


def import_core(root: Path) -> Any:
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    module = importlib.import_module("src.routing_core")
    actual = Path(module.__file__).resolve()
    expected = (root / "src" / "routing_core.py").resolve()
    require(actual == expected, f"Unexpected routing_core location: {actual}")
    return module


def exported(core: Any, *names: str, optional: bool = False) -> Any:
    for name in names:
        value = getattr(core, name, None)
        if callable(value):
            return value
    if optional:
        return None
    raise ContractError(
        "routing_core must export one of: " + ", ".join(names)
    )


def invoke(
    function: Any,
    context: Mapping[str, Any],
    *,
    explicit: Mapping[str, Any] | None = None,
) -> Any:
    """Bind by declared parameter names without swallowing implementation errors.

    Only explicit configuration parameters are forwarded through **kwargs.
    Unsupported explicit parameters are errors, never silently ignored.
    """
    explicit = dict(explicit or {})
    signature = inspect.signature(function)
    parameters = signature.parameters
    accepts_kwargs = any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in parameters.values()
    )
    unsupported = set(explicit) - set(parameters)
    require(
        accepts_kwargs or not unsupported,
        f"{function.__qualname__}: unsupported frozen parameters "
        f"{sorted(unsupported)}; signature is {signature}",
    )

    supplied = dict(context)
    supplied.update(explicit)
    positional: list[Any] = []
    keywords: dict[str, Any] = {}

    for name, parameter in parameters.items():
        if parameter.kind in (
            inspect.Parameter.VAR_POSITIONAL,
            inspect.Parameter.VAR_KEYWORD,
        ):
            continue
        if name in supplied:
            value = supplied[name]
        elif parameter.default is not inspect.Parameter.empty:
            if parameter.kind == inspect.Parameter.POSITIONAL_ONLY:
                positional.append(parameter.default)
            continue
        else:
            raise ContractError(
                f"Cannot bind required parameter {name!r} for "
                f"{function.__qualname__}{signature}. "
                "Expose a compatible wrapper in routing_core or declare the "
                "implementation and its frozen kwargs in the configuration."
            )
        if parameter.kind == inspect.Parameter.POSITIONAL_ONLY:
            positional.append(value)
        else:
            keywords[name] = value

    if accepts_kwargs:
        for name in unsupported:
            keywords[name] = explicit[name]
    signature.bind(*positional, **keywords)
    return function(*positional, **keywords)


def json_value(value: Any) -> Any:
    if isinstance(value, np.generic):
        return json_value(value.item())
    if isinstance(value, np.ndarray):
        return json_value(value.tolist())
    if isinstance(value, Mapping):
        return {str(k): json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(v) for v in value]
    if isinstance(value, float):
        require(math.isfinite(value), f"Non-finite result value: {value}")
        return value
    if value is None or isinstance(value, (str, int, bool)):
        return value
    raise ContractError(f"Unsupported JSON value type: {type(value).__name__}")


def canonical_json(value: Any) -> str:
    return json.dumps(
        json_value(value),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ids_digest(values: Any) -> str:
    return hashlib.sha256(canonical_json(list(values)).encode("utf-8")).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    require(isinstance(value, dict), f"{path} must contain a JSON object")
    return value


def normalize_ids(values: Any, label: str) -> np.ndarray:
    array = np.asarray(values)
    require(array.ndim == 1, f"{label} must be one-dimensional")
    normalized = []
    for value in array:
        if isinstance(value, np.generic):
            value = value.item()
        if isinstance(value, bytes):
            value = value.decode("utf-8")
        require(
            isinstance(value, (str, int)) and not isinstance(value, bool),
            f"{label}: unsupported sample ID {value!r}",
        )
        normalized.append(str(value))
    result = np.asarray(normalized, dtype=str)
    require(
        len(set(result.tolist())) == len(result),
        f"{label} contains duplicate IDs after canonicalization",
    )
    return result


def select_key(mapping: Mapping[str, Any], names: tuple[str, ...], label: str) -> str:
    found = [name for name in names if name in mapping]
    require(len(found) == 1, f"{label}: expected exactly one of {names}; found {found}")
    return found[0]


def _coarse_family(name: str) -> str:
    n = str(name).lower()
    if "mmlu" in n:
        return "mmlu"
    if "gsm8k" in n or "grade-school" in n:
        return "gsm8k"
    if "hellaswag" in n:
        return "hellaswag"
    if "arc" in n:
        return "arc"
    if "winogrande" in n:
        return "winogrande"
    if "chinese" in n or "ceval" in n:
        return "chinese"
    if "mbpp" in n:
        return "mbpp"
    if "consensus" in n:
        return "consensus_summary"
    if "bias" in n:
        return "bias_detection"
    if "abstract" in n:
        return "abstract2title"
    if "mtbench" in n:
        return "mtbench"
    if "accounting" in n:
        return "accounting_audit"
    return "other"


def _clean_prompt_full(p: Any) -> str:
    s = str(p).strip()
    if s.startswith("[") and s.endswith("]"):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, list):
                return " ".join(str(x).strip() for x in parsed if str(x).strip())
        except Exception:
            pass
    return s


def _norm_text_hash(s: str) -> str:
    return hashlib.sha256(" ".join(s.lower().split()).encode("utf-8")).hexdigest()[:16]


def family_labels(core: Any, frame: pd.DataFrame) -> np.ndarray:
    if "family" in frame.columns:
        result = frame["family"].astype(str).to_numpy()
    elif "eval_family" in frame.columns:
        result = frame["eval_family"].astype(str).to_numpy()
    else:
        result = np.asarray(
            [_coarse_family(value) for value in frame["eval_name"].tolist()],
            dtype=str,
        )
    require(result.shape == (len(frame),), "Invalid family-label shape")
    return result


def matrix_data(core: Any, frame: pd.DataFrame, config: dict[str, Any]) -> tuple:
    """Extract sorted RouterBench model scores (<model>) and costs (<model>|total_cost)."""
    models = sorted(
        str(column)[:-len("|total_cost")]
        for column in frame.columns
        if str(column).endswith("|total_cost")
    )
    require(bool(models), "No routerbench |total_cost columns found")
    cost_columns = [f"{model}|total_cost" for model in models]
    missing = [
        column for column in models + cost_columns
        if column not in frame.columns
    ]
    require(not missing, f"Missing RouterBench columns: {missing}")
    scores = frame[models].to_numpy(dtype=np.float64)
    costs = frame[cost_columns].to_numpy(dtype=np.float64)

    require(len(models) == len(set(models)), "Duplicate model names")
    expected = (len(frame), len(models))
    require(scores.shape == expected, f"Invalid score shape: {scores.shape}")
    require(costs.shape == expected, f"Invalid cost shape: {costs.shape}")
    require(np.isfinite(scores).all(), "Non-finite routerbench scores")
    require(np.isfinite(costs).all(), "Non-finite routerbench costs")
    require((costs >= 0).all(), "Negative routerbench costs")
    return tuple(models), scores, costs


@dataclass
class Dataset:
    sample_ids: np.ndarray
    families: np.ndarray
    embeddings: np.ndarray
    scores: np.ndarray
    costs: np.ndarray
    model_names: tuple[str, ...]
    test_idx: np.ndarray
    dev_ids: frozenset[str]


def load_dataset(root: Path, core: Any, config: dict[str, Any]) -> Dataset:
    manifest = read_json(root / "docs" / "split_manifest.json")
    require("dev_sample_ids" in manifest, "Manifest lacks dev_sample_ids")
    dev_ids_array = normalize_ids(manifest["dev_sample_ids"], "dev_sample_ids")
    dev_ids = frozenset(dev_ids_array.tolist())

    frame = pd.read_pickle(root / "data" / "routerbench_0shot.pkl")
    require(isinstance(frame, pd.DataFrame), "RouterBench pickle is not a DataFrame")
    require("eval_name" in frame.columns, "Missing eval_name")

    # Preserve the original index: resetting it here would invalidate sample IDs.
    frame = frame.loc[frame["eval_name"].ne("test-match")].copy()

    if "clean_prompt_full" not in frame.columns:
        prompt_key = select_key(
            frame, ("prompt", "input", "question"), "raw prompt column"
        )
        frame["clean_prompt_full"] = frame[prompt_key].map(_clean_prompt_full)

    require(
        frame["clean_prompt_full"].map(lambda x: isinstance(x, str)).all(),
        "clean_prompt_full must contain strings",
    )

    recomputed_hashes = frame["clean_prompt_full"].map(_norm_text_hash)
    if "norm_text_hash" in frame.columns:
        require(
            frame["norm_text_hash"].astype(str).equals(
                recomputed_hashes.astype(str)
            ),
            "Stored norm_text_hash disagrees with _norm_text_hash",
        )
    frame["norm_text_hash"] = recomputed_hashes
    frame = frame.drop_duplicates("norm_text_hash", keep="first").copy()

    raw_ids = frame["sample_id"].to_numpy() if "sample_id" in frame else frame.index.to_numpy()
    sample_ids = normalize_ids(raw_ids, "clean dataframe sample IDs")

    embedding_path = root / "data" / "routerbench_0shot_bge_small_tok510.npz"
    with np.load(embedding_path, allow_pickle=True) as archive:
        require("sample_ids" in archive, "Embedding archive lacks sample_ids")
        embedding_ids = normalize_ids(archive["sample_ids"], "embedding sample IDs")
        embedding_key = select_key(
            archive, ("embeddings", "embs", "embs_raw", "X"), "embedding array"
        )
        embeddings = np.asarray(archive[embedding_key]).copy()

    require(
        np.array_equal(sample_ids, embedding_ids),
        "Clean dedup order does not exactly match embedding sample_ids",
    )
    require(
        embeddings.ndim == 2 and embeddings.shape[0] == len(frame),
        f"Invalid embedding shape {embeddings.shape}",
    )
    require(np.issubdtype(embeddings.dtype, np.floating), "Embeddings must be floats")
    require(np.isfinite(embeddings).all(), "Non-finite embeddings")

    all_ids = set(sample_ids.tolist())
    require(dev_ids <= all_ids, "Manifest has dev IDs absent from clean data")
    test_idx = np.flatnonzero(
        np.asarray([sample_id not in dev_ids for sample_id in sample_ids])
    )
    test_ids = set(sample_ids[test_idx].tolist())

    require(len(test_idx) == EXPECTED_TEST_SIZE,
            f"Expected exactly {EXPECTED_TEST_SIZE} untouched queries, got {len(test_idx)}")
    require(len(set(dev_ids) & set(test_ids)) == 0, "Development/test leakage")
    assert len(set(dev_ids) & set(test_ids)) == 0
    require(len(test_ids) == EXPECTED_TEST_SIZE, "Test sample IDs are not unique")

    families = family_labels(core, frame)
    models, scores, costs = matrix_data(core, frame, config)
    for specs in EVENT_SPECS.values():
        for _, model, _, _, _, _, _ in specs:
            require(model in models, f"Drift model absent from dataset: {model}")

    for array in (sample_ids, families, embeddings, scores, costs, test_idx):
        array.setflags(write=False)

    return Dataset(
        sample_ids, families, embeddings, scores, costs, models, test_idx, dev_ids
    )


def frozen_method(
    config: dict[str, Any], name: str
) -> tuple[str, dict[str, Any]]:
    if name == "BestFixed":
        return "BestFixedWarmStartRouter", {
            "lam_ref": float(config.get("lam_cost_default", 0.50))
        }
    if name == "Cheapest":
        return "CheapestWarmStartRouter", {}

    if name in KNN_MODE_MAP:
        require("knn_shared" in config, "Frozen config lacks knn_shared block")
        params: dict[str, Any] = dict(config["knn_shared"])
        params["mode"] = KNN_MODE_MAP[name]
        if name in TRIGGER_METHODS:
            require(
                "CalibratedDetector" in config,
                "Frozen config lacks CalibratedDetector block",
            )
            params.update(config["CalibratedDetector"])
        if name != "Stationary_kNN":
            config_name = CONFIG_NAMES.get(name, name)
            require(config_name in config, f"Missing frozen method entry: {config_name}")
            for k_param, v_param in config[config_name].items():
                if k_param not in ("intensity_matching_definition", "selection_basis", "description"):
                    params[k_param] = v_param
        for parameter in REQUIRED_PARAMS.get(name, ()):
            require(parameter in params, f"{name} lacks frozen {parameter}")
        return "RetrievalMemoryRouterV3", params

    config_name = CONFIG_NAMES.get(name, name)
    require(config_name in config, f"Missing frozen method entry: {config_name}")
    params = dict(config[config_name])
    for parameter in REQUIRED_PARAMS.get(name, ()):
        require(parameter in params, f"{config_name} lacks frozen {parameter}")

    if name == "DiscountedLinUCB_Fixed":
        params.setdefault("staleness_coef", 0.0)
        return "DiscountedLinUCBRouter", params
    if name == "ParetoBanditStyle":
        require(
            float(params["gamma"]) == 0.997,
            "Frozen ParetoBanditStyle gamma must equal the specified 0.997",
        )
        return "DiscountedLinUCBRouter", params
    if name == "dLinUCB_MultiSlave":
        return "DLinUCBRouter", params
    raise ContractError(f"Unknown core method: {name}")


def validate_config(config: dict[str, Any]) -> None:
    resolved = {name: frozen_method(config, name)[1] for name in CORE_METHODS}
    rl = resolved["RL_Decay_kNN"]
    global_matched = resolved["GlobalTrig_GlobalDec_matched"]
    global_dev = resolved["GlobalTrig_GlobalDec_dev"]
    hard_reset = resolved["LocalTrig_HardReset_kNN"]

    require(
        rl["z_thresh"]
        == global_matched["z_thresh"]
        == global_dev["z_thresh"]
        == hard_reset["z_thresh"],
        "All four trigger-based methods must share the frozen z_thresh",
    )
    require(
        rl["eta"] == global_matched["eta"],
        "GlobalTrig_GlobalDec_matched and RL_Decay_kNN must have matched eta",
    )
    for key in ("n_anchors", "block_min", "ref_min", "check_stride"):
        require(
            rl[key] == global_matched[key] == global_dev[key] == hard_reset[key],
            f"All four trigger-based methods must explicitly share {key}",
        )


@dataclass
class StreamGroup:
    warm_idx: np.ndarray
    base_idx: np.ndarray
    mix_idx: np.ndarray | None


def make_group(data: Dataset, seed: int, group: str) -> StreamGroup:
    rng = np.random.default_rng(seed)
    warm_parts = []
    stream_parts = []
    by_family = {}

    if group == "A":
        family_order = MAJOR_FAMS
        warm_counts = {family: 100 for family in family_order}
        stream_counts = {family: 560 for family in family_order}
    else:
        require(group == "B", f"Unknown scenario group {group}")
        family_order = tuple(LT_WARM_COUNTS)
        warm_counts = LT_WARM_COUNTS
        stream_counts = LT_STREAM_COUNTS

    for family in family_order:
        pool = data.test_idx[data.families[data.test_idx] == family]
        warm_count = warm_counts[family]
        stream_count = stream_counts[family]
        require(
            len(pool) >= warm_count + stream_count,
            f"{family}: need {warm_count + stream_count} untouched rows, got {len(pool)}",
        )
        permutation = rng.permutation(pool)
        warm_parts.append(permutation[:warm_count])
        selected = permutation[warm_count:warm_count + stream_count]
        stream_parts.append(selected)
        by_family[family] = selected

    warm = np.concatenate(warm_parts)
    base = rng.permutation(np.concatenate(stream_parts))
    mix = None
    if group == "A":
        first = np.concatenate([
            by_family[family][:MIX_FIRST_COUNTS[family]] for family in family_order
        ])
        second = np.concatenate([
            by_family[family][MIX_FIRST_COUNTS[family]:] for family in family_order
        ])
        require(len(first) == 1120 and len(second) == 1680, "Invalid S0_mix partition")
        mix = np.concatenate((rng.permutation(first), rng.permutation(second)))
        require(np.array_equal(np.sort(mix), np.sort(base)), "S0_mix pool changed")

    expected_warm, expected_stream = (500, 2800) if group == "A" else (600, 5000)
    require(len(warm) == expected_warm and len(base) == expected_stream,
            "Incorrect stream sizes")
    require(len(np.unique(warm)) == len(warm), "Repeated warm-start query")
    require(len(np.unique(base)) == len(base), "Repeated stream query")
    require(np.intersect1d(warm, base).size == 0, "Warm/stream overlap")
    selected_ids = set(data.sample_ids[np.concatenate((warm, base))].tolist())
    require(not (selected_ids & data.dev_ids), "Development query selected")
    require(np.isin(np.concatenate((warm, base)), data.test_idx).all(),
            "Selection contains a non-test query")
    return StreamGroup(warm, base, mix)


def build_router(
    core: Any,
    config: dict[str, Any],
    method: str,
    seed: int,
    data: Dataset,
    warm_idx: np.ndarray,
    warm_x: np.ndarray,
) -> tuple[Any, dict[str, Any]]:
    base, overrides = ABLATIONS.get(method, (method, {}))
    implementation, parameters = frozen_method(config, base)
    parameters.update(overrides)

    # The hard reset uses routing_core's explicit boolean _deleted mask via mode.
    if base == "LocalTrig_HardReset_kNN":
        require(
            parameters.get("mode") == "local_trig_hard_reset",
            "Hard reset requires mode='local_trig_hard_reset'",
        )

    context = {
        "seed": seed,
        "kmeans_seed": seed,
        "random_state": seed,
        "rng": np.random.default_rng(seed),
        "model_names": data.model_names,
        "models": data.model_names,
        "n_models": len(data.model_names),
        "n_arms": len(data.model_names),
        "embedding_dim": warm_x.shape[1],
        "dim": warm_x.shape[1],
        "d": warm_x.shape[1],
        "warm_X": warm_x.copy(),
        "X_warm": warm_x.copy(),
        "warm_embeddings": warm_x.copy(),
        "warm_scores": data.scores[warm_idx].copy(),
        "warm_rewards": data.scores[warm_idx].copy(),
        "warm_costs": data.costs[warm_idx].copy(),
        "warm_families": data.families[warm_idx].copy(),
    }
    # No stream outcomes, dev outcomes, or global model means are available here.
    if implementation:
        require(isinstance(implementation, str), "Router class must be a string")
        constructor = exported(core, implementation)
    else:
        constructor = exported(core, *CLASS_NAMES[base])

    router = invoke(constructor, context, explicit=parameters)
    resolved = {
        "base_method": base,
        "class": constructor.__name__,
        "parameters": parameters,
        "centered": not method.endswith("_uncentered"),
    }
    return router, resolved


def centered_arrays(
    core: Any,
    data: Dataset,
    warm_idx: np.ndarray,
    stream_idx: np.ndarray,
    centered: bool,
) -> tuple[np.ndarray, np.ndarray]:
    warm_raw = data.embeddings[warm_idx].copy()
    stream_raw = data.embeddings[stream_idx].copy()
    if not centered:
        return warm_raw, stream_raw
    function = exported(core, "center_with_warm_stats")
    result = function(warm_raw, stream_raw)
    require(
        isinstance(result, (tuple, list)) and len(result) >= 2,
        "center_with_warm_stats must return (warm_embeddings, stream_embeddings, ...)",
    )
    warm, stream = np.asarray(result[0]), np.asarray(result[1])
    require(warm.shape == warm_raw.shape and stream.shape == stream_raw.shape,
            "Centering changed embedding dimensions")
    require(np.isfinite(warm).all() and np.isfinite(stream).all(),
            "Centering produced non-finite embeddings")
    return warm, stream


def evaluation_context(
    data: Dataset,
    warm_idx: np.ndarray,
    stream_idx: np.ndarray,
    warm_x: np.ndarray,
    stream_x: np.ndarray,
    events: list[Any],
    seed: int,
    event_seed: int,
    group: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    warm_scores = data.scores[warm_idx].copy()
    warm_costs = data.costs[warm_idx].copy()
    stream_scores = data.scores[stream_idx].copy()
    stream_costs = data.costs[stream_idx].copy()
    families = data.families[stream_idx].copy()

    context = {
        "warm_X": warm_x,
        "X_warm": warm_x,
        "warm_embeddings": warm_x,
        "embs_warm": warm_x,
        "stream_X": stream_x,
        "X_stream": stream_x,
        "stream_embeddings": stream_x,
        "embs_stream": stream_x,
        "warm_scores": warm_scores,
        "warm_rewards": warm_scores,
        "Y_warm": warm_scores,
        "warm_costs": warm_costs,
        "C_warm": warm_costs,
        "warm_families": data.families[warm_idx].copy(),
        "stream_scores": stream_scores,
        "stream_rewards": stream_scores,
        "base_scores": stream_scores,
        "base_rewards": stream_scores,
        "Y_stream": stream_scores,
        "stream_costs": stream_costs,
        "C_stream": stream_costs,
        "stream_families": families,
        "families": families,
        "model_names": data.model_names,
        "models": data.model_names,
        "events": events,
        "drift_events": events,
        "seed": seed,
        "router_seed": seed,
        "event_seed": event_seed,
        "drift_seed": event_seed,
        "rng": np.random.default_rng(seed),
        "event_rng": np.random.default_rng(event_seed),
        "rare_families": list(RARE_FAMS) if group == "B" else [],
        "warm_sample_ids": data.sample_ids[warm_idx].copy(),
        "stream_sample_ids": data.sample_ids[stream_idx].copy(),
        "T": len(stream_idx),
        "n_steps": len(stream_idx),
        "return_step_gaps": True,
    }
    evaluation = config.get("evaluation", {})
    require(isinstance(evaluation, Mapping), "evaluation config must be an object")
    collision = set(evaluation) & set(context)
    require(not collision, f"evaluation config overrides protected inputs: {collision}")
    context.update(evaluation)
    return context


def run_evaluation(
    core: Any, router: Any, context: dict[str, Any]
) -> tuple[dict[str, Any], Any]:
    """Apply routing_core drift events and evaluate causally on the stream."""
    apply_events = exported(core, "apply_drift_events")
    evaluator = exported(core, "evaluate_router_on_stream")

    scores_mod, masks, per_event_meta = apply_events(
        context["stream_scores"].copy(),
        context["families"],
        list(context["models"]),
        context["events"],
        context["event_seed"],
    )
    scores_mod = np.asarray(scores_mod)
    require(
        scores_mod.shape == context["stream_scores"].shape,
        "Drift application changed score shape",
    )
    require(np.isfinite(scores_mod).all(), "Non-finite drifted scores")

    lam_cost = float(_WORKER["config"].get("lam_cost_default", 0.50))
    rare_fams = context["rare_families"] or None
    result = evaluator(
        router,
        context["warm_X"],
        context["warm_scores"],
        context["warm_costs"],
        context["stream_X"],
        scores_mod,
        context["stream_costs"],
        context["families"],
        masks,
        per_event_meta,
        lam_cost=lam_cost,
        rare_families=rare_fams,
    )
    require(isinstance(result, Mapping), "Evaluator must return a metrics mapping")
    result = dict(result)
    require("step_gaps" in result, "Evaluator must return exact step_gaps")
    gaps = np.asarray(result["step_gaps"])
    require(gaps.shape == (context["T"],),
            f"Expected one step_gap per query; got {gaps.shape}")
    require(np.isfinite(gaps).all(), "Non-finite step_gaps")
    result["step_gaps"] = gaps.copy()
    return result, masks


def worker_init(root_string: str, config: dict[str, Any], output_queue: Any) -> None:
    root = Path(root_string)
    core = import_core(root)
    data = load_dataset(root, core, config)
    _WORKER.update(
        root=root, core=core, config=config, data=data, queue=output_queue
    )


def worker_job(
    seed: int,
    group_name: str,
    suite: str,
    completed: set[tuple[str, str, int]],
    fingerprint: str,
) -> dict[str, Any]:
    started = time.monotonic()
    core = _WORKER["core"]
    config = _WORKER["config"]
    data: Dataset = _WORKER["data"]
    output_queue = _WORKER["queue"]
    layout = make_group(data, seed, group_name)
    scenarios = SCENARIOS_A if group_name == "A" else SCENARIOS_B
    if suite == "ablations":
        scenarios = tuple(s for s in scenarios if s in ABLATION_SCENARIOS)
    methods = CORE_METHODS if suite == "core" else tuple(ABLATIONS)
    anchor = "S0" if group_name == "A" else "LT_S0"
    require(scenarios[0] == anchor, "Anchor must run first")

    emitted = 0
    completed_batches = 0
    for method in methods:
        pending = {
            scenario for scenario in scenarios
            if (scenario, method, seed) not in completed
        }
        if not pending:
            continue

        batch_start = time.monotonic()
        anchor_gaps = None
        anchor_chosen_u = None
        anchor_oracle_u = None
        anchor_warm_sha = None
        anchor_stream_sha = None
        # If a downstream row is missing, rerun an already-checkpointed anchor.
        # A compact JSONL never provides enough information to reconstruct it.
        needs_anchor = any(
            scenario not in (anchor, "S0_mix") for scenario in pending
        )

        for scenario in scenarios:
            must_run = scenario in pending or (scenario == anchor and needs_anchor)
            if not must_run:
                continue

            stream_idx = layout.mix_idx if scenario == "S0_mix" else layout.base_idx
            require(stream_idx is not None, "Missing S0_mix stream")
            warm_sha = ids_digest(data.sample_ids[layout.warm_idx])
            stream_sha = ids_digest(data.sample_ids[stream_idx])
            warm_x, stream_x = centered_arrays(
                core, data, layout.warm_idx, stream_idx,
                centered=not method.endswith("_uncentered"),
            )
            router, method_spec = build_router(
                core, config, method, seed, data, layout.warm_idx, warm_x
            )
            event_seed = seed * 1000 + SCENARIO_IDS[scenario]
            events = [core.DriftEvent(*spec) for spec in EVENT_SPECS[scenario]]
            context = evaluation_context(
                data, layout.warm_idx, stream_idx, warm_x, stream_x,
                events, seed, event_seed, group_name, config,
            )
            result, masks = run_evaluation(core, router, context)

            if scenario == anchor:
                anchor_gaps = result["step_gaps"].copy()
                anchor_chosen_u = result["step_chosen_u"].copy()
                anchor_oracle_u = result["step_oracle_u"].copy()
                anchor_warm_sha = warm_sha
                anchor_stream_sha = stream_sha
            elif EVENT_SPECS[scenario]:
                require(anchor_gaps is not None, "Missing in-memory paired anchor")
                require(masks is not None, "Missing routing_core event masks")
                require(
                    warm_sha == anchor_warm_sha and stream_sha == anchor_stream_sha,
                    "Counterfactual anchor warm/stream ID order mismatch",
                )
                decomposition = core.compute_s0_counterfactual_decomposition(
                    result["step_gaps"], anchor_gaps, masks
                )
                require(isinstance(decomposition, Mapping),
                        "Counterfactual decomposition must return a mapping")
                decomposition = dict(decomposition)
                # Separate chosen-utility and oracle-utility shifts so oracle shifts
                # under drift are never conflated with routing policy losses.
                diff_cu = np.asarray(result["step_chosen_u"], dtype=np.float64) - np.asarray(anchor_chosen_u, dtype=np.float64)
                diff_ou = np.asarray(result["step_oracle_u"], dtype=np.float64) - np.asarray(anchor_oracle_u, dtype=np.float64)
                decomposition["delta_cf_chosen_u_total"] = float(np.sum(diff_cu, dtype=np.float64))
                decomposition["delta_cf_oracle_u_total"] = float(np.sum(diff_ou, dtype=np.float64))
                decomposition["delta_cf_chosen_u_active_drift"] = float(np.sum(diff_cu[masks["active_drift"]], dtype=np.float64))
                decomposition["delta_cf_oracle_u_active_drift"] = float(np.sum(diff_ou[masks["active_drift"]], dtype=np.float64))
                decomposition["delta_cf_chosen_u_clean_post"] = float(np.sum(diff_cu[masks["clean_post"]], dtype=np.float64))
                decomposition["delta_cf_oracle_u_clean_post"] = float(np.sum(diff_ou[masks["clean_post"]], dtype=np.float64))
                result["counterfactual_vs_s0"] = decomposition
                # Preserve delta_cf_* at top level when supplied by the core.
                for key, value in decomposition.items():
                    if key.startswith("delta_cf_"):
                        require(key not in result, f"Duplicate result metric {key}")
                        result[key] = value

            if scenario not in pending:
                continue

            result.pop("step_gaps", None)
            result.pop("step_chosen_u", None)
            result.pop("step_oracle_u", None)
            result.pop("trigger_events", None)
            metadata = {
                "schema_version": 1,
                "suite": suite,
                "scenario": scenario,
                "scenario_group": group_name,
                "scenario_id": SCENARIO_IDS[scenario],
                "method": method,
                "seed": seed,
                "event_seed": event_seed,
                "anchor": anchor if EVENT_SPECS[scenario] else None,
                "run_fingerprint": fingerprint,
                "method_spec": method_spec,
                "warm_size": len(layout.warm_idx),
                "stream_size": len(stream_idx),
                "warm_ids_sha256": warm_sha,
                "stream_ids_sha256": stream_sha,
                "events": EVENT_SPECS[scenario],
            }
            require(not (set(result) & set(metadata)),
                    "Evaluator metrics collide with runner metadata")
            record = {**metadata, **result}
            # Validate inside the worker before reporting success.
            serialized = canonical_json(record)
            output_queue.put(("record", serialized))
            emitted += 1

        output_queue.put((
            "batch",
            {
                "seed": seed,
                "group": group_name,
                "method": method,
                "records": len(pending),
                "elapsed": time.monotonic() - batch_start,
            },
        ))
        completed_batches += 1

    return {
        "seed": seed,
        "group": group_name,
        "records": emitted,
        "batches": completed_batches,
        "elapsed": time.monotonic() - started,
    }


class LockedJSONL:
    """Single-writer append log with per-record durability and torn-tail repair."""

    def __init__(self, path: Path):
        self.path = path
        self.lock_path = path.with_suffix(path.suffix + ".lock")
        self.lock_handle = None
        self.handle = None

    def __enter__(self) -> "LockedJSONL":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock_handle = self.lock_path.open("a+b")
        self.lock_handle.seek(0, os.SEEK_END)
        if self.lock_handle.tell() == 0:
            self.lock_handle.write(b"\0")
            self.lock_handle.flush()
        self.lock_handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self.lock_handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(
                    self.lock_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB
                )
        except OSError:
            self.lock_handle.close()
            self.lock_handle = None
            raise ContractError(f"Another runner owns {self.path}") from None
        self.handle = self.path.open("a+b")
        return self

    def load(
        self,
        suite: str,
        fingerprint: str,
        expected: set[tuple[str, str, int]],
    ) -> set[tuple[str, str, int]]:
        self.handle.seek(0)
        done = set()
        line_number = 0
        while True:
            start = self.handle.tell()
            raw = self.handle.readline()
            if not raw:
                break
            line_number += 1
            has_newline = raw.endswith(b"\n")
            try:
                record = json.loads(raw)
            except (json.JSONDecodeError, UnicodeDecodeError):
                if has_newline:
                    raise ContractError(
                        f"Corrupt complete JSONL line {line_number} in {self.path}"
                    ) from None
                # Only an incomplete final line can be safely discarded.
                require(not self.handle.read(1), "Corrupt non-final JSONL line")
                self.handle.seek(start)
                self.handle.truncate()
                self.handle.flush()
                os.fsync(self.handle.fileno())
                print(
                    f"恢复：移除了末尾未完成记录（第 {line_number} 行）。",
                    file=sys.stderr, flush=True,
                )
                break
            require(isinstance(record, dict), f"Invalid JSONL record {line_number}")
            require(record.get("suite") == suite, "Checkpoint suite mismatch")
            require(
                record.get("run_fingerprint") == fingerprint,
                "Checkpoint provenance is missing or differs from current inputs; "
                "do not mix results from different configurations or implementations",
            )
            key = (record["scenario"], record["method"], record["seed"])
            require(key in expected, f"Unexpected checkpoint key: {key}")
            require(key not in done, f"Duplicate checkpoint key: {key}")
            require("step_gaps" not in record and "trigger_events" not in record,
                    "Checkpoint contains raw traces")
            if EVENT_SPECS[key[0]]:
                require("counterfactual_vs_s0" in record,
                        f"Missing paired counterfactual in checkpoint: {key}")
            done.add(key)
            if not has_newline:
                self.handle.seek(0, os.SEEK_END)
                self.handle.write(b"\n")
                self.handle.flush()
                os.fsync(self.handle.fileno())
                break
        self.handle.seek(0, os.SEEK_END)
        return done

    def append(self, serialized: str) -> None:
        require("\n" not in serialized, "JSONL record contains a literal newline")
        self.handle.write(serialized.encode("utf-8") + b"\n")
        self.handle.flush()
        os.fsync(self.handle.fileno())

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.handle is not None:
            self.handle.close()
        if self.lock_handle is not None:
            try:
                self.lock_handle.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(self.lock_handle.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self.lock_handle.fileno(), fcntl.LOCK_UN)
            finally:
                self.lock_handle.close()


def provenance(root: Path, suite: str, data: Dataset) -> tuple[str, dict[str, Any]]:
    paths = (
        "docs/split_manifest.json",
        "docs/frozen_phase2_config.json",
        "data/routerbench_0shot.pkl",
        "data/routerbench_0shot_bge_small_tok510.npz",
        "src/routing_core.py",
        "src/run_phase2_suite.py",
    )
    description = {
        "schema_version": 1,
        "suite": suite,
        "files": {name: sha256_file(root / name) for name in paths},
        "seeds": SEEDS,
        "scenario_ids": SCENARIO_IDS,
        "events": EVENT_SPECS,
        "test_size": len(data.test_idx),
        "test_ids_sha256": ids_digest(data.sample_ids[data.test_idx]),
        "dev_ids_sha256": ids_digest(sorted(data.dev_ids)),
        "model_names": data.model_names,
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "thread_limits": {
            name: os.environ[name] for name in (
                "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"
            )
        },
    }
    fingerprint = hashlib.sha256(
        canonical_json(description).encode("utf-8")
    ).hexdigest()
    return fingerprint, description


def format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=("core", "ablations"))
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args(argv)
    require(args.workers > 0, "--workers must be positive")

    root = Path(__file__).resolve().parents[1]
    config = read_json(root / "docs" / "frozen_phase2_config.json")
    validate_config(config)
    core = import_core(root)
    for name in (
        "DriftEvent",
        "center_with_warm_stats",
        "evaluate_router_on_stream",
        "compute_s0_counterfactual_decomposition",
    ):
        exported(core, name)

    print("正在校验去重、嵌入对齐、冻结配置及开发集隔离……", flush=True)
    data = load_dataset(root, core, config)
    fingerprint, manifest = provenance(root, args.suite, data)

    methods = CORE_METHODS if args.suite == "core" else tuple(ABLATIONS)
    scenarios = SCENARIOS_A + SCENARIOS_B
    if args.suite == "ablations":
        scenarios = tuple(s for s in scenarios if s in ABLATION_SCENARIOS)
    expected = {
        (scenario, method, seed)
        for seed in SEEDS for scenario in scenarios for method in methods
    }
    expected_count = 1760 if args.suite == "core" else 600
    require(len(expected) == expected_count, "Incorrect experiment grid")

    # Validate all pools for all seeds before writing any experiment results.
    for seed in SEEDS:
        make_group(data, seed, "A")
        make_group(data, seed, "B")
    del data

    result_path = root / "results" / f"phase2_{args.suite}_per_seed.jsonl"
    audit_path = result_path.with_suffix(".manifest.json")

    with LockedJSONL(result_path) as output:
        done = output.load(args.suite, fingerprint, expected)
        if audit_path.exists():
            previous = read_json(audit_path)
            require(previous.get("run_fingerprint") == fingerprint,
                    "Audit manifest does not match this experiment")
        else:
            payload = {"run_fingerprint": fingerprint, **manifest}
            temporary = audit_path.with_name(
                f".{audit_path.name}.{os.getpid()}.tmp"
            )
            try:
                with temporary.open("x", encoding="utf-8", newline="\n") as handle:
                    handle.write(canonical_json(payload) + "\n")
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, audit_path)
            finally:
                if temporary.exists():
                    temporary.unlink()

        initial_done = len(done)
        remaining = expected - done
        print(
            f"{args.suite}: {len(methods)} 个方法，{len(scenarios)} 个场景，"
            f"{len(SEEDS)} 个配对种子；已完成 {initial_done}/{len(expected)}。",
            flush=True,
        )
        if not remaining:
            print(f"全部实验已完成：{result_path}", flush=True)
            return 0

        jobs = []
        batch_total = 0
        for seed in SEEDS:
            for group_name, group_scenarios in (("A", SCENARIOS_A), ("B", SCENARIOS_B)):
                selected = tuple(s for s in group_scenarios if s in scenarios)
                active_methods = [
                    method for method in methods
                    if any((s, method, seed) in remaining for s in selected)
                ]
                if active_methods:
                    jobs.append((seed, group_name))
                    batch_total += len(active_methods)

        started = time.monotonic()
        batches_done = 0
        written = 0
        returned_records = 0
        returned_batches = 0
        errors = []
        context = mp.get_context("spawn")

        with context.Manager() as manager:
            result_queue = manager.Queue()
            with concurrent.futures.ProcessPoolExecutor(
                max_workers=min(args.workers, len(jobs)),
                mp_context=context,
                initializer=worker_init,
                initargs=(str(root), config, result_queue),
            ) as executor:
                futures = {
                    executor.submit(
                        worker_job, seed, group_name, args.suite,
                        done.copy(), fingerprint,
                    ): (seed, group_name)
                    for seed, group_name in jobs
                }
                pending_futures = set(futures)

                def consume(message: tuple[str, Any]) -> None:
                    nonlocal written, batches_done
                    kind, payload = message
                    if kind == "record":
                        record = json.loads(payload)
                        key = (record["scenario"], record["method"], record["seed"])
                        require(key in expected, f"Worker emitted unexpected key {key}")
                        require(key not in done, f"Worker emitted duplicate key {key}")
                        require(record["run_fingerprint"] == fingerprint,
                                "Worker provenance mismatch")
                        output.append(payload)
                        done.add(key)
                        written += 1
                    elif kind == "batch":
                        batches_done += 1
                        elapsed = time.monotonic() - started
                        eta = (
                            elapsed * (batch_total - batches_done) / batches_done
                            if batches_done else 0.0
                        )
                        print(
                            f"[{batches_done}/{batch_total}] "
                            f"seed={payload['seed']} group={payload['group']} "
                            f"method={payload['method']} "
                            f"新增={payload['records']} "
                            f"批次耗时={format_duration(payload['elapsed'])} "
                            f"累计={format_duration(elapsed)} "
                            f"ETA={format_duration(eta)} "
                            f"记录={len(done)}/{len(expected)}",
                            flush=True,
                        )
                    else:
                        raise ContractError(f"Unknown worker message: {kind}")

                while pending_futures:
                    try:
                        consume(result_queue.get(timeout=0.25))
                    except queue.Empty:
                        pass

                    completed_futures = [
                        future for future in pending_futures if future.done()
                    ]
                    for future in completed_futures:
                        pending_futures.remove(future)
                        try:
                            summary = future.result()
                            returned_records += summary["records"]
                            returned_batches += summary["batches"]
                        except Exception:
                            seed, group_name = futures[future]
                            errors.append((seed, group_name, traceback.format_exc()))
                            print(
                                f"任务失败：seed={seed} group={group_name}；"
                                "已写入记录保留，其他任务继续。",
                                file=sys.stderr, flush=True,
                            )

                # Manager.Queue.put is synchronous. After every future returns,
                # all successfully enqueued records are available for draining.
                while True:
                    try:
                        consume(result_queue.get_nowait())
                    except queue.Empty:
                        break

        if errors:
            for seed, group_name, error in errors:
                print(
                    f"\nseed={seed}, group={group_name}\n{error}",
                    file=sys.stderr,
                )
            print(
                f"实验未全部完成：{len(done)}/{len(expected)}。"
                f"修复错误后以相同命令恢复：{result_path}",
                file=sys.stderr, flush=True,
            )
            return 1

        require(written == returned_records, "Lost or extra worker records")
        require(batches_done == returned_batches == batch_total,
                "Lost or extra batch-completion messages")
        require(done == expected, f"Missing {len(expected - done)} experiment records")
        print(
            f"完成：{len(done)}/{len(expected)} 条记录，"
            f"本次新增 {written} 条，"
            f"耗时 {format_duration(time.monotonic() - started)}。\n"
            f"结果：{result_path}\n"
            f"审计：{audit_path}",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    mp.freeze_support()
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print(
            "\n已中断；已持久化的完整记录可在下次运行时恢复。",
            file=sys.stderr, flush=True,
        )
        raise SystemExit(130)
    except ContractError as error:
        print(f"实验契约校验失败：{error}", file=sys.stderr, flush=True)
        raise SystemExit(2)
