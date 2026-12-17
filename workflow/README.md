# Research workflow and scope

The project used ARIS with Antigravity and Codex. The research question was narrowed to selective memory updates under partially observed model drift. The initial audit inspected dataset-wide summaries, including domain-level quality and cost. Pilot prompts were assigned to DEV. Router calibration used DEV episodes, including stationary and traffic-mix controls.

## Evidence included here

- `004-round4-gate-clearance.response.md` is the final pre-experiment review response for the study design. The exact hypotheses, seed grid, model definitions and statistical families are in the frozen configuration under `docs/`.
- The versioned execution manifests, recorded outputs for each seed and regenerated summary are under `reference/`. `docs/archive_sha256.json` lists the distributed file digests.
- `001-manuscript-review.response.md`, `002-manuscript-round2.response.md` and `003-manuscript-round3.response.md` are historical reviews of successive drafts in the original project. The third round assessed the supplied excerpts. It did not run an independent clean checkout. The review scores are internal judgments and carry no course-grade guarantee.
- `phase_status_redacted.json` is a redacted workflow export. Paths in that file refer to the original project. Raw prompts, private execution logs, machine paths, session identifiers and model weights are omitted.

## Revisions after the recorded reviews

The submission copy separates dataset-wide descriptive analysis from DEV-only router calibration, specifies the group-wise split and RareClean time window, distinguishes the toy replacement mean from the empty-memory default, and explains alarm attribution. In Table 4 the unadjusted p-values for H1 ModelClock and H2 Discounted LinUCB were rounded directly from the ten paired differences. Their adjusted decisions did not change. The archived statistics were regenerated to incorporate the revised mechanism explanation. The input JSONL rows, frozen split, protocol, routing core and main experiment runner have been preserved byte for byte.

The submission copy uses the term “prespecified” for the hypotheses recorded in the frozen local protocol. No external preregistration is asserted. The additional checks performed for this package cover archived records, the main statistical analysis, unit tests, synthetic smoke tests, and three full seed-201 replays using local input caches. They do not constitute a new end-to-end training or simulation of every configuration.
