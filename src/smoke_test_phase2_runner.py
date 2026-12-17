"""Zero-TEST-peek smoke test for src/run_phase2_suite.py.

Verifies:
1. Frozen config v3 validation passes for all 16 core methods & 12 ablations.
2. Dataset dedup, embedding alignment, and 3,000 DEV / 33,478 TEST disjointness pass.
3. All 10 paired seeds pass Group A & Group B no-replacement pool construction.
4. Every single one of the 16 core + 12 ablation routers instantiates and runs cleanly
   through run_evaluation + compute_s0_counterfactual_decomposition + canonical_json
   using SYNTHETIC tensors (zero evaluation on untouched TEST outcomes prior to gate clearance).
"""
from __future__ import annotations

from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import run_phase2_suite as runner


def main() -> None:
    cfg = runner.read_json(ROOT / "docs" / "frozen_phase2_config.json")
    runner.validate_config(cfg)
    print(f"[PASS] validate_config ({cfg['config_version']})")

    core = runner.import_core(ROOT)
    data = runner.load_dataset(ROOT, core, cfg)
    print(
        f"[PASS] load_dataset: total={len(data.sample_ids)}, "
        f"dev={len(data.dev_ids)}, test={len(data.test_idx)}, models={len(data.model_names)}"
    )

    for s in runner.SEEDS:
        ga = runner.make_group(data, s, "A")
        gb = runner.make_group(data, s, "B")
        assert len(ga.warm_idx) == 500 and len(ga.base_idx) == 2800 and len(ga.mix_idx) == 2800
        assert len(gb.warm_idx) == 600 and len(gb.base_idx) == 5000
    print(f"[PASS] All {len(runner.SEEDS)} paired seeds validated for Group A & Group B")

    # Build a tiny synthetic Dataset (T=120) so we test every constructor + evaluation path
    # without evaluating a single untouched TEST query before Round-3 gate clearance!
    rng = np.random.default_rng(777)
    n_warm, n_stream, dim = 60, 120, 32
    n_tot = n_warm + n_stream
    embs = rng.normal(size=(n_tot, dim)).astype(np.float32)
    embs /= np.linalg.norm(embs, axis=1, keepdims=True)
    fams = np.array(["hellaswag", "gsm8k", "mmlu", "arc", "winogrande"] * (n_tot // 5))
    scores = rng.binomial(1, 0.7, size=(n_tot, len(data.model_names))).astype(np.float64)
    costs = rng.uniform(0.0001, 0.005, size=(n_tot, len(data.model_names))).astype(np.float64)
    sids = np.array([f"syn_{i}" for i in range(n_tot)], dtype=str)
    syn_data = runner.Dataset(
        sample_ids=sids,
        families=fams,
        embeddings=embs,
        scores=scores,
        costs=costs,
        model_names=data.model_names,
        test_idx=np.arange(n_tot),
        dev_ids=frozenset(),
    )
    warm_idx = np.arange(n_warm)
    stream_idx = np.arange(n_warm, n_tot)
    runner._WORKER["config"] = cfg

    all_methods = list(runner.CORE_METHODS) + list(runner.ABLATIONS.keys())
    syn_events = [
        core.DriftEvent(
            "syn_ev", "zero-one-ai/Yi-34B-Chat", "hellaswag", 40, 100, "bernoulli", 0.15
        )
    ]

    for m in all_methods:
        warm_x, stream_x = runner.centered_arrays(
            core, syn_data, warm_idx, stream_idx, centered=not m.endswith("_uncentered")
        )
        # S0 anchor
        r0, spec0 = runner.build_router(core, cfg, m, 201, syn_data, warm_idx, warm_x)
        ctx0 = runner.evaluation_context(
            syn_data, warm_idx, stream_idx, warm_x, stream_x, [], 201, 201000, "A", cfg
        )
        res0, _ = runner.run_evaluation(core, r0, ctx0)
        # Drifted stream + counterfactual decomposition
        r1, _ = runner.build_router(core, cfg, m, 201, syn_data, warm_idx, warm_x)
        ctx1 = runner.evaluation_context(
            syn_data, warm_idx, stream_idx, warm_x, stream_x, syn_events, 201, 201002, "A", cfg
        )
        res1, masks1 = runner.run_evaluation(core, r1, ctx1)
        decomp = core.compute_s0_counterfactual_decomposition(
            res1["step_gaps"], res0["step_gaps"], masks1
        )
        res1["counterfactual_vs_s0"] = decomp
        res1.pop("step_gaps", None)
        res1.pop("step_chosen_u", None)
        res1.pop("step_oracle_u", None)
        res1.pop("trigger_events", None)
        _ = runner.canonical_json(res1)

    print(f"[PASS] All {len(all_methods)} methods (16 core + 12 ablations) passed synthetic E2E + counterfactual + JSONL check!")


if __name__ == "__main__":
    main()
