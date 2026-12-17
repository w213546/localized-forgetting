# When Does Localized Forgetting Help?

**An Empirical Study of Selective Memory Decay in Non-Stationary LLM Routing**  
Yuhao Wang · Beijing University of Posts and Telecommunications

The study asks whether a router should discount all observations of a model or only observations close to a detected degradation. It uses [RouterBench](https://huggingface.co/datasets/withmartian/routerbench) quality scores and estimated costs. Changes are controlled Bernoulli interventions on the recorded matrix. No live completion service is used.

On the five localized-drift streams, the mean cumulative gap to the realized oracle falls by 30.17 with triggered local decay relative to stationary memory. Local minus matched triggered global decay is +0.27 (pointwise 95% interval −5.10 to +5.64). That comparison is inconclusive. When one model degrades across all domains, the same local policy trails the matched global policy by 15.11. Lower gap is better.

## Check the paper from saved results

Run commands from the repository root with Python 3.11 in a virtual environment. The reference environment used Python 3.11.9. The numeric checks need no GPU, downloads of model weights, or inference accounts. After installing the check dependencies, they run offline.

~~~bash
python -m pip install -r requirements-check.txt
python tools/verify.py
python tools/reanalyze.py
~~~

The first script verifies file digests, checks all 3,180 distinct method–scenario–seed combinations including budget tiers, and recomputes Tables 3–5 directly from JSONL records. It checks 208 main estimates, 19 paired comparisons including interval widths and within-family Holm adjustments, 56 secondary estimates, and the H1 hard-reset Wilcoxon sensitivity result. It reads the displayed values in `paper/sec/5_experiments.tex`.

The second script runs the original strict analysis on the 2,360 primary and ablation rows in a new subdirectory of `reanalysis/`. It recomputes the mechanism example, statistical report and four figures. Each invocation has its own output directory. The report checks 2,250 cross-method and 1,640 drift-to-anchor alignments. Fifty matched settings compare two evaluations of the same η = 5 policy, excluding timings. The other 820 rows belong to the secondary studies and are checked by the first script.

| Experiment | Design | Rows |
| --- | --- | ---: |
| Core | 16 methods × 11 streams × 10 seeds | 1,760 |
| Ablations | 12 variants × 5 streams × 10 seeds | 600 |
| Budget pacing | 7 methods × 2 streams × 3 budgets × 10 seeds | 420 |
| MiniLM | 8 methods × 5 streams × 10 seeds | 400 |

## Rebuild the inputs and replay a sample

The full environment needs PyTorch and Transformers. The reference machine used Windows, PyTorch 2.6.0+cu124, an RTX 4060 Laptop GPU and CUDA autocast for embedding generation. Use a compatible PyTorch build. The pinned versions record the original direct dependencies. They do not specify a platform-specific wheel index.

~~~bash
python -m pip install -r requirements.txt
python tools/prepare.py
python src/audit_routerbench.py
python src/audit_tokens_and_splits.py
python src/encode_routerbench_tok510.py
python src/unit_verify_routing_core.py
python src/unit_forgetting_mechanism.py
python src/smoke_test_phase2_runner.py
python tools/replay_sample.py
~~~

`tools/prepare.py` fetches only the pinned RouterBench 0-shot file and the required files for [BGE-small](https://huggingface.co/BAAI/bge-small-en-v1.5) and [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). It verifies each SHA-256 in `docs/inputs.json`. Use `--offline` for pre-staged files, or `--skip-minilm` for the primary study alone. Only load the verified pickle and locally generated embedding archives. Do not substitute untrusted pickle or NPZ files. The token audit measures full prompt lengths, so warnings about inputs longer than 512 tokens are expected during counting. BGE generation keeps the last 510 content tokens plus special tokens.

The sample replay rebuilds all paired query orders, checks the rare-domain counts and evaluates three complete seed-201 cases. It compares cumulative gap, quality, checks, triggers and, where applicable, RareClean. Different hardware, numerical libraries or encoder precision can change decisions downstream. The archive checks are the independent reference if a fresh simulation diverges.

## Run all experiments from scratch

Prepare the data and BGE cache first. Start with a clean checkout. The supplied archives are under `reference/`. The runners write new rows under `results/`, which starts empty.

~~~bash
python src/run_phase2_suite.py --suite core --workers 6
python src/run_phase2_suite.py --suite ablations --workers 6
python src/run_secondary_budget.py
python src/run_secondary_minilm.py --encode-only
python src/run_secondary_minilm.py --run-only
python tools/verify.py --fresh
python src/analyze_phase2_results.py
~~~

The core and ablation runners resume compatible interrupted runs. If the fingerprint changes, use a separate clean checkout for the next run. Never mix rows from different environments. The two secondary scripts regenerate their respective outputs. The last command also regenerates `paper/figs/`. Timing depends on hardware and concurrency. The optional DEV scripts write exploratory reports under `results/` and are unnecessary for the frozen evaluation.

## Reading the protocol

- The authoritative run configuration is `docs/frozen_phase2_config.json`. The earlier calibration record in `pilot_results/` predates the final comparison grid. The historical notes about untouched data refer to router calibration. Summary statistics on the full matrix were inspected during the initial data audit.
- The split manifest contains 3,000 fixed DEV query IDs from the pilot. The 33,478 other queries form the evaluation pool. Group A and Group B are separate simulations with fresh router states. Warm and online rows are disjoint within each group and seed. A query can reappear in a different group or seed.
- In LT_clean the five rare domains account for 800 of 5,000 online queries. RareClean is the per-seed mean on clean rare queries from index 1,500 onward. Counts for seeds 201–210 are 558, 571, 569, 577, 561, 550, 547, 560, 571 and 562. Table 3 averages these ten means. LocMacro averages five cumulative gaps, one per localized stream.
- The activated global comparator matches mean per-record log decay on the local support. Acting on more records can change the total decay. Event attribution for evaluation requires the correct model, domain and time window, and at least 10% support overlap for an anchored alarm.
- The secondary budget analysis adds stationary memory and local hard reset to the five originally named policies. The optional 5-shot check has no reported runs. All 3,180 rows use the 0-shot dataset.
- The reference report contains original runner paths relative to the experiment root. The pack places the recorded files under `reference/` to keep them separate from new work. Use `tools/reanalyze.py` for the original directory layout in isolation.

## Paper and ARIS workflow

The source uses the [CVPR 2026 author kit](https://github.com/cvpr-org/author-kit/tree/CVPR2026-v1%28latex%29). Compile in `paper/` with `tectonic -X compile main.tex`. Where available, XeTeX uses Times New Roman, Arial and Courier New. Font substitution can change line breaks. This code package retains author attribution and omits the student email. To include a contact locally, put the formatted LaTeX line in the ignored `paper/author_email.tex`.

The study used [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) for research planning, implementation and review. See [the workflow record](workflow/README.md) for the scope of the included evidence. The private course PDF is supplied separately.
