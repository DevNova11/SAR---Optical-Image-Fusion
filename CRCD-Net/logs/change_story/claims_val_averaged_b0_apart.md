# Claims about the change reading (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### c06_p2_balanced
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| likelihood vs the hand-set rules, average precision | +0.1957 | [+0.0711, +0.3911] | [+0.0711, +0.3911] | 0.0002 | 0.0014 | 0.0625 | 100% | +0.89 | **real** |
| likelihood of 30% or more vs what the rules flag, F1 | +0.1155 | [-0.0384, +0.2995] | [-0.0384, +0.2995] | 0.181 | 0.316 | 0.375 | 60% | +0.51 | **noise** |
| hotspots that hold up, the same two | +0.4774 | [+0.4442, +0.5300] | [+0.4442, +0.5300] | 0.0002 | 0.0014 | 0.125 | 100% | +8.79 | **real** |
| likelihood vs comparing two trained maps, average precision | -0.0153 | [-0.0371, +0.0072] | [-0.0371, +0.0072] | 0.158 | 0.316 | 0.312 | 40% | -0.55 | **noise** |
| all dates vs the first and the last, average precision | -0.0768 | [-0.1040, -0.0513] | [-0.1040, -0.0513] | 0.0002 | 0.0014 | 0.0625 | 0% | -2.25 | **real** |
| 20 m neighbourhood vs single pixels, average precision | +0.0339 | [+0.0100, +0.0700] | [+0.0100, +0.0700] | 0.0002 | 0.0014 | 0.0625 | 100% | +0.87 | **real** |
| with the change in the two images vs without, average precision | +0.0276 | [+0.0045, +0.0556] | [+0.0045, +0.0556] | 0.007 | 0.021 | 0.125 | 80% | +0.80 | **real** |

Agreement with Dynamic World, not accuracy against ground truth.
