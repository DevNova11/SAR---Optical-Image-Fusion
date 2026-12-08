# LORO clf (classifier), 6 folds, 31 held-out AOIs
Level headline_25. Missing folds: none. Weak labels (Dynamic World) / synthetic clouds, not ground truth.

| region | AOIs | scenes | no-fill mIoU (hidden) | true-optical mIoU (hidden) | gap | no-fill Forest | no-fill Agriculture | no-fill Urban | no-fill Bare Land | no-fill Water |
|---|---|---|---|---|---|---|---|---|---|---|
| gulf | 4 | 10 | 0.480 | 0.814 | +0.334 | 0.00 | 0.00 | 0.42 | 0.36 | 0.66 |
| northwest | 4 | 16 | 0.201 | 0.424 | +0.223 | 0.03 | 0.43 | 0.31 | 0.23 | 0.00 |
| east_coast | 7 | 28 | 0.480 | 0.519 | +0.040 | 0.35 | 0.44 | 0.71 | 0.01 | 0.88 |
| deccan_south | 6 | 22 | 0.413 | 0.625 | +0.212 | 0.58 | 0.14 | 0.75 | 0.08 | 0.51 |
| western_ghats | 7 | 27 | 0.449 | 0.751 | +0.302 | 0.69 | 0.10 | 0.63 | 0.00 | 0.38 |
| tn_coast | 3 | 12 | 0.265 | 0.455 | +0.190 | 0.25 | 0.16 | 0.60 | 0.00 | 0.32 |
| **mean ± std over folds** | | | 0.381 ± 0.119 | 0.598 ± 0.160 | +0.217 ± 0.103 | 0.32 ± 0.28 | 0.21 ± 0.18 | 0.57 ± 0.17 | 0.11 ± 0.15 | 0.46 ± 0.30 |
| **pooled** | 31 | 115 | 0.446 | 0.715 | +0.269 | 0.45 | 0.30 | 0.63 | 0.28 | 0.57 |

Clean scenes, all labelled pixels:
| region | true-optical mIoU | SAR-only mIoU |
|---|---|---|
| gulf | 0.701 | 0.216 |
| northwest | 0.400 | 0.139 |
| east_coast | 0.529 | 0.393 |
| deccan_south | 0.584 | 0.340 |
| western_ghats | 0.614 | 0.250 |
| tn_coast | 0.486 | 0.167 |
| **mean ± std** | 0.552 ± 0.105 | 0.251 ± 0.099 |
