# Ensemble uncertainty vs error: p2_crcdnet (fusion, 4 members, val)
Seed ensemble (no dropout). Synthetic-cloud hidden pixels; classifier errors are disagreement with Dynamic World weak labels, not ground truth.

| level | px | Spearman(std, err) | AUROC std | AUROC dist-to-visible | AUROC Gauss-disagreement | PSNR ens. mean | PSNR members |
|---|---|---|---|---|---|---|---|
| headline_25 | 449170 | 0.355 | 0.908 | 0.746 | 0.836 | 21.23 | 21.19 |
| high_60 | 480000 | 0.432 | 0.914 | 0.756 | 0.829 | 20.20 | 20.18 |

Large error = top 10% of |ensemble mean - truth| (pooled).
