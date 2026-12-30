# Documents

Start with the claims. Everything else supports them.

| Read | for |
|---|---|
| [claims.md](claims.md) | every claim with its size, interval and verdict: real, suggestive or noise. Sections A to P are the study; from Q on they came after its one test run |
| [MODEL_CARD.md](MODEL_CARD.md) | what the models are, what they may be used for, how to load them |
| [DATA_CARD.md](DATA_CARD.md) | the scenes, the labels, the split and the known issues |
| [webapp.md](webapp.md) | the web app: pages, API, safeguards and tests |
| [reproduce.md](reproduce.md) | every step from the Earth Engine export to the final tables |
| [environment.md](environment.md) | the machine and the package versions |

[workflow.png](workflow.png) shows how it works, the fill added after the study included, [architecture.png](architecture.png) the fill network. Both are
drawn by `tools/make_diagrams.py`.

## Records

| Record | of |
|---|---|
| [experiments.md](experiments.md) | every run in order, with its config, split version, seed and scores |
| [program_status.md](program_status.md) | what was done, stage by stage, and the decisions taken |
| [final_protocol.md](final_protocol.md), `final_protocol.sha256` | the plan and the predictions, frozen before the one test run. Never edit them: a test compares the fingerprints |
| [stageA_results.md](stageA_results.md) | the search for the fusion network |
| [stageC_results.md](stageC_results.md) | change detection under cloud |
| [stageD_results.md](stageD_results.md) | held-out regions, missing inputs, uncertainty |
| [real_clouds.md](real_clouds.md) | the export of real cloudy scenes and their scores |

## Background

- [notes/](notes/): working notes of single sessions, the web app's check record (`webapp_history.md`), and
  `RESEARCH_NOVELTY.md`, the pitch for the provenance rules from before the study. The current claims are in `claims.md`.
- [ML_TRAINING_GUIDE.md](ML_TRAINING_GUIDE.md): the training plan from before the program. Its label mapping
  (section 3.3) is still the one in use.
- [proposals/](proposals/): changes that were proposed and what became of them.

The saved scores are in [`../logs/`](../logs/) and [`../results/`](../results/), the report drafts in
[`../paper/`](../paper/).
