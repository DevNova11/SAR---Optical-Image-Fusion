# Saved scores: training and validation sites

What the experiments wrote. The statistics, the figures and the web app read these files; nothing here is edited by
hand. The one test run is in [`../results/`](../results/).

| Files | Written by | Contents |
|---|---|---|
| `eval_<run>_val.json` | `fusion/eval_fusion.py` | how close a fill is to the true image, by cloud level, class and site |
| `landcover_benchmark_*` | `evaluation/landcover_benchmark.py` | land cover in the gap: Gaussian fill, fusion fill, no fill, true image |
| `classifier_benchmark_*` | `evaluation/classifier_benchmark.py` | the same for eight classifier recipes |
| `change_benchmark_*`, `change_thresholds_*` | `evaluation/change_benchmark.py` | change between two dates with a cloud on the later one |
| `story_*`, `change_stories_*` | `semantics/story_check.py`, `evaluation/change_stories.py` | sites whose history is known |
| `bare_land_*` | `evaluation/diagnose_bare_land.py` | why Bare Land drops under a fill |
| `c0*`, `cc0*`, `e0*`, `p2_*`, `train_*` | the trainers | training summaries: classifiers, change heads, fusion networks |

| Folder | Contents |
|---|---|
| `stageA/` | the search for the fusion network: rungs `r0`, `r1`, `rl` (losses) and `r2` (finalists), with `stats/` |
| `stageC/`, `stageD/`, `stageE/` | change detection; held-out regions, missing inputs and uncertainty; the claim statistics |
| `real_clouds/` | the validation sites under real clouds |
| `postP5/` | work after the test run: more held-out folds, and the search that gave v2, with its job queue |
| `frame_check/` | what the empty border of a scene does to the scores |
| `program/` | `status.tsv`: start, end and seconds of every job |

A `.done` file marks a finished job; the runners skip it. Console logs (`*.log`) stay on the machine that ran them.
