#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 2 统计分析及 CVPR 图件生成器。

运行：
    python src/analyze_phase2_results.py
    python src/analyze_phase2_results.py --allow-partial

依赖：numpy、scipy、matplotlib、src.routing_core。

严格模式要求完整的 1,760 条 core 和 600 条 ablation 记录。
--allow-partial 仅放宽覆盖率要求；不放宽重复记录、哈希、反事实恒等式
或已观察到的确定性复现差异检查。部分结果不得用于论文确认性结论。

统计检验直接调用 routing_core；本文件仅计算描述统计及 pointwise
Student-t CI。若 routing_core 返回无法识别的结构，明确报错，
不会自行替换检验或推断缺失的 p 值。
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import itertools
import json
import math
import numbers
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

import numpy as np
from scipy.stats import t as student_t

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.routing_core import compute_paired_stats, holm_bonferroni


SEEDS = list(range(201, 211))
SCENARIOS_A = [
    "S0", "S0_mix", "S1_sev", "S1_mod", "S1_unseen",
    "S2_seq", "S3_global", "Recovery",
]
SCENARIOS_B = ["LT_S0", "LT_clean", "LT_drift"]
SCENARIOS = SCENARIOS_A + SCENARIOS_B
ABLATION_SCENARIOS = ["S0", "S1_sev", "S3_global", "LT_S0", "LT_clean"]
LOCALIZED = ["S1_sev", "S1_mod", "S1_unseen", "S2_seq", "LT_clean"]
DRIFT = [
    "S1_sev", "S1_mod", "S1_unseen", "S2_seq", "S3_global",
    "Recovery", "LT_clean", "LT_drift",
]
DECOMPOSITION_SCENARIOS = [
    "S1_sev", "S1_unseen", "S2_seq", "S3_global",
    "Recovery", "LT_clean", "LT_drift",
]
CORE_METHODS = [
    "BestFixed", "Cheapest", "Stationary_kNN", "GlobalClock_kNN",
    "ModelClock_kNN_dev", "ModelClock_kNN_drift", "SlidingWindow_kNN",
    "LocalClock_kNN_dev", "LocalClock_kNN_drift",
    "GlobalTrig_GlobalDec_matched", "GlobalTrig_GlobalDec_dev",
    "LocalTrig_HardReset_kNN", "RL_Decay_kNN",
    "DiscountedLinUCB_Fixed", "ParetoBanditStyle", "dLinUCB_MultiSlave",
]
FOCAL = "RL_Decay_kNN"
MATCHED = "GlobalTrig_GlobalDec_matched"
DEV = "GlobalTrig_GlobalDec_dev"
HARD = "LocalTrig_HardReset_kNN"
MODEL = "ModelClock_kNN_drift"
LOCAL = "LocalClock_kNN_drift"
COMPARATORS = [
    "Stationary_kNN", MODEL, LOCAL, MATCHED, DEV, HARD,
    "DiscountedLinUCB_Fixed", "ParetoBanditStyle",
]
H2_COMPARATORS = [
    MODEL, MATCHED, DEV, "DiscountedLinUCB_Fixed", "ParetoBanditStyle",
]
ABLATIONS = {
    "ModelClock_drift_abs_neff": MODEL,
    "ModelClock_drift_cutoff005": MODEL,
    "ModelClock_drift_abs_and_cutoff005": MODEL,
    "RL_Decay_abs_neff": FOCAL,
    "RL_Decay_cutoff005": FOCAL,
    "RL_Decay_eta2.5": FOCAL,
    "RL_Decay_eta5.0": FOCAL,
    "RL_Decay_eta8.0": FOCAL,
    "RL_Decay_naive_z": FOCAL,
    "RL_Decay_uncentered": FOCAL,
    "Stationary_kNN_uncentered": "Stationary_kNN",
    "ModelClock_drift_uncentered": MODEL,
}
EVENTS = {
    "S1_sev": ["yi_hella_sev"],
    "S1_mod": ["yi_hella_mod"],
    "S1_unseen": ["gpt4_wino_sev"],
    "S2_seq": ["yi_hella_seq", "gpt35_gsm_seq"],
    "S3_global": ["yi_global_sev"],
    "Recovery": ["yi_hella_rec"],
    "LT_clean": ["lt_yi_hella"],
    "LT_drift": ["lt_gpt35_mbpp", "lt_mixtral_cons"],
}
NUMERIC_METRICS = [
    "cum_gap", "mean_gap", "pre_drift_cum_gap", "post_drift_cum_gap",
    "active_drift_cum_gap", "active_drift_mean_gap",
    "post_recovery_cum_gap", "post_recovery_mean_gap",
    "clean_post_cum_gap", "clean_post_mean_gap",
    "never_drifted_post_cum_gap", "never_drifted_macro_gap",
    "rare_clean_mean_gap", "mean_quality", "mean_est_cost_usd",
    "total_est_cost_usd", "mean_utility", "n_triggers", "n_checks",
    "triggers_per_1k_checks", "total_decayed_weight", "clean_decayed_mass",
    "clean_post_triggers", "out_of_region_triggers", "max_slaves_observed",
    "decision_p50_ms", "decision_p95_ms", "update_p50_ms",
]
CF_METRICS = [
    "delta_cf_total", "delta_cf_pre", "delta_cf_post",
    "delta_cf_active_drift", "delta_cf_post_recovery",
    "delta_cf_clean_post", "delta_cf_never_drifted_post",
    "delta_cf_chosen_u_total", "delta_cf_oracle_u_total",
    "delta_cf_chosen_u_active_drift", "delta_cf_oracle_u_active_drift",
    "delta_cf_chosen_u_clean_post", "delta_cf_oracle_u_clean_post",
]
DRIFT_EXTRA = [
    "chosen_cum_u", "oracle_cum_u", "decayed_mass_on_clean_trigger_queries",
]
HASH_KEYS = ["warm_ids_sha256", "stream_ids_sha256"]
LATENCY = ["decision_p50_ms", "decision_p95_ms", "update_p50_ms"]
DELAYS = ["delay_global", "delay_region_arrivals", "delay_target_model_obs"]
CI_LABEL = "pointwise 95% Student-t CI (not simultaneous)"
PALETTE = [
    "#0072B2", "#E69F00", "#009E73", "#D55E00",
    "#CC79A7", "#56B4E9", "#000000", "#8A7F00",
]
SHORT = {
    "Stationary_kNN": "Stationary",
    "GlobalClock_kNN": "Global clock",
    "ModelClock_kNN_dev": "Model clock (dev)",
    MODEL: "Model clock (drift)",
    LOCAL: "Local clock (drift)",
    MATCHED: "Global trigger (matched)",
    DEV: "Global trigger (dev)",
    HARD: "Local hard reset",
    FOCAL: "RL-Decay",
    "DiscountedLinUCB_Fixed": "Discounted LinUCB",
    "ParetoBanditStyle": "Pareto bandit",
    "dLinUCB_MultiSlave": "Multi-slave LinUCB",
}
WARNINGS: list[str] = []
PARTIAL = False


def require(condition: bool, message: str) -> None:
    """不使用可被 python -O 禁用的 assert。"""
    if not condition:
        raise AssertionError(message)


def coverage(condition: bool, message: str) -> None:
    if condition:
        return
    if PARTIAL:
        WARNINGS.append(message)
    else:
        raise AssertionError(message)


def finite_number(value: Any) -> bool:
    return (
        isinstance(value, numbers.Real)
        and not isinstance(value, (bool, np.bool_))
        and math.isfinite(float(value))
    )


def jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return jsonable(value.tolist())
    if isinstance(value, np.generic):
        return jsonable(value.item())
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, Path):
        return str(value)
    return value


def describe(values: Iterable[float]) -> dict:
    a = np.asarray(list(values), dtype=float)
    require(bool(np.all(np.isfinite(a))), "描述统计输入包含非有限值")
    n = int(a.size)
    if not n:
        return {
            "n": 0, "mean": None, "std": None, "ci95_half": None,
            "ci95_low": None, "ci95_high": None, "median": None,
            "ci_label": CI_LABEL,
        }
    mean = float(np.mean(a))
    sd = float(np.std(a, ddof=1)) if n >= 2 else None
    half = (
        float(student_t.ppf(0.975, n - 1) * sd / math.sqrt(n))
        if n >= 2 else None
    )
    return {
        "n": n, "mean": mean, "std": sd, "ci95_half": half,
        "ci95_low": mean - half if half is not None else None,
        "ci95_high": mean + half if half is not None else None,
        "median": float(np.median(a)), "ci_label": CI_LABEL,
    }


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8-sig") as handle:
        obj = json.load(handle)
    require(isinstance(obj, dict), f"{path}: 顶层必须是对象")
    return obj


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_value(record: dict, key: str) -> str:
    candidates = []
    for container in (
        record, record.get("metadata", {}), record.get("alignment", {}),
        record.get("counterfactual_vs_s0", {}),
    ):
        if isinstance(container, dict) and key in container:
            candidates.append(container[key])
    require(bool(candidates), f"缺少 {key}: {record.get('method')}/{record.get('scenario')}")
    require(
        all(isinstance(x, str) and re.fullmatch(r"[0-9a-fA-F]{64}", x)
            for x in candidates),
        f"{key} 不是有效 SHA-256",
    )
    normalized = [x.lower() for x in candidates]
    require(len(set(normalized)) == 1, f"同一记录内 {key} 不一致")
    return normalized[0]


def aligned(a: dict, b: dict, context: str) -> None:
    require(a["seed"] == b["seed"], f"{context}: seed 不一致")
    for key in HASH_KEYS:
        require(hash_value(a, key) == hash_value(b, key),
                f"{context}: {key} 不一致")
    for key in ("warm_size", "stream_size"):
        require(a[key] == b[key], f"{context}: {key} 不一致")


def load_records(path: Path, methods: list[str], scenarios: list[str]) -> dict:
    index = {}
    if not path.exists():
        coverage(False, f"缺少输入文件：{path}")
        return index
    with path.open("r", encoding="utf-8-sig") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: 非法 JSON") from exc
            require(isinstance(r, dict), f"{path}:{line_no}: 记录必须是对象")
            for key in [
                "suite", "method", "scenario", "scenario_group", "seed",
                "anchor", "warm_size", "stream_size", "per_event",
                "per_family_post_mean_gap",
            ] + NUMERIC_METRICS:
                require(key in r, f"{path}:{line_no}: 缺少 {key}")
            m, s, seed = r["method"], r["scenario"], r["seed"]
            require(m in methods and s in scenarios, f"未知方法/场景：{m}/{s}")
            require(type(seed) is int and seed in SEEDS, f"非法 seed：{seed}")
            require(r["scenario_group"] == ("A" if s in SCENARIOS_A else "B"),
                    f"{m}/{s}: scenario_group 不匹配")
            for key in ("warm_size", "stream_size"):
                require(type(r[key]) is int and r[key] > 0,
                        f"{m}/{s}: {key} 必须为正整数")
            for key in HASH_KEYS:
                hash_value(r, key)
            for key in NUMERIC_METRICS:
                require(r[key] is None or finite_number(r[key]),
                        f"{m}/{s}/{seed}: {key} 非有限数")
            for key in [
                "cum_gap", "n_triggers", "n_checks", "triggers_per_1k_checks",
                "clean_decayed_mass", "clean_post_triggers",
            ] + LATENCY:
                require(finite_number(r[key]), f"{m}/{s}/{seed}: {key} 不得为空")
            if s in SCENARIOS_B:
                require(finite_number(r["rare_clean_mean_gap"]),
                        f"{m}/{s}/{seed}: Group B rare_clean_mean_gap 不得为空")
            require(isinstance(r["per_family_post_mean_gap"], dict),
                    "per_family_post_mean_gap 必须为对象")
            require(all(finite_number(v)
                        for v in r["per_family_post_mean_gap"].values()),
                    "per_family_post_mean_gap 包含非有限值")
            require(isinstance(r["per_event"], list), "per_event 必须为列表")
            event_names = []
            for event in r["per_event"]:
                for key in [
                    "name", "active_cum_gap", "active_mean_gap",
                    "post_recovery_cum_gap", "post_recovery_mean_gap",
                    "detected", *DELAYS, "n_attributed_triggers",
                    "out_of_region_triggers", "first_hit_t",
                ]:
                    require(key in event, f"{m}/{s}/{seed}: 事件缺少 {key}")
                require(type(event["detected"]) is bool, "detected 必须为布尔值")
                event_names.append(event["name"])
                for key, value in event.items():
                    if key not in ("name", "detected"):
                        require(value is None or finite_number(value),
                                f"{m}/{s}/{seed}: 事件 {key} 非有限数")
                if event["detected"]:
                    require(all(finite_number(event[k]) and event[k] >= 0
                                for k in DELAYS),
                            f"{m}/{s}/{seed}: 已检测事件的延迟无效")
            require(len(event_names) == len(set(event_names)), "重复事件")
            require(set(event_names) == set(EVENTS.get(s, [])),
                    f"{m}/{s}/{seed}: 事件集合不匹配：{event_names}")
            if s in DRIFT:
                expected_anchor = "LT_S0" if s in SCENARIOS_B else "S0"
                require(r["anchor"] == expected_anchor,
                        f"{m}/{s}/{seed}: anchor 不正确")
                for key in CF_METRICS + DRIFT_EXTRA:
                    require(key in r and finite_number(r[key]),
                            f"{m}/{s}/{seed}: 缺少/无效 {key}")
                require(isinstance(r.get("counterfactual_vs_s0"), dict),
                        "缺少 counterfactual_vs_s0")
                residual = r["delta_cf_total"] - (
                    r["delta_cf_oracle_u_total"] - r["delta_cf_chosen_u_total"]
                )
                require(abs(residual) < 1e-6,
                        f"{m}/{s}/{seed}: 反事实恒等式失败，残差={residual}")
                for key in CF_METRICS:
                    nested = r["counterfactual_vs_s0"]
                    if key in nested:
                        require(finite_number(nested[key]) and
                                abs(r[key] - nested[key]) < 1e-6,
                                f"{m}/{s}/{seed}: 嵌套反事实字段不一致：{key}")
                for container in (r, r["counterfactual_vs_s0"]):
                    if "query_order_identical_to_anchor" in container:
                        require(container["query_order_identical_to_anchor"] is True,
                                f"{m}/{s}/{seed}: query_order_identical_to_anchor 非 True")
            key = (m, s, seed)
            require(key not in index, f"{path}:{line_no}: 重复记录 {key}")
            index[key] = r
    expected = set(itertools.product(methods, scenarios, SEEDS))
    missing = sorted(expected - set(index))
    coverage(not missing,
             f"{path.name}: 实际 {len(index)} / 预期 {len(expected)} 条；"
             f"缺少 {len(missing)} 条，前 12 项={missing[:12]}")
    return index


def validate_alignment(index: dict) -> dict:
    groups = defaultdict(list)
    for r in index.values():
        groups[(r["scenario"], r["seed"])].append(r)
    cross_checks = 0
    for key, records in groups.items():
        for r in records[1:]:
            aligned(records[0], r, f"跨方法 {key}")
            cross_checks += 1
    anchor_checks, missing_anchors = 0, []
    max_identity_residual = 0.0
    for (m, s, seed), r in index.items():
        if s not in DRIFT:
            continue
        anchor_key = (m, r["anchor"], seed)
        if anchor_key not in index:
            missing_anchors.append(anchor_key)
            continue
        a = index[anchor_key]
        aligned(r, a, f"漂移/anchor {m}/{s}/{seed}")
        anchor_checks += 1
        residual = abs(r["delta_cf_total"] - (
            r["delta_cf_oracle_u_total"] - r["delta_cf_chosen_u_total"]
        ))
        max_identity_residual = max(max_identity_residual, residual)
        require(abs(r["delta_cf_total"] - (r["cum_gap"] - a["cum_gap"])) < 1e-6,
                f"{m}/{s}/{seed}: delta_cf_total 与 anchor cum_gap 差不一致")
        for metric, delta in [
            ("chosen_cum_u", "delta_cf_chosen_u_total"),
            ("oracle_cum_u", "delta_cf_oracle_u_total"),
        ]:
            if metric in a and finite_number(a[metric]):
                require(abs(r[delta] - (r[metric] - a[metric])) < 1e-6,
                        f"{m}/{s}/{seed}: {delta} 与 anchor 不一致")
    coverage(not missing_anchors, f"缺少漂移 anchor：{missing_anchors[:12]}")
    return {
        "cross_method_alignment_checks": cross_checks,
        "drift_anchor_alignment_checks": anchor_checks,
        "missing_anchor_keys": missing_anchors,
        "max_counterfactual_identity_residual": max_identity_residual,
        "query_order_evidence": "stream_ids_sha256 agreement; explicit flags checked when present",
    }


def reproducibility(index: dict) -> dict:
    differences, paths, pairs = [], [], []
    excluded = set(LATENCY)

    def compare(a: Any, b: Any, path: str) -> None:
        if a is None or b is None:
            require(a is None and b is None, f"复现 null 不一致：{path}")
        elif isinstance(a, bool) or isinstance(b, bool):
            require(type(a) is type(b) and a == b, f"复现布尔值不一致：{path}")
        elif finite_number(a) and finite_number(b):
            differences.append(abs(float(a) - float(b)))
            paths.append(path)
        elif isinstance(a, dict) and isinstance(b, dict):
            require(set(a) == set(b), f"复现字典字段不一致：{path}")
            for k in sorted(a):
                compare(a[k], b[k], f"{path}.{k}")
        elif isinstance(a, list) and isinstance(b, list):
            require(len(a) == len(b), f"复现列表长度不一致：{path}")
            for i, (x, y) in enumerate(zip(a, b)):
                compare(x, y, f"{path}[{i}]")
        else:
            require(a == b, f"复现值不一致：{path}")

    for s, seed in itertools.product(ABLATION_SCENARIOS, SEEDS):
        ka, kb = ("RL_Decay_eta5.0", s, seed), (FOCAL, s, seed)
        if ka not in index or kb not in index:
            continue
        a, b = index[ka], index[kb]
        aligned(a, b, f"eta5 复现 {s}/{seed}")
        keys = [k for k in NUMERIC_METRICS if k not in excluded]
        keys += ["per_family_post_mean_gap", "per_event"]
        if s in DRIFT:
            keys += CF_METRICS + DRIFT_EXTRA
        for k in keys:
            x, y = a[k], b[k]
            if k == "per_event":
                x = sorted(x, key=lambda e: e["name"])
                y = sorted(y, key=lambda e: e["name"])
            compare(x, y, f"{s}/{seed}/{k}")
        pairs.append([s, seed])
    maximum = max(differences) if differences else None
    require(maximum is None or maximum < 1e-9,
            f"eta5 确定性复现失败：max_abs_diff={maximum}, "
            f"path={paths[int(np.argmax(differences))]}")
    coverage(len(pairs) == 50, f"eta5 复现覆盖率为 {len(pairs)}/50")
    return {
        "role": "deterministic_reproducibility_only",
        "n_pairs": len(pairs), "expected_pairs": 50, "pairs": pairs,
        "numeric_values_compared": len(differences), "max_abs_diff": maximum,
        "passed_observed_pairs": maximum is not None and maximum < 1e-9,
        "complete": len(pairs) == 50,
        "excluded_nondeterministic_fields": LATENCY,
        "explanation": "比较全部声明的确定性指标及逐事件/逐家族结果；运行时计时不要求确定性相等。",
    }


def validate_protocol(config: dict) -> dict:
    protocol = config["statistical_protocol"]
    expected = {
        "paired_seeds": SEEDS,
        "pairing_keys": ["scenario", "seed"],
        "counterfactual_alignment_assertions": [
            "warm_ids_sha256", "stream_ids_sha256", "query_order_identical_to_anchor",
        ],
        "primary_test": "two_sided_paired_student_t",
        "sensitivity_test": "two_sided_wilcoxon_signed_rank",
        "confidence_intervals": "pointwise_95pct_student_t_not_simultaneous",
    }
    for key, value in expected.items():
        require(protocol.get(key) == value, f"冻结统计协议不一致：{key}")
    require([r["method_id"] for r in config["core_methods"]] == CORE_METHODS,
            "冻结 core_methods 不一致")
    require(set(config["ablation_methods"]) == set(ABLATIONS),
            "冻结 ablation_methods 不一致")
    for m, base in ABLATIONS.items():
        require(config["ablation_methods"][m]["base"] == base,
                f"冻结 ablation base 不一致：{m}")
    families = protocol["confirmatory_families"]
    expected_families = {
        "H1_localized_drift_macro": {
            "endpoint": "per_seed_macro_cum_gap_over_5_localized_streams",
            "streams": LOCALIZED, "focal_method": FOCAL,
            "comparators": COMPARATORS, "holm_family_size": 8, "alpha": 0.05,
        },
        "H2_rare_clean_collateral": {
            "endpoint": "rare_clean_mean_gap_on_LT_clean",
            "streams": ["LT_clean"], "focal_method": FOCAL,
            "comparators": H2_COMPARATORS, "holm_family_size": 5, "alpha": 0.05,
        },
        "H3_regime_boundary_locality_vs_global": {
            "endpoint": "cum_gap_support_locality_contrast_localized_vs_global",
            "contrasts": [
                {"scenario": s, "method_a": FOCAL, "method_b": c}
                for s in ["S1_sev", "S3_global"] for c in [MATCHED, DEV]
            ],
            "holm_family_size": 4, "alpha": 0.05,
        },
    }
    require(families == expected_families, "冻结确认性假设族与规范不一致")
    require(isinstance(protocol.get("exploratory_per_stream_policy"), str),
            "缺少 exploratory_per_stream_policy")
    return protocol


def flatten_dict(value: Any, prefix: str = "") -> dict:
    out = {}
    if isinstance(value, dict):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            if isinstance(item, dict):
                out.update(flatten_dict(item, path))
            else:
                out[path.lower()] = item
    return out


def pick_p(raw: dict, sensitivity: bool) -> float | None:
    flat = flatten_dict(raw)
    aliases = (
        [
            "p_wilcoxon", "wilcoxon_p", "wilcoxon_pvalue",
            "wilcoxon_p_value", "p_value_wilcoxon", "p_w",
            "wilcoxon.pvalue", "wilcoxon.p_value", "wilcoxon.p",
            "signed_rank.pvalue", "p_wilcoxon_two_sided",
        ] if sensitivity else [
            "p_t", "p_ttest", "ttest_p", "ttest_pvalue", "t_pvalue",
            "t_p", "paired_t_p", "paired_t_pvalue", "p_value_t",
            "t_p_value", "p_t_two_sided", "ttest.pvalue",
            "t_test.pvalue", "paired_t.pvalue", "paired_t_test.p_value",
            "primary.pvalue", "primary.p_value",
        ]
    )
    found = []
    for path, value in flat.items():
        if any(path == alias or path.endswith("." + alias) for alias in aliases):
            if value is None or (
                isinstance(value, numbers.Real) and not math.isfinite(float(value))
            ):
                continue
            require(finite_number(value) and 0 <= float(value) <= 1,
                    f"routing_core 返回非法 p 值：{path}={value}")
            found.append(float(value))
    if not found:
        return None
    require(max(found) - min(found) < 1e-12, "routing_core 返回多个矛盾 p 值")
    return found[0]


def imported_paired_test(a: list[float], b: list[float]) -> dict:
    """兼容常见两向量或单差值向量签名；不在此处实现任何检验。"""
    signature = inspect.signature(compute_paired_stats)
    params = signature.parameters
    kwargs = {}
    for name, value in [
        ("alternative", "two-sided"), ("alpha", 0.05),
        ("confidence_level", 0.95), ("ci_level", 0.95),
    ]:
        if name in params:
            kwargs[name] = value
    positional = [
        p for p in params.values()
        if p.kind in (inspect.Parameter.POSITIONAL_ONLY,
                      inspect.Parameter.POSITIONAL_OR_KEYWORD)
        and p.name not in kwargs
    ]
    first_name = positional[0].name.lower() if positional else ""
    difference_api = (
        len(positional) == 1
        or first_name in {"d", "diff", "diffs", "delta", "deltas", "differences",
                          "paired_differences"}
    )
    args = (
        (np.asarray(a, float) - np.asarray(b, float),)
        if difference_api else (np.asarray(a, float), np.asarray(b, float))
    )
    signature.bind(*args, **kwargs)
    raw = compute_paired_stats(*args, **kwargs)
    if hasattr(raw, "_asdict"):
        raw = raw._asdict()
    require(isinstance(raw, dict),
            "compute_paired_stats 必须返回命名字典；"
            f"当前返回 {type(raw).__name__}，请为实际 API 添加显式适配。")
    pt, pw = pick_p(raw, False), pick_p(raw, True)
    if pt is None and pw is None:
        raise RuntimeError(
            "无法识别 routing_core.compute_paired_stats 的检验字段："
            f"{list(flatten_dict(raw))}；请添加显式字段别名，禁止重写检验。"
        )
    return {"p_t": pt, "p_wilcoxon": pw, "routing_core_raw": jsonable(raw)}


def imported_holm(pvalues: list[float]) -> list[float]:
    """解析 routing_core 的调整后 p 值；绝不另算 Holm。"""
    sig = inspect.signature(holm_bonferroni)
    kwargs = {"alpha": 0.05} if "alpha" in sig.parameters else {}
    first = next(iter(sig.parameters.values()))
    annotation = str(first.annotation).lower()
    mapping_api = (
        any(x in annotation for x in ("dict", "mapping"))
        or any(x in first.name.lower() for x in ("dict", "map", "by_name"))
    )
    labels = [f"h{i:03d}" for i in range(len(pvalues))]
    payload = dict(zip(labels, pvalues)) if mapping_api else list(pvalues)
    raw = holm_bonferroni(payload, **kwargs)

    def scalar(item: Any) -> float:
        if isinstance(item, dict):
            for key in (
                "p_adjusted", "p_adj", "adjusted_p", "holm_p",
                "p_holm", "holm_adjusted_p", "p_holm_adjusted",
            ):
                if key in item:
                    return scalar(item[key])
            raise RuntimeError(f"无法识别 Holm 单项返回字段：{list(item)}")
        require(finite_number(item) and 0 <= float(item) <= 1,
                f"Holm 必须提供调整后 p 值，而非仅 reject 标记：{item!r}")
        return float(item)

    def vector(obj: Any) -> list[float] | None:
        if isinstance(obj, dict):
            for key in (
                "adjusted_pvalues", "adjusted_p_values", "p_adjusted",
                "p_adj", "adjusted", "holm_adjusted", "p_holm",
            ):
                if key in obj:
                    return vector(obj[key])
            if set(labels).issubset(obj):
                return [scalar(obj[k]) for k in labels]
            if set(range(len(pvalues))).issubset(obj):
                return [scalar(obj[k]) for k in range(len(pvalues))]
            return None
        if isinstance(obj, np.ndarray):
            obj = obj.tolist()
        if isinstance(obj, (list, tuple)) and len(obj) == len(pvalues):
            if all(isinstance(v, dict) or finite_number(v) for v in obj):
                return [scalar(v) for v in obj]
        return None

    adjusted = vector(raw)
    if adjusted is None and isinstance(raw, tuple):
        candidates = []
        for part in raw:
            candidate = vector(part)
            if candidate is not None:
                candidates.append(candidate)
        require(len(candidates) == 1,
                "Holm tuple 返回结构不明确；请为实际 API 添加显式适配")
        adjusted = candidates[0]
    require(adjusted is not None,
            f"无法解析 routing_core.holm_bonferroni 返回结构：{type(raw).__name__}")
    for p, q in zip(pvalues, adjusted):
        require(q + 1e-12 >= p, "Holm 调整后 p 值小于原始 p 值")
    return adjusted


class Analysis:
    def __init__(self, records: dict):
        self.records = records
        self.test_cache = {}

    def record(self, method: str, scenario: str, seed: int) -> dict | None:
        return self.records.get((method, scenario, seed))

    def scalar(self, method: str, scenario: str, seed: int, metric: str):
        r = self.record(method, scenario, seed)
        if r is None:
            return None
        value = r.get(metric)
        if value is None:
            return None
        require(finite_number(value), f"{method}/{scenario}/{seed}: {metric} 非有限数")
        return float(value)

    def summary(self, method: str, scenario: str, metric: str) -> dict:
        values = {
            seed: self.scalar(method, scenario, seed, metric) for seed in SEEDS
        }
        observed = {s: v for s, v in values.items() if v is not None}
        return {
            **describe(observed.values()),
            "seed_values": observed,
            "missing_or_not_applicable_seeds": [s for s, v in values.items() if v is None],
        }

    def pair(self, a: str, b: str, streams: list[str], metric="cum_gap") -> dict:
        av, bv, seeds = [], [], []
        for seed in SEEDS:
            aa, bb = [], []
            for s in streams:
                ra, rb = self.record(a, s, seed), self.record(b, s, seed)
                if ra is None or rb is None:
                    break
                aligned(ra, rb, f"配对 {a}-{b}/{s}/{seed}")
                x, y = self.scalar(a, s, seed, metric), self.scalar(b, s, seed, metric)
                if x is None or y is None:
                    break
                aa.append(x)
                bb.append(y)
            if len(aa) == len(streams):
                seeds.append(seed)
                av.append(float(np.mean(aa)))
                bv.append(float(np.mean(bb)))
        coverage(seeds == SEEDS, f"配对不完整：{a}-{b}/{streams}/{metric}: {seeds}")
        return self.test_vectors(a, b, streams, metric, seeds, av, bv)

    def test_vectors(self, a, b, streams, metric, seeds, av, bv) -> dict:
        differences = [x - y for x, y in zip(av, bv)]
        row = {
            "method_a": a, "method_b": b, "streams": streams, "metric": metric,
            "difference_definition": "method_a - method_b",
            "seeds": seeds, "a_values": av, "b_values": bv,
            "paired_differences": differences, **describe(differences),
            "p_t": None, "p_wilcoxon": None, "p_holm": None,
            "reject_holm": None, "test_status": "insufficient_pairs",
            "routing_core_raw": None,
        }
        if len(seeds) >= 2:
            cache_key = (tuple(av), tuple(bv))
            if cache_key not in self.test_cache:
                self.test_cache[cache_key] = imported_paired_test(av, bv)
            row.update(self.test_cache[cache_key])
            row["test_status"] = (
                "ok" if row["p_t"] is not None else "primary_undefined_in_routing_core"
            )
        return row

    def macro(self, method: str, streams: list[str], metric="cum_gap") -> dict:
        values = {}
        for seed in SEEDS:
            v = [self.scalar(method, s, seed, metric) for s in streams]
            if all(x is not None for x in v):
                values[seed] = float(np.mean(v))
        coverage(list(values) == SEEDS, f"macro 不完整：{method}/{streams}")
        return {**describe(values.values()), "seed_values": values, "streams": streams}


def adjust_family(rows: list[dict], name: str, expected_size: int) -> list[dict]:
    require(len(rows) == expected_size, f"{name}: 假设族大小不正确")
    # 缺失/未定义的检验以 p=1 保留预注册槽位，但不伪造其实际检验 p 值。
    p_for_adjustment = [r["p_t"] if r["p_t"] is not None else 1.0 for r in rows]
    adjusted = imported_holm(p_for_adjustment)
    for row, p, q in zip(rows, p_for_adjustment, adjusted):
        row["family"] = name
        row["holm_family_size"] = expected_size
        row["holm_input_p"] = p
        row["holm_missing_test_placeholder"] = row["p_t"] is None
        row["p_holm"] = q if row["p_t"] is not None else None
        row["reject_holm"] = (
            bool(q <= 0.05) if row["p_t"] is not None else None
        )
        row["confirmatory_eligible"] = (
            not PARTIAL and len(row["seeds"]) == 10 and row["p_t"] is not None
        )
    return rows


def make_tables(a: Analysis, protocol: dict, repro: dict) -> dict:
    t1 = {
        "endpoint": "cum_gap",
        "per_stream": {
            m: {s: a.summary(m, s, "cum_gap") for s in SCENARIOS}
            for m in CORE_METHODS
        },
        "per_seed_macros": {
            m: {
                "Group_A": a.macro(m, SCENARIOS_A),
                "Group_B": a.macro(m, SCENARIOS_B),
                "localized_drift": a.macro(m, LOCALIZED),
            } for m in CORE_METHODS
        },
    }
    t2 = []
    for m, s in itertools.product(CORE_METHODS, DECOMPOSITION_SCENARIOS):
        metrics = [
            "pre_drift_cum_gap", "post_drift_cum_gap",
            "active_drift_cum_gap", "clean_post_cum_gap",
            "delta_cf_total", "delta_cf_active_drift", "delta_cf_clean_post",
            "delta_cf_never_drifted_post", "delta_cf_post_recovery",
        ]
        if s == "Recovery":
            metrics.append("post_recovery_cum_gap")
        if s in SCENARIOS_B:
            metrics.append("rare_clean_mean_gap")
        for metric in metrics:
            result = a.summary(m, s, metric)
            coverage(result["n"] == 10, f"表2有效值不足：{m}/{s}/{metric}")
            t2.append({"method": m, "scenario": s, "metric": metric, **result})

    families = {}
    for name, cfg in protocol["confirmatory_families"].items():
        rows = []
        if "contrasts" in cfg:
            for c in cfg["contrasts"]:
                rows.append(a.pair(c["method_a"], c["method_b"], [c["scenario"]]))
        else:
            metric = "rare_clean_mean_gap" if name.startswith("H2") else "cum_gap"
            rows = [
                a.pair(cfg["focal_method"], c, cfg["streams"], metric)
                for c in cfg["comparators"]
            ]
        families[name] = adjust_family(rows, name, cfg["holm_family_size"])

    exploratory = {}
    for s in SCENARIOS:
        exploratory[s] = adjust_family(
            [a.pair(FOCAL, c, [s]) for c in COMPARATORS],
            f"exploratory_within_stream_{s}", 8,
        )
        for r in exploratory[s]:
            r["confirmatory_eligible"] = False

    interaction = []
    for c in (MATCHED, DEV):
        dlocal = a.pair(FOCAL, c, ["S1_sev"])
        dglobal = a.pair(FOCAL, c, ["S3_global"])
        left = dict(zip(dlocal["seeds"], dlocal["paired_differences"]))
        right = dict(zip(dglobal["seeds"], dglobal["paired_differences"]))
        seeds = [s for s in SEEDS if s in left and s in right]
        coverage(seeds == SEEDS, f"交互检验 seed 不完整：{c}")
        row = a.test_vectors(
            f"({FOCAL}-{c})@S1_sev", f"({FOCAL}-{c})@S3_global",
            ["S1_sev", "S3_global"], "cross_scenario_cum_gap_interaction",
            seeds, [left[s] for s in seeds], [right[s] for s in seeds],
        )
        row["difference_definition"] = (
            "(RL_Decay - comparator)@S1_sev - (RL_Decay - comparator)@S3_global"
        )
        row["pairing_note"] = (
            "先在每个场景内按 (scenario, seed) 验证方法间哈希，"
            "再按 seed 配对两个场景的差值；不要求不同场景的哈希相同。"
        )
        interaction.append(row)
    adjust_family(interaction, "exploratory_two_interactions", 2)
    for r in interaction:
        r["confirmatory_eligible"] = False

    factorial = []
    for s in SCENARIOS:
        for ma, mb in [(MATCHED, MODEL), (FOCAL, LOCAL), (FOCAL, HARD),
                       (LOCAL, MODEL), (FOCAL, MATCHED)]:
            row = a.pair(ma, mb, [s])
            row["scope"] = "exploratory_factorial_raw_p"
            factorial.append(row)
        left = a.pair(FOCAL, LOCAL, [s])
        right = a.pair(MATCHED, MODEL, [s])
        l = dict(zip(left["seeds"], left["paired_differences"]))
        r = dict(zip(right["seeds"], right["paired_differences"]))
        seeds = [seed for seed in SEEDS if seed in l and seed in r]
        row = a.test_vectors(
            "RL_Decay - LocalClock_drift", "GlobalTrig_matched - ModelClock_drift",
            [s], "2x2_trigger_by_support_interaction", seeds,
            [l[seed] for seed in seeds], [r[seed] for seed in seeds],
        )
        row["scope"] = "exploratory_factorial_interaction_raw_p"
        factorial.append(row)
    t3 = {
        "confirmatory_families": families,
        "exploratory_per_stream": exploratory,
        "exploratory_cross_scenario_interactions": interaction,
        "exploratory_factorial": factorial,
        "primary_test": protocol["primary_test"],
        "sensitivity_test": protocol["sensitivity_test"],
        "multiplicity_note": (
            "H1/H2/H3 各自在其预注册族内控制 FWER=0.05；不合并三个族。"
            "逐流 Holm 仅在该流的 8 个比较内调整，不控制全部 11×8 单元。"
            "两个跨场景交互额外报告探索性二检验 Holm，不计入 H3。"
            "其余 factorial 和 ablation 检验为探索性原始 p 值。"
        ),
    }

    axis_specs = [
        ("1_Kish_vs_abs", "ModelClock_drift_abs_neff", MODEL),
        ("1_Kish_vs_abs", "RL_Decay_abs_neff", FOCAL),
        ("2_logW_vs_cutoff", "ModelClock_drift_cutoff005", MODEL),
        ("2_logW_vs_cutoff", "ModelClock_drift_abs_and_cutoff005", MODEL),
        ("2_logW_vs_cutoff", "RL_Decay_cutoff005", FOCAL),
        ("3_clock_choice", "GlobalClock_kNN", MODEL),
        ("3_clock_choice", "GlobalClock_kNN", LOCAL),
        ("3_clock_choice", MODEL, LOCAL),
        ("4_soft_strength_vs_hard", "RL_Decay_eta2.5", FOCAL),
        ("4_soft_strength_vs_hard", "RL_Decay_eta8.0", FOCAL),
        ("4_soft_strength_vs_hard", HARD, FOCAL),
        ("4_soft_strength_vs_hard", "RL_Decay_eta2.5", HARD),
        ("4_soft_strength_vs_hard", "RL_Decay_eta8.0", HARD),
        ("5_detector_calibration", "RL_Decay_naive_z", FOCAL),
        ("6_warm_centering", "RL_Decay_uncentered", FOCAL),
        ("6_warm_centering", "Stationary_kNN_uncentered", "Stationary_kNN"),
        ("6_warm_centering", "ModelClock_drift_uncentered", MODEL),
    ]
    ablation_rows = []
    for axis, ma, mb in axis_specs:
        for s in ABLATION_SCENARIOS:
            metrics = ["cum_gap"]
            if axis.startswith("5_"):
                metrics += ["n_triggers", "triggers_per_1k_checks", "clean_decayed_mass"]
            for metric in metrics:
                row = a.pair(ma, mb, [s], metric)
                row["axis"] = axis
                row["scope"] = "exploratory_raw_p"
                ablation_rows.append(row)
    t4 = {
        "factorial_2x2_cells": {
            "periodic_global": MODEL, "periodic_local": LOCAL,
            "triggered_global": MATCHED, "triggered_local": FOCAL,
        },
        "factorial_note": (
            "该 2×2 是冻结配置下的操作性比较；周期性与触发式方法的"
            "衰减强度/时序不同，不能解释成隔离全部参数的纯因果实验。"
        ),
        "factorial_rows": [
            r for r in factorial if r["streams"][0] in ABLATION_SCENARIOS
        ],
        "six_axis_paired_rows": ablation_rows,
        "eta5_reproducibility": repro,
        "absolute_endpoints": [
            {"method": m, "scenario": s, "cum_gap": a.summary(m, s, "cum_gap")}
            for m, s in itertools.product(
                CORE_METHODS + list(ABLATIONS), ABLATION_SCENARIOS
            )
        ],
    }

    false_alarms, event_rows, runtime = [], [], []
    for m in CORE_METHODS + list(ABLATIONS):
        allowed = SCENARIOS if m in CORE_METHODS else ABLATION_SCENARIOS
        for s in allowed:
            records = [
                a.record(m, s, seed) for seed in SEEDS
                if a.record(m, s, seed) is not None
            ]
            if s in ("S0", "S0_mix", "LT_S0"):
                flags = [float(r["n_triggers"] > 0) for r in records]
                false_alarms.append({
                    "method": m, "scenario": s, "n_observed": len(records),
                    "n_expected": 10,
                    "n_any_trigger": int(sum(flags)),
                    "any_trigger_rate": float(np.mean(flags)) if flags else None,
                    **{
                        k: a.summary(m, s, k)
                        for k in [
                            "n_triggers", "triggers_per_1k_checks",
                            "clean_decayed_mass",
                        ]
                    },
                })
            runtime.append({
                "method": m, "scenario": s, "n_observed": len(records),
                **{k: a.summary(m, s, k) for k in LATENCY},
                "max_slaves_observed": (
                    max(float(r["max_slaves_observed"]) for r in records)
                    if records and m == "dLinUCB_MultiSlave" else None
                ),
            })
            for event_name in EVENTS.get(s, []):
                observed = [
                    (r, next(e for e in r["per_event"] if e["name"] == event_name))
                    for r in records
                ]
                detected = [(r, e) for r, e in observed if e["detected"]]
                n, nd = len(observed), len(detected)
                event_rows.append({
                    "method": m, "scenario": s, "event": event_name,
                    "n_observed": n, "n_expected": 10, "n_detected": nd,
                    "detection_rate": nd / n if n else None,
                    "detection_rate_denominator": n,
                    "detection_rate_over_10": nd / 10 if n == 10 else None,
                    "detected_seeds": [r["seed"] for r, _ in detected],
                    **{
                        k: describe(e[k] for _, e in detected)
                        for k in DELAYS
                    },
                    "event_out_of_region_triggers": describe(
                        e["out_of_region_triggers"] for _, e in observed
                        if e["out_of_region_triggers"] is not None
                    ),
                    "event_n_attributed_triggers": describe(
                        e["n_attributed_triggers"] for _, e in observed
                        if e["n_attributed_triggers"] is not None
                    ),
                    "event_active_cum_gap": describe(
                        e["active_cum_gap"] for _, e in observed
                        if e["active_cum_gap"] is not None
                    ),
                    "clean_post_triggers": a.summary(m, s, "clean_post_triggers"),
                    "clean_decayed_mass": a.summary(m, s, "clean_decayed_mass"),
                    "scenario_out_of_region_triggers": a.summary(
                        m, s, "out_of_region_triggers"
                    ),
                    "attribution_note": (
                        "clean_post_triggers 与 clean_decayed_mass 是整流指标，"
                        "多事件流中重复展示，不可跨事件相加。延迟仅条件于 detected。"
                    ),
                })
    t5 = {
        "stationary_false_alarm_audit": false_alarms,
        "per_event_audit": event_rows,
        "runtime_latency": runtime,
        "latency_aggregation": "median across seeds, separately by method and scenario",
        "naive_detector_coverage": (
            "Naive-Z 仅在五个 ablation 流上运行；"
            "S1_mod/S1_unseen/S2_seq/LT_drift 的 Naive-Z 检测率不可估计。"
        ),
    }
    return {
        "table1_main_realized_oracle_gap": t1,
        "table2_decomposition_counterfactual": t2,
        "table3_hypothesis_tests": t3,
        "table4_factorial_ablations": t4,
        "table5_detector_latency": t5,
    }


def make_diagnostics(tables: dict) -> list[dict]:
    out = []
    t3 = tables["table3_hypothesis_tests"]
    for s, rows in t3["exploratory_per_stream"].items():
        for row in rows:
            delta, p = row["mean"], row["p_holm"]
            wins = delta is not None and delta < 0 and p is not None and p <= 0.05
            if wins:
                continue
            if delta is None or p is None:
                status = "insufficient_or_undefined"
            elif delta > 0 and p <= 0.05:
                status = "significant_loss_within_stream"
            elif delta > 0:
                status = "observed_loss_not_significant"
            else:
                status = "no_significant_advantage"
            out.append({
                "type": "performance_boundary", "scenario": s,
                "comparator": row["method_b"], "status": status,
                "paired_mean_difference": delta, "ci95_low": row["ci95_low"],
                "ci95_high": row["ci95_high"], "p_t": row["p_t"],
                "p_wilcoxon": row["p_wilcoxon"], "p_holm_within_stream": p,
                "note": (
                    "未拒绝零差异不等于统计等效；不能把不显著写成已证明相同。"
                    if row["method_b"] == HARD else
                    "方向与不确定性均报告；该逐流结论是探索性的。"
                ),
            })
    for family, rows in t3["confirmatory_families"].items():
        for r in rows:
            if not (r["mean"] is not None and r["mean"] < 0 and r["reject_holm"]):
                out.append({
                    "type": "confirmatory_hypothesis_not_supported",
                    "family": family, "streams": r["streams"],
                    "comparator": r["method_b"], "paired_mean_difference": r["mean"],
                    "p_t": r["p_t"], "p_holm": r["p_holm"],
                })
    for e in tables["table5_detector_latency"]["per_event_audit"]:
        if e["method"] == FOCAL and e["n_detected"] < e["n_expected"]:
            out.append({
                "type": "detector_under_detection", "scenario": e["scenario"],
                "event": e["event"], "n_detected": e["n_detected"],
                "n_observed": e["n_observed"], "n_expected": 10,
                "detection_rate": e["detection_rate"],
                "delay_global_conditional": e["delay_global"],
                "note": (
                    "未检测 seed 不进入条件延迟均值；不能用较短条件延迟掩盖漏检。"
                    "稀有域样本不足是待机制证据支持的解释，检测率本身不证明原因。"
                ),
            })
    out.append({
        "type": "mandatory_boundary_audit",
        "global_vs_local": [
            r for r in t3["exploratory_per_stream"]["S3_global"]
            if r["method_b"] in (MATCHED, DEV)
        ],
        "soft_vs_hard": [
            r for rows in t3["exploratory_per_stream"].values()
            for r in rows if r["method_b"] == HARD
        ],
        "LT_drift_and_Recovery_detection": [
            e for e in tables["table5_detector_latency"]["per_event_audit"]
            if e["method"] == FOCAL and e["scenario"] in ("LT_drift", "Recovery")
        ],
        "note": "无论结果正负，固定展示全局漂移、软/硬遗忘、LT_drift 与 Recovery。",
    })
    return out


def validate_proof(proof: dict) -> None:
    require(proof["params"] == {
        "gamma": 0.995, "beta": 0.25, "n0_rare": 20,
        "true_rare_mean": 0.8, "cutoff": 0.05,
    }, "机制证明 params 与冻结规范不一致")
    require(proof["verified_cutoff_jump_step"] == 598, "cutoff jump 必须为 598")
    steps = {"0", "100", "300", "597", "598", "600", "700"}
    require(steps.issubset(proof["knn_mechanism_traces"]), "缺少 kNN 验证点")
    require(steps.issubset(proof["discounted_linucb_with_intercept_traces"]),
            "缺少 LinUCB 验证点")
    knn_keys = [
        "weight_factor_gamma_q", "A_abs_cutoff_mean", "A_abs_cutoff_bonus",
        "B_abs_nocutoff_mean", "B_abs_nocutoff_bonus",
        "C_kish_nocutoff_mean", "C_kish_nocutoff_neff",
        "C_kish_nocutoff_bonus", "D_global_reapp_mean_after_1_zero",
        "D_global_reapp_kish_neff", "D_global_reapp_1obs_weight_share",
        "F_local_reapp_mean_after_1_zero", "F_local_reapp_kish_neff",
        "F_local_reapp_1obs_weight_share",
    ]
    for group, keys in [
        ("knn_mechanism_traces", knn_keys),
        ("discounted_linucb_with_intercept_traces", ["pred_mean_rare", "ucb_radius_rare"]),
    ]:
        for step, values in proof[group].items():
            require(str(int(step)) == step, f"无效机制 step：{step}")
            for key in keys:
                require(key in values and finite_number(values[key]),
                        f"机制验证点缺失：{group}/{step}/{key}")


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 7,
        "axes.titlesize": 8,
        "axes.labelsize": 7,
        "xtick.labelsize": 6.2,
        "ytick.labelsize": 6.2,
        "legend.fontsize": 6,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.65,
        "grid.color": "#D9D9D9",
        "grid.linewidth": 0.4,
        "grid.alpha": 0.65,
        "savefig.dpi": 200,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "lines.linewidth": 1.1,
    })


def no_data(ax, message="No valid paired data") -> None:
    ax.text(0.5, 0.5, message, transform=ax.transAxes,
            ha="center", va="center", color="#777777")


def err_half(summary: dict) -> float | None:
    return summary.get("ci95_half")


def save_figure(fig, name: str, figdir: Path, previewdir: Path) -> list[str]:
    if PARTIAL:
        fig.text(0.995, 0.995, "PARTIAL — SMOKE ONLY", color="#B22222",
                 fontsize=7, ha="right", va="top", weight="bold")
    fig.canvas.draw()
    # 不使用 bbox_inches="tight"，保留规范规定的精确物理尺寸。
    pdf, png = figdir / f"{name}.pdf", previewdir / f"{name}.png"
    fig.savefig(pdf, format="pdf", metadata={"Creator": "Phase 2 analysis"})
    fig.savefig(png, format="png", dpi=200)
    plt.close(fig)
    return [str(pdf), str(png)]


def figure1(proof: dict):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.05))
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.34, top=0.84, wspace=0.30)
    k = proof["knn_mechanism_traces"]
    q = sorted(int(x) for x in k)
    ax = axes[0]
    specs = [
        ("A_abs_cutoff_mean", "Cutoff mean", PALETTE[3], "-", "s"),
        ("A_abs_cutoff_bonus", "Cutoff bonus", PALETTE[3], "--", "s"),
        ("B_abs_nocutoff_mean", "Abs/no-cutoff mean", PALETTE[1], "-", "o"),
        ("B_abs_nocutoff_bonus", "Abs/no-cutoff bonus", PALETTE[1], "--", "o"),
        ("C_kish_nocutoff_mean", "Kish/logW mean", PALETTE[0], ":", "x"),
        ("C_kish_nocutoff_bonus", "Kish/logW bonus", PALETTE[0], "-.", "x"),
    ]
    for key, label, color, linestyle, marker in specs:
        ax.plot(q, [k[str(x)][key] for x in q],
                color=color, linestyle=linestyle, marker=marker,
                markersize=3, label=label)
    ax.axvline(proof["verified_cutoff_jump_step"], color="#777777",
               linestyle="--", linewidth=0.7)
    ax.text(598, 0.94, "598", transform=ax.get_xaxis_transform(),
            ha="right", va="top", fontsize=6)
    ax.set(xlabel="Unrelated updates q", ylabel="Mean / UCB bonus",
           title="(a) Cutoff collapse and invariant Kish support", ylim=(0, 0.9))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=2,
              frameon=False, columnspacing=0.8, handlelength=1.8, fontsize=6)
    ax.grid(axis="y")

    ax = axes[1]
    lin = proof["discounted_linucb_with_intercept_traces"]
    lq = sorted(int(x) for x in lin)
    for key, label, color, style in [
        ("pred_mean_rare", "LinUCB mean", PALETTE[4], "-"),
        ("ucb_radius_rare", "LinUCB radius", PALETTE[4], "--"),
    ]:
        ax.plot(lq, [lin[str(x)][key] for x in lq], color=color,
                linestyle=style, marker="s", markersize=2.5, label=label)
    for key, label, color, style in [
        ("D_global_reapp_mean_after_1_zero", "Global: new mean", PALETTE[3], "-"),
        ("D_global_reapp_1obs_weight_share", "Global: new share", PALETTE[3], "--"),
        ("F_local_reapp_mean_after_1_zero", "Local: new mean", PALETTE[2], "-"),
        ("F_local_reapp_1obs_weight_share", "Local: new share", PALETTE[2], "--"),
    ]:
        ax.scatter(q, [k[str(x)][key] for x in q], color=color, s=10, zorder=4)
        # 精确解析式只用于已知的等权旧记录 + 一个零值新观测。
        dense = np.linspace(min(q), max(q), 401)
        p = proof["params"]
        old_weight = (
            p["n0_rare"] * p["gamma"] ** dense
            if key.startswith("D_") else
            np.full_like(dense, float(p["n0_rare"]))
        )
        share = 1.0 / (1.0 + old_weight)
        values = share if "weight_share" in key else p["true_rare_mean"] * (1 - share)
        ax.plot(dense, values, color=color, linestyle=style, label=label)
    ax.axvline(600, color="#888888", linestyle=":", linewidth=0.7)
    ax.set(xlabel="Unrelated updates q", ylabel="Mean / radius / new weight share",
           title="(b) Reappearance shock and parametric drift", ylim=(0, 1.0))
    ax.grid(axis="y")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=2,
              frameon=False, columnspacing=0.7, handlelength=1.8, fontsize=6)
    r = k["600"]
    fig.text(
        0.5, 0.975,
        "At q=600: global vs. local new-sample share "
        f"{r['D_global_reapp_1obs_weight_share']:.4f} vs. "
        f"{r['F_local_reapp_1obs_weight_share']:.4f}; mean "
        f"{r['D_global_reapp_mean_after_1_zero']:.4f} vs. "
        f"{r['F_local_reapp_mean_after_1_zero']:.4f}",
        ha="center", va="top", fontsize=6.4,
    )
    return fig


def figure2(a: Analysis):
    methods = [
        "Stationary_kNN", "ModelClock_kNN_dev", MODEL, LOCAL, MATCHED,
        HARD, FOCAL, "DiscountedLinUCB_Fixed", "ParetoBanditStyle",
        "dLinUCB_MultiSlave",
    ]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.1))
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.37, top=0.90, wspace=0.33)
    markers = ["o", "s", "^", "v", "D", "P", "*", "X", "<", ">"]
    handles = []
    for i, m in enumerate(methods):
        handles.append(Line2D(
            [], [], marker=markers[i], color=PALETTE[i % len(PALETTE)],
            linestyle="none", markersize=5,
            label=f"{i + 1} {SHORT[m]}",
        ))
    for ax, s, ymetric in zip(
        axes, ["S1_sev", "LT_clean"], ["clean_post_cum_gap", "rare_clean_mean_gap"]
    ):
        valid = []
        for i, m in enumerate(methods):
            x, y = a.summary(m, s, "active_drift_cum_gap"), a.summary(m, s, ymetric)
            if x["mean"] is None or y["mean"] is None:
                continue
            valid.append((i, m, x, y))
            ax.errorbar(
                x["mean"], y["mean"], xerr=err_half(x), yerr=err_half(y),
                fmt=markers[i], color=PALETTE[i % len(PALETTE)],
                markersize=7 if m == FOCAL else 4.5,
                capsize=2, elinewidth=0.75, alpha=0.95,
                markeredgecolor="white", markeredgewidth=0.35,
            )
        ax.set_title(f"{s}  (lower-left preferred)")
        ax.set_xlabel("Active-drift cumulative gap")
        ax.set_ylabel("Clean-post cumulative gap" if s == "S1_sev" else "Rare-clean mean gap")
        ax.grid()
        ax.margins(x=0.22, y=0.22)
        if not valid:
            no_data(ax)
            continue
        # 用短数字标签、确定性候选偏移及实际 renderer 包围盒避免文字相交。
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        occupied = []
        for i, m, x, y in valid:
            placed = False
            for radius in (7, 13, 20, 28, 38, 50):
                for angle in (45, 135, 315, 225, 0, 90, 180, 270):
                    theta = math.radians(angle)
                    dx, dy = radius * math.cos(theta), radius * math.sin(theta)
                    annotation = ax.annotate(
                        str(i + 1), (x["mean"], y["mean"]),
                        xytext=(dx, dy), textcoords="offset points",
                        fontsize=6, ha="center", va="center",
                        bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.9),
                        arrowprops=dict(arrowstyle="-", color="#888888", lw=0.35),
                    )
                    fig.canvas.draw()
                    # 文字框，而非含引线的整个 annotation 框。
                    box = annotation.get_bbox_patch().get_window_extent(renderer).expanded(1.08, 1.08)
                    area = ax.get_window_extent(renderer)
                    inside = (
                        box.x0 >= area.x0 and box.x1 <= area.x1
                        and box.y0 >= area.y0 and box.y1 <= area.y1
                    )
                    if inside and not any(box.overlaps(old) for old in occupied):
                        occupied.append(box)
                        placed = True
                        break
                    annotation.remove()
                if placed:
                    break
            if not placed:
                # 所有点仍由独特 marker + 完整图例识别，不生成重叠标签。
                WARNINGS.append(f"fig2 {s}/{m}: 省略拥挤数字标签，保留独特 marker 图例")
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.52, 0.025), columnspacing=1.3, handletextpad=0.4)
    fig.text(0.5, 0.005, "Error bars: pointwise 95% Student-t CIs",
             ha="center", fontsize=6)
    return fig


def figure3(a: Analysis):
    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    fig.subplots_adjust(left=0.215, right=0.985, bottom=0.20, top=0.90)
    groups = [
        ("Stat./Mix", ["S0", "S0_mix"]),
        ("Localized", ["S1_sev", "S1_mod", "S1_unseen", "S2_seq"]),
        ("Global/Rec.", ["S3_global", "Recovery"]),
        ("Long-Tail", ["LT_S0", "LT_clean", "LT_drift"]),
    ]
    order, positions, y = [], [], 0.0
    for _, streams in groups:
        for s in streams:
            order.append(s)
            positions.append(y)
            y += 1
        y += 0.45
    contrasts = [
        (MODEL, PALETTE[0], -0.22, "RL-Decay − Model clock (drift)"),
        (MATCHED, PALETTE[3], 0.0, "RL-Decay − Global trigger (matched)"),
        (HARD, PALETTE[2], 0.22, "RL-Decay − Local hard reset"),
    ]
    for comparator, color, offset, label in contrasts:
        labelled = False
        for s, pos in zip(order, positions):
            row = a.pair(FOCAL, comparator, [s])
            if row["mean"] is None:
                continue
            ax.errorbar(
                row["mean"], pos + offset, xerr=err_half(row),
                fmt="o", markersize=3.3, color=color, capsize=1.5,
                label=label if not labelled else None,
            )
            labelled = True
    ax.set_yticks(positions, order)
    ax.invert_yaxis()
    lo, hi = ax.get_xlim()
    extent = max(abs(lo), abs(hi), 1.0)
    lo, hi = min(lo, -0.08 * extent), max(hi, 0.08 * extent)
    ax.set_xlim(lo, hi)
    ax.axvspan(lo, 0, color=PALETTE[0], alpha=0.045, zorder=0)
    ax.axvspan(0, hi, color=PALETTE[3], alpha=0.045, zorder=0)
    ax.axvline(0, color="#333333", lw=0.8)
    ax.grid(axis="x")
    ax.set_xlabel("Paired cumulative-gap difference (pointwise 95% Student-t CI)")
    ax.set_title("Applicability boundaries: negative favors RL-Decay; positive favors comparator")
    start = 0
    for title, streams in groups:
        center = np.mean(positions[start:start + len(streams)])
        ax.text(-0.23, center, title, transform=ax.get_yaxis_transform(),
                ha="center", va="center", fontsize=5.6, color="#555555", rotation=90)
        start += len(streams)
        if start < len(positions):
            ax.axhline((positions[start - 1] + positions[start]) / 2,
                       color="#DDDDDD", lw=0.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17),
              ncol=3, frameon=False, fontsize=5.9, columnspacing=0.9)
    return fig


def figure4(a: Analysis, tables: dict, repro: dict):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.15), gridspec_kw={"width_ratios": [1.1, 1]})
    fig.subplots_adjust(left=0.105, right=0.985, bottom=0.26, top=0.84, wspace=0.45)
    ax = axes[0]
    rows = [
        ("Abs neff", "RL_Decay_abs_neff"),
        ("Cutoff .05", "RL_Decay_cutoff005"),
        ("Naive-Z", "RL_Decay_naive_z"),
        ("Uncentered", "RL_Decay_uncentered"),
        ("Eta 2.5", "RL_Decay_eta2.5"),
        ("Eta 5 [repro]", "RL_Decay_eta5.0"),
        ("Eta 8", "RL_Decay_eta8.0"),
    ]
    streams = ["S0", "S1_sev", "LT_clean", "S3_global"]
    for j, s in enumerate(streams):
        for i, (_, method) in enumerate(rows):
            ypos = i + (j - 1.5) * 0.15
            if method == "RL_Decay_eta5.0":
                # 复现点无独立检验或伪造的置信区间。
                ds = []
                for seed in SEEDS:
                    x = a.scalar(method, s, seed, "cum_gap")
                    y = a.scalar(FOCAL, s, seed, "cum_gap")
                    if x is not None and y is not None:
                        ds.append(x - y)
                if ds:
                    ax.plot(float(np.mean(ds)), ypos, marker="x",
                            color=PALETTE[j], markersize=3)
                continue
            result = a.pair(method, FOCAL, [s])
            if result["mean"] is not None:
                ax.errorbar(result["mean"], ypos, xerr=err_half(result),
                            fmt="o", color=PALETTE[j], markersize=2.7,
                            capsize=1.2, elinewidth=0.65)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.axvline(0, color="#444444", lw=0.7)
    ax.grid(axis="x")
    ax.set_title("(a) Ablation − RL-Decay")
    ax.set_xlabel("Paired cumulative-gap difference")
    ax.legend(
        handles=[Line2D([], [], color=PALETTE[j], marker="o", linestyle="",
                        markersize=3, label=s) for j, s in enumerate(streams)],
        loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False,
    )

    # 同一 panel 内两块独立坐标轴，避免将触发次数与百分比混用一个尺度。
    host = axes[1]
    host.set_axis_off()
    host.set_title("(b) Detector alarms and rare-event boundary", pad=16)
    upper = host.inset_axes([0.0, 0.57, 1.0, 0.34])
    lower = host.inset_axes([0.0, 0.00, 1.0, 0.42])
    x = np.arange(2)
    for offset, method, color, label in [
        (-0.16, FOCAL, PALETTE[0], "Calibrated"),
        (0.16, "RL_Decay_naive_z", PALETTE[3], "Naive-Z"),
    ]:
        for j, s in enumerate(["S0", "LT_S0"]):
            st = a.summary(method, s, "n_triggers")
            if st["mean"] is not None:
                upper.bar(j + offset, st["mean"], width=0.28, color=color,
                          label=label if j == 0 else None)
                if st["ci95_half"] is not None:
                    upper.errorbar(j + offset, st["mean"], yerr=st["ci95_half"],
                                   fmt="none", ecolor="#333333", capsize=1.5, lw=0.6)
    upper.set_xticks(x, ["S0", "LT_S0"])
    upper.set_ylabel("Triggers", fontsize=6)
    upper.tick_params(labelsize=5.7)
    upper.yaxis.set_major_locator(MaxNLocator(3))
    upper.grid(axis="y")
    upper.legend(loc="upper center", bbox_to_anchor=(0.5, 1.28),
                 frameon=False, ncol=2, fontsize=5.8)
    selected = [
        ("S1_sev", "yi_hella_sev", "Sev"),
        ("S1_mod", "yi_hella_mod", "Mod"),
        ("S1_unseen", "gpt4_wino_sev", "Unseen"),
        ("S2_seq", "gpt35_gsm_seq", "Seq-E2"),
        ("LT_drift", "lt_gpt35_mbpp", "MBPP"),
        ("LT_drift", "lt_mixtral_cons", "Cons."),
    ]
    events = {
        (r["method"], r["scenario"], r["event"]): r
        for r in tables["table5_detector_latency"]["per_event_audit"]
    }
    for i, (s, e, _) in enumerate(selected):
        for offset, method, color in [
            (-0.16, FOCAL, PALETTE[0]), (0.16, "RL_Decay_naive_z", PALETTE[3]),
        ]:
            row = events.get((method, s, e))
            if row and row["detection_rate"] is not None:
                lower.bar(i + offset, 100 * row["detection_rate"],
                          width=0.28, color=color)
            else:
                lower.text(i + offset, 5, "NA", rotation=90, ha="center",
                           va="bottom", fontsize=4.5, color=color)
    lower.set_xticks(range(len(selected)), [x[2] for x in selected], rotation=25)
    lower.set_ylim(0, 105)
    lower.set_yticks([0, 50, 100])
    lower.set_ylabel("Detected (%)", fontsize=6)
    lower.tick_params(labelsize=5.5)
    lower.axvline(3.5, color="#AAAAAA", lw=0.6, linestyle=":")
    lower.grid(axis="y")
    fig.text(
        0.71, 0.04,
        "NA: Naive-Z not run on that stream.\n"
        "Eta 5: reproducibility only; error bars: pointwise 95% t CIs.",
        ha="center", fontsize=5.7,
    )
    return fig


def fmt(value: Any, digits=4) -> str:
    if value is None:
        return "NA"
    if isinstance(value, bool):
        return "是" if value else "否"
    if isinstance(value, numbers.Real):
        value = float(value)
        if not math.isfinite(value):
            return "NA"
        if value != 0 and (abs(value) < 1e-3 or abs(value) >= 1e6):
            return f"{value:.4g}"
        return f"{value:.{digits}f}"
    return str(value).replace("|", r"\|").replace("\n", " ")


def mean_ci(row: dict) -> str:
    if row["mean"] is None:
        return "NA"
    return f"{fmt(row['mean'])} ± {fmt(row['ci95_half'])} (n={row['n']})"


def md_table(headers: list[str], rows: Iterable[Iterable[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(fmt(v) for v in row) + " |")
    return "\n".join(lines)


def test_table(rows: list[dict]) -> str:
    return md_table(
        ["场景/宏", "M1", "M2", "指标", "配对均差 ± CI95", "n",
         "paired-t p", "Wilcoxon p（敏感性）", "Holm p", "Holm拒绝"],
        [
            [
                ",".join(r["streams"]), r["method_a"], r["method_b"], r["metric"],
                f"{fmt(r['mean'])} ± {fmt(r['ci95_half'])}", r["n"],
                r["p_t"], r["p_wilcoxon"], r["p_holm"], r["reject_holm"],
            ] for r in rows
        ],
    )


def make_report(output: dict) -> str:
    t = output["tables"]
    t1, t2, t3, t4, t5 = [
        t[k] for k in [
            "table1_main_realized_oracle_gap", "table2_decomposition_counterfactual",
            "table3_hypothesis_tests", "table4_factorial_ablations",
            "table5_detector_latency",
        ]
    ]
    lines = [
        "# Phase 2 统计分析报告",
        "",
        "**状态：仅供 smoke inspection，不得用于论文确认性结论。**"
        if PARTIAL else "**状态：严格完整性检查通过。**",
        "",
        "所有均值置信区间均为 pointwise 95% Student-t CI，不是同时置信区间。"
        "主检验为双侧配对 Student-t；双侧 Wilcoxon 仅为敏感性分析，不选择较小 p 值。"
        "配对差定义为 M1−M2；gap 越低越好。",
        "",
        t3["multiplicity_note"],
        "",
        "完整配对向量、每 seed 数值、原始 routing_core 返回、冻结协议、输入哈希、"
        "缺失记录及所有精确统计量见 phase2_summary_tables.json。"
        "Markdown 为显示精度舍入；JSON 不做显示舍入。",
        "",
        "缺失/未定义检验保持 NA；Holm 计算以 p=1 保留其预注册槽位，"
        "不把占位值当作实际检验结果。部分模式中的可用结果按真实 n 展示。",
        "",
        "## 完整性与复现",
        "",
        md_table(
            ["项目", "结果"],
            [
                ["Core 记录数", output["integrity"]["core_count"]],
                ["Ablation 记录数", output["integrity"]["ablation_count"]],
                ["跨方法哈希检查数",
                 output["integrity"]["alignment"]["cross_method_alignment_checks"]],
                ["漂移/anchor 哈希检查数",
                 output["integrity"]["alignment"]["drift_anchor_alignment_checks"]],
                ["反事实恒等式最大残差",
                 output["integrity"]["alignment"]["max_counterfactual_identity_residual"]],
                ["eta5 配对数", t4["eta5_reproducibility"]["n_pairs"]],
                ["eta5 max_abs_diff", t4["eta5_reproducibility"]["max_abs_diff"]],
            ],
        ),
        "",
        "eta=5.0 仅作确定性复现，不计为独立机制比较；"
        "计时指标具有运行波动，不纳入确定性相等断言。",
        "",
        "## 表 1 — 全部 11 流 realized oracle gap",
        "",
        md_table(
            ["方法", "场景", "mean", "std", "CI95 half", "median", "n"],
            [
                [m, s, r["mean"], r["std"], r["ci95_half"], r["median"], r["n"]]
                for m, streams in t1["per_stream"].items() for s, r in streams.items()
            ],
        ),
        "",
        "### 每 seed 等权宏平均",
        "",
        "先在同一 seed 内对规定流等权平均，再在 seed 间计算统计量；"
        "不把各流标准误当作独立样本合并。",
        "",
        md_table(
            ["方法", "宏集合", "mean", "std", "CI95 half", "median", "n"],
            [
                [m, name, r["mean"], r["std"], r["ci95_half"], r["median"], r["n"]]
                for m, macros in t1["per_seed_macros"].items()
                for name, r in macros.items()
            ],
        ),
        "",
        "## 表 2 — Gap 分解与 anchor 配对反事实",
        "",
        md_table(
            ["方法", "场景", "指标", "mean ± CI95"],
            [[r["method"], r["scenario"], r["metric"], mean_ci(r)] for r in t2],
        ),
        "",
        "## 表 3 — 预注册及探索性配对检验",
    ]
    for family, rows in t3["confirmatory_families"].items():
        lines += ["", f"### {family}", "", test_table(rows)]
    lines += [
        "", "### 探索性逐流比较",
        "", "每个流独立进行 8 比较 Holm 调整；没有全部 88 比较的确认性 FWER 声明。",
    ]
    for scenario, rows in t3["exploratory_per_stream"].items():
        lines += ["", f"#### {scenario}", "", test_table(rows)]
    lines += [
        "", "### 探索性跨场景交互",
        "", test_table(t3["exploratory_cross_scenario_interactions"]),
        "", "### 探索性 factorial 比较（原始 p）",
        "", test_table(t3["exploratory_factorial"]),
        "", "## 表 4 — 2×2 因子与六轴机制消融",
        "", t4["factorial_note"],
        "", "### 2×2 比较",
        "", test_table(t4["factorial_rows"]),
    ]
    axes = sorted(set(r["axis"] for r in t4["six_axis_paired_rows"]))
    for axis in axes:
        lines += [
            "", f"### {axis}", "",
            test_table([r for r in t4["six_axis_paired_rows"] if r["axis"] == axis]),
        ]
    lines += [
        "", "### 绝对 cum_gap 端点（eta5 仅为复现）", "",
        md_table(
            ["方法", "场景", "mean ± CI95"],
            [[r["method"], r["scenario"], mean_ci(r["cum_gap"])]
             for r in t4["absolute_endpoints"]],
        ),
        "", "## 表 5 — 检测器、逐事件归因与延迟",
        "", "### 平稳流误报", "",
        md_table(
            ["方法", "场景", "n", "mean triggers", "mean triggers/1k checks",
             "any-trigger count/n", "any-trigger rate", "mean clean decayed mass"],
            [
                [r["method"], r["scenario"], r["n_observed"],
                 r["n_triggers"]["mean"], r["triggers_per_1k_checks"]["mean"],
                 f"{r['n_any_trigger']}/{r['n_observed']}", r["any_trigger_rate"],
                 r["clean_decayed_mass"]["mean"]]
                for r in t5["stationary_false_alarm_audit"]
            ],
        ),
        "", "### 逐事件检测与条件延迟",
        "", "检测率以实际观察 seed 为分母；完整运行均为 /10。"
        "所有延迟仅条件于 detected，完整报告 n_detected。", "",
        md_table(
            ["方法", "场景", "事件", "detected/n", "检测率",
             "global mean/median", "region mean/median", "target mean/median",
             "event out-of-region mean", "整流 clean triggers mean", "整流 clean mass mean"],
            [
                [
                    r["method"], r["scenario"], r["event"],
                    f"{r['n_detected']}/{r['n_observed']}", r["detection_rate"],
                    *[
                        f"{fmt(r[k]['mean'])}/{fmt(r[k]['median'])}" for k in DELAYS
                    ],
                    r["event_out_of_region_triggers"]["mean"],
                    r["clean_post_triggers"]["mean"], r["clean_decayed_mass"]["mean"],
                ] for r in t5["per_event_audit"]
            ],
        ),
        "",
        "clean_post_triggers / clean_decayed_mass 是整流值，"
        "在多事件流中重复展示，不可跨事件相加。",
        "", t5["naive_detector_coverage"],
        "", "### 运行时（跨 seed 中位数，毫秒）", "",
        md_table(
            ["方法", "场景", "n", "decision p50", "decision p95", "update p50",
             "max slaves"],
            [
                [r["method"], r["scenario"], r["n_observed"],
                 *[r[k]["median"] for k in LATENCY], r["max_slaves_observed"]]
                for r in t5["runtime_latency"]
            ],
        ),
        "", "## failure_and_boundary_diagnostics", "",
        "以下保留全部未显著优于关键基线的流、观察到的劣势与漏检。"
        "“未显著优于”不等于已证明统计等效。"
        "性能失败标记使用探索性逐流 Holm；确认性失败另外按其预注册族标记。",
        "",
        md_table(
            ["场景", "比较器", "状态", "配对均差", "CI95 low", "CI95 high", "逐流 Holm p"],
            [
                [r["scenario"], r["comparator"], r["status"],
                 r["paired_mean_difference"], r["ci95_low"],
                 r["ci95_high"], r["p_holm_within_stream"]]
                for r in output["failure_and_boundary_diagnostics"]
                if r["type"] == "performance_boundary"
            ],
        ),
        "", "### 未支持的确认性比较", "",
        md_table(
            ["族", "场景/宏", "比较器", "配对均差", "paired-t p", "Holm p"],
            [
                [r["family"], ",".join(r["streams"]), r["comparator"],
                 r["paired_mean_difference"], r["p_t"], r["p_holm"]]
                for r in output["failure_and_boundary_diagnostics"]
                if r["type"] == "confirmatory_hypothesis_not_supported"
            ],
        ),
        "", "### 漏检边界", "",
        md_table(
            ["场景", "事件", "n_detected", "n_observed", "预期 n", "检测率"],
            [
                [r["scenario"], r["event"], r["n_detected"], r["n_observed"],
                 r["n_expected"], r["detection_rate"]]
                for r in output["failure_and_boundary_diagnostics"]
                if r["type"] == "detector_under_detection"
            ],
        ),
        "",
        "固定边界审计：S3_global 对两个 global-trigger 控制的比较、"
        "所有流的 soft-vs-hard 比较，以及 LT_drift/Recovery 的逐事件检测，"
        "均已无条件纳入表 3、表 5 与 JSON mandatory_boundary_audit。"
        "稀有域数据不足是机制解释，不从检测率单独推断因果。",
        "",
        "## 图件说明与范围",
        "",
        "图 1 的符号为机制 JSON 的验证点。重现新样本份额/均值的连续曲线使用"
        "等权旧记录的解析公式；其他连线仅连接验证点，不是新实验或平滑结果。"
        "JSON 验证点可能已舍入；解析曲线不覆盖这些原始点。"
        "以数值 traces 为权威，不使用可能与 traces 不一致的 key_takeaways 文本数字。",
        "",
        "图 2 为边际均值及 pointwise t CI，不能据误差棒重叠代替配对检验；"
        "不同 marker/数字对应完整图例。图 3 的 global-trigger 控制为 matched，"
        "dev 控制完整保留在统计表中。图 4 的 Naive-Z 缺测显示 NA，"
        "不补造未运行流的事件检测率；eta5 只显示复现点。",
        "",
        "预算配速、第二 encoder 与 five-shot 属于冻结配置中的另行检查，"
        "本脚本没有对应日志，不执行、也不宣称完成。",
        "",
        "## 输出",
        "",
        *[f"- `{p}`" for p in output["outputs"]],
        "",
        "## 警告与覆盖限制",
        "",
        *([f"- {w}" for w in output["warnings"]] or ["- 无。"]),
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    global PARTIAL
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-partial", action="store_true",
                        help="仅供 smoke inspection；放宽记录覆盖率，保留全部数值与配对完整性检查")
    args = parser.parse_args()
    PARTIAL = args.allow_partial

    core_path = ROOT / "results/phase2_core_per_seed.jsonl"
    ablation_path = ROOT / "results/phase2_ablations_per_seed.jsonl"
    config_path = ROOT / "docs/frozen_phase2_config.json"
    proof_path = ROOT / "docs/forgetting_mechanism_unit_proof.json"
    config, proof = load_json(config_path), load_json(proof_path)
    protocol = validate_protocol(config)
    validate_proof(proof)

    core = load_records(core_path, CORE_METHODS, SCENARIOS)
    ablations = load_records(ablation_path, list(ABLATIONS), ABLATION_SCENARIOS)
    if not PARTIAL:
        require(len(core) == 1760, "Core 总数必须恰为 1,760")
        require(len(ablations) == 600, "Ablation 总数必须恰为 600")
    require(not (set(core) & set(ablations)), "Core / ablation 键重叠")
    records = {**core, **ablations}
    require(bool(records), "没有可分析记录")

    alignment = validate_alignment(records)
    repro = reproducibility(records)
    analysis = Analysis(records)
    tables = make_tables(analysis, protocol, repro)
    diagnostics = make_diagnostics(tables)

    result_dir = ROOT / "results"
    figdir = ROOT / "paper/figs"
    previewdir = result_dir / "fig_previews"
    result_dir.mkdir(parents=True, exist_ok=True)
    figdir.mkdir(parents=True, exist_ok=True)
    previewdir.mkdir(parents=True, exist_ok=True)

    setup_style()
    files = []
    factories = [
        ("fig1_mechanism_proof", lambda: figure1(proof)),
        ("fig2_tradeoff_active_vs_collateral", lambda: figure2(analysis)),
        ("fig3_boundary_map", lambda: figure3(analysis)),
        ("fig4_ablations_and_detector", lambda: figure4(analysis, tables, repro)),
    ]
    for name, factory in factories:
        files.extend(save_figure(factory(), name, figdir, previewdir))

    summary_path = result_dir / "phase2_summary_tables.json"
    report_path = result_dir / "phase2_analysis_report.md"
    files = [str(summary_path), str(report_path)] + files
    all_paths = [core_path, ablation_path, config_path, proof_path]
    expected_core = set(itertools.product(CORE_METHODS, SCENARIOS, SEEDS))
    expected_ablation = set(itertools.product(list(ABLATIONS), ABLATION_SCENARIOS, SEEDS))
    output = {
        "schema_version": "phase2-analysis-v1",
        "mode": "partial_smoke_only" if PARTIAL else "strict",
        "paper_claims_eligible": not PARTIAL,
        "confidence_intervals": CI_LABEL,
        "statistical_protocol_verbatim": protocol,
        "routing_core_functions": {
            "compute_paired_stats_signature": str(inspect.signature(compute_paired_stats)),
            "holm_bonferroni_signature": str(inspect.signature(holm_bonferroni)),
        },
        "input_sha256": {
            str(p.relative_to(ROOT)): sha256_file(p) if p.exists() else None
            for p in all_paths
        },
        "integrity": {
            "core_count": len(core), "expected_core_count": 1760,
            "ablation_count": len(ablations), "expected_ablation_count": 600,
            "paired_seeds": SEEDS,
            "missing_core_keys": sorted(expected_core - set(core)),
            "missing_ablation_keys": sorted(expected_ablation - set(ablations)),
            "alignment": alignment,
            "eta5_reproducibility": repro,
        },
        "tables": tables,
        "failure_and_boundary_diagnostics": diagnostics,
        "mechanism_proof_source": proof,
        "scope_exclusions": [
            "budget_paced_subexperiment", "second_encoder_check", "five_shot_check",
        ],
        "outputs": [str(Path(p).relative_to(ROOT)) for p in files],
        "warnings": list(dict.fromkeys(WARNINGS)),
    }
    clean_output = jsonable(output)
    with summary_path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(clean_output, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
    report_path.write_text(make_report(output), encoding="utf-8")

    print("Phase 2 分析完成" + ("（PARTIAL：仅供 smoke inspection）" if PARTIAL else "（严格模式）"))
    print(f"记录数：core={len(core)}/1760，ablation={len(ablations)}/600")
    print(f"eta5 复现：{repro['n_pairs']}/50 对，max_abs_diff={repro['max_abs_diff']}")
    macros = tables["table1_main_realized_oracle_gap"]["per_seed_macros"][FOCAL]
    for name, row in macros.items():
        print(f"RL-Decay {name} cum_gap：{mean_ci(row)}")
    for name, rows in tables["table3_hypothesis_tests"]["confirmatory_families"].items():
        favorable = sum(
            r["mean"] is not None and r["mean"] < 0 and r["reject_holm"] is True
            for r in rows
        )
        prefix = "smoke 观察" if PARTIAL else "族内 Holm 显著更优"
        print(f"{name}：{prefix} {favorable}/{len(rows)}")
    global_rows = tables["table3_hypothesis_tests"]["exploratory_per_stream"]["S3_global"]
    for row in global_rows:
        if row["method_b"] in (MATCHED, DEV):
            print(
                f"S3_global RL−{row['method_b']}：{mean_ci(row)}；"
                f"逐流 Holm p={fmt(row['p_holm'])}"
            )
    for event in tables["table5_detector_latency"]["per_event_audit"]:
        if event["method"] == FOCAL and event["scenario"] in ("LT_drift", "Recovery"):
            print(
                f"检测边界 {event['scenario']}/{event['event']}："
                f"{event['n_detected']}/{event['n_observed']}（预期 10 seeds）"
            )
    print(f"已生成 {len(files)} 个文件：")
    for path in files:
        print(f"  {path}")
    if output["warnings"]:
        print(f"警告 {len(output['warnings'])} 项，详见 JSON / Markdown。")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, ValueError, KeyError, TypeError, RuntimeError, OSError) as exc:
        print(f"Phase 2 分析失败：{exc}", file=sys.stderr)
        raise SystemExit(1) from exc
