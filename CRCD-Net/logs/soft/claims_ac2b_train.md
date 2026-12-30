# Training recipes of the land-cover classifier (train sites, post hoc; verdicts by the rule in evaluation/stats.py)

| | claim | difference [95% interval over sites] | sites ahead | p (Holm) | verdict |
|---|---|---|---|---|---|
| m1_clear | m1 vs b0, clear images, mIoU | +0.0485 [-0.0256, +0.1260] | 8 of 25 | 1.000 | **suggestive** |
| m1_filled_headline_25 | m1 vs b0, 25% hidden and filled, mIoU | +0.0283 [-0.0489, +0.1152] | 10 of 25 | 1.000 | **noise** |
| m1_nofill_headline_25 | m1 vs b0, 25% hidden, radar only, mIoU | +0.0030 [-0.0395, +0.0362] | 7 of 25 | 1.000 | **noise** |
| m1_filled_high_60 | m1 vs b0, 60% hidden and filled, mIoU | +0.0283 [-0.0504, +0.1159] | 13 of 25 | 1.000 | **noise** |
| m1_nofill_high_60 | m1 vs b0, 60% hidden, radar only, mIoU | -0.0315 [-0.0581, +0.0135] | 8 of 25 | 1.000 | **suggestive** |
| m1_change | m1 vs b0, the change reading's average precision | +0.0449 [-0.0120, +0.1060] | 11 of 21 | 1.000 | **noise** |
| b0+b0_clear | b0+b0 vs b0, clear images, mIoU | +0.0055 [+0.0003, +0.0154] | 22 of 25 | 0.408 | **suggestive** |
| b0+b0_filled_headline_25 | b0+b0 vs b0, 25% hidden and filled, mIoU | +0.0117 [+0.0037, +0.0333] | 20 of 25 | 0.014 | **real** |
| b0+b0_nofill_headline_25 | b0+b0 vs b0, 25% hidden, radar only, mIoU | +0.0118 [+0.0015, +0.0180] | 16 of 25 | 0.153 | **suggestive** |
| b0+b0_filled_high_60 | b0+b0 vs b0, 60% hidden and filled, mIoU | +0.0085 [+0.0020, +0.0237] | 21 of 25 | 0.085 | **suggestive** |
| b0+b0_nofill_high_60 | b0+b0 vs b0, 60% hidden, radar only, mIoU | +0.0047 [-0.0011, +0.0112] | 19 of 25 | 1.000 | **noise** |
| b0+b0_change | b0+b0 vs b0, the change reading's average precision | +0.0185 [+0.0016, +0.0420] | 16 of 21 | 0.328 | **suggestive** |
| b0+m1_clear | b0+m1 vs b0, clear images, mIoU | +0.0550 [+0.0064, +0.1164] | 18 of 25 | 0.128 | **suggestive** |
| b0+m1_filled_headline_25 | b0+m1 vs b0, 25% hidden and filled, mIoU | +0.0517 [+0.0061, +0.1131] | 15 of 25 | 0.235 | **suggestive** |
| b0+m1_nofill_headline_25 | b0+m1 vs b0, 25% hidden, radar only, mIoU | +0.0239 [-0.0101, +0.0448] | 11 of 25 | 1.000 | **noise** |
| b0+m1_filled_high_60 | b0+m1 vs b0, 60% hidden and filled, mIoU | +0.0501 [+0.0019, +0.1121] | 19 of 25 | 0.350 | **suggestive** |
| b0+m1_nofill_high_60 | b0+m1 vs b0, 60% hidden, radar only, mIoU | -0.0020 [-0.0167, +0.0214] | 14 of 25 | 1.000 | **noise** |
| b0+m1_change | b0+m1 vs b0, the change reading's average precision | +0.0390 [+0.0043, +0.0784] | 16 of 21 | 0.331 | **suggestive** |

Agreement with Dynamic World, not accuracy against ground truth.
