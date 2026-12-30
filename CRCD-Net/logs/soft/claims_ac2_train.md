# Training recipes of the land-cover classifier (train sites, post hoc; verdicts by the rule in evaluation/stats.py)

| | claim | difference [95% interval over sites] | sites ahead | p (Holm) | verdict |
|---|---|---|---|---|---|
| m1_clear | m1 vs b0, clear images, mIoU | +0.0485 [-0.0256, +0.1260] | 8 of 25 | 1.000 | **suggestive** |
| m1_filled_headline_25 | m1 vs b0, 25% hidden and filled, mIoU | +0.0283 [-0.0489, +0.1152] | 10 of 25 | 1.000 | **noise** |
| m1_nofill_headline_25 | m1 vs b0, 25% hidden, radar only, mIoU | +0.0030 [-0.0395, +0.0362] | 7 of 25 | 1.000 | **noise** |
| m1_filled_high_60 | m1 vs b0, 60% hidden and filled, mIoU | +0.0283 [-0.0504, +0.1159] | 13 of 25 | 1.000 | **noise** |
| m1_nofill_high_60 | m1 vs b0, 60% hidden, radar only, mIoU | -0.0315 [-0.0581, +0.0135] | 8 of 25 | 0.745 | **suggestive** |
| m1_change | m1 vs b0, the change reading's average precision | +0.0449 [-0.0120, +0.1060] | 11 of 21 | 0.745 | **noise** |

Agreement with Dynamic World, not accuracy against ground truth.
