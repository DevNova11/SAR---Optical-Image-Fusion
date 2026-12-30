# Claims about the change reading (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### c06_p2_balanced
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| likelihood vs the hand-set rules, average precision | +0.2394 | [+0.1023, +0.4333] | [+0.1023, +0.4333] | 0.0002 | 0.0014 | 0.0625 | 100% | +1.11 | **real** |
| likelihood of 30% or more vs what the rules flag, F1 | +0.1131 | [-0.0425, +0.3078] | [-0.0425, +0.3078] | 0.195 | 0.778 | 0.375 | 60% | +0.49 | **noise** |
| hotspots that hold up, the same two | +0.5535 | [+0.5142, +0.5800] | [+0.5142, +0.5800] | 0.0002 | 0.0014 | 0.0625 | 100% | +12.76 | **real** |
| likelihood vs comparing two trained maps, average precision | +0.0285 | [-0.0240, +0.0809] | [-0.0240, +0.0809] | 0.298 | 0.893 | 0.5 | 40% | +0.42 | **noise** |
| all dates vs the first and the last, average precision | -0.0225 | [-0.0643, +0.0193] | [-0.0643, +0.0193] | 0.328 | 0.893 | 0.438 | 40% | -0.41 | **noise** |
| 20 m neighbourhood vs single pixels, average precision | +0.0495 | [+0.0081, +0.1082] | [+0.0081, +0.1082] | 0.0002 | 0.0014 | 0.0625 | 100% | +0.75 | **real** |
| with the change in the two images vs without, average precision | +0.0015 | [-0.0531, +0.0397] | [-0.0531, +0.0397] | 0.88 | 0.893 | 1 | 80% | +0.02 | **noise** |

Agreement with Dynamic World, not accuracy against ground truth.
