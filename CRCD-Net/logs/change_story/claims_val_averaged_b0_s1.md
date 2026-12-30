# Claims about the change reading (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### c06_p2_balanced_s0+1+2&s1
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| likelihood vs the hand-set rules, average precision | +0.2683 | [+0.1205, +0.4724] | [+0.1205, +0.4724] | 0.0002 | 0.0014 | 0.0625 | 100% | +1.19 | **real** |
| likelihood of 30% or more vs what the rules flag, F1 | +0.1176 | [-0.0414, +0.3351] | [-0.0414, +0.3351] | 0.236 | 0.945 | 0.438 | 60% | +0.47 | **noise** |
| hotspots that hold up, the same two | +0.6151 | [+0.5284, +0.6654] | [+0.5284, +0.6654] | 0.0002 | 0.0014 | 0.125 | 100% | +6.93 | **real** |
| likelihood vs comparing two trained maps, average precision | +0.0294 | [-0.0294, +0.0883] | [-0.0294, +0.0883] | 0.345 | 1 | 0.5 | 40% | +0.39 | **noise** |
| all dates vs the first and the last, average precision | -0.0099 | [-0.0484, +0.0287] | [-0.0484, +0.0287] | 0.652 | 1 | 0.75 | 40% | -0.20 | **noise** |
| 20 m neighbourhood vs single pixels, average precision | +0.0459 | [-0.0030, +0.1028] | [-0.0030, +0.1028] | 0.064 | 0.32 | 0.25 | 60% | +0.66 | **noise** |
| with the change in the two images vs without, average precision | -0.0066 | [-0.0522, +0.0208] | [-0.0522, +0.0208] | 0.638 | 1 | 1 | 80% | -0.13 | **noise** |

Agreement with Dynamic World, not accuracy against ground truth.
