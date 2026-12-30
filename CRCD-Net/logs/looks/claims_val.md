# Claims about looking more than once (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

| | claim | difference [95% interval over sites] | sites ahead | p (Holm) | verdict |
|---|---|---|---|---|---|
| W1 | three runs vs one, clear images, mIoU | +0.0057 [+0.0028, +0.0321] | 6 of 6 | 0.001 | **negligible** |
| W2 | three runs vs one, 25% hidden and filled, mIoU | +0.0041 [+0.0025, +0.0301] | 6 of 6 | 0.001 | **negligible** |
| W3 | three runs vs one, 60% hidden and filled, mIoU | +0.0073 [+0.0049, +0.0257] | 6 of 6 | 0.001 | **negligible** |
| W4 | with the mirror images vs without, clear images, mIoU | +0.0004 [-0.0003, +0.0018] | 3 of 6 | 0.359 | **noise** |
| W5 | with the other dates' readings vs without, 25% hidden and filled, mIoU | +0.0026 [-0.0000, +0.0134] | 5 of 6 | 0.199 | **noise** |
| W6 | with the other dates' readings vs without, 60% hidden and filled, mIoU | +0.0026 [-0.0006, +0.0138] | 4 of 6 | 0.359 | **noise** |
| W7 | three runs vs one, the change reading's average precision | +0.0097 [+0.0010, +0.0184] | 3 of 5 | 0.078 | **suggestive** |

Agreement with Dynamic World, not accuracy against ground truth.
