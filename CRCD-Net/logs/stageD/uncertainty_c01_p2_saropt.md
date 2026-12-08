# Ensemble uncertainty vs error: c01_p2_saropt (classifier, 3 members, val)
Seed ensemble (no dropout). Synthetic-cloud hidden pixels; classifier errors are disagreement with Dynamic World weak labels, not ground truth.

| condition | px | error | AUROC entropy | AUROC MI | AUROC 1-maxp | AUROC single entropy | E-AURC entropy | E-AURC single | mIoU ens. | mIoU single |
|---|---|---|---|---|---|---|---|---|---|---|
| clean | 480000 | 0.161 | 0.784 | 0.758 | 0.793 | 0.753 | 0.0571 | 0.0888 | 0.672 | 0.600 |
| headline_25 | 443699 | 0.325 | 0.727 | 0.565 | 0.744 | 0.734 | 0.1184 | 0.1152 | 0.450 | 0.441 |
| high_60 | 474386 | 0.337 | 0.708 | 0.555 | 0.732 | 0.710 | 0.1261 | 0.1213 | 0.419 | 0.415 |
