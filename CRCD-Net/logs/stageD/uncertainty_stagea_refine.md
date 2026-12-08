# Ensemble uncertainty vs error: stagea_refine (fusion, 3 members, val)
Seed ensemble (no dropout). Synthetic-cloud hidden pixels; classifier errors are disagreement with Dynamic World weak labels, not ground truth.

| level | px | Spearman(std, err) | AUROC std | AUROC dist-to-visible | AUROC Gauss-disagreement | PSNR ens. mean | PSNR members |
|---|---|---|---|---|---|---|---|
| headline_25 | 449170 | 0.516 | 0.860 | 0.741 | 0.812 | 21.68 | 21.64 |
| high_60 | 480000 | 0.434 | 0.822 | 0.730 | 0.806 | 20.69 | 20.64 |

Large error = top 10% of |ensemble mean - truth| (pooled).
