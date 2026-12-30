# Claims about the change reading (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### c06_p2_balanced
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| likelihood vs the hand-set rules, average precision | +0.2402 | [+0.1039, +0.4310] | [+0.1039, +0.4310] | 0.0002 | 0.0014 | 0.0625 | 100% | +1.13 | **real** |
| likelihood of 30% or more vs what the rules flag, F1 | +0.1170 | [-0.0353, +0.3088] | [-0.0353, +0.3088] | 0.194 | 0.778 | 0.312 | 80% | +0.51 | **noise** |
| hotspots that hold up, the same two | +0.5428 | [+0.5034, +0.5786] | [+0.5034, +0.5786] | 0.0002 | 0.0014 | 0.0625 | 100% | +11.40 | **real** |
| likelihood vs comparing two trained maps, average precision | +0.0292 | [-0.0254, +0.0838] | [-0.0254, +0.0838] | 0.292 | 0.876 | 0.5 | 40% | +0.41 | **noise** |
| all dates vs the first and the last, average precision | -0.0225 | [-0.0643, +0.0193] | [-0.0643, +0.0193] | 0.328 | 0.876 | 0.438 | 40% | -0.41 | **noise** |
| 20 m neighbourhood vs single pixels, average precision | +0.0495 | [+0.0081, +0.1082] | [+0.0081, +0.1082] | 0.0002 | 0.0014 | 0.0625 | 100% | +0.75 | **real** |
| with the change in the two images vs without, average precision | +0.0022 | [-0.0479, +0.0377] | [-0.0479, +0.0377] | 0.838 | 0.876 | 0.938 | 80% | +0.04 | **noise** |

Agreement with Dynamic World, not accuracy against ground truth.
