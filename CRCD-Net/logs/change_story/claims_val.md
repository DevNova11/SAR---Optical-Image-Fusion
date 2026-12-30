# Claims about the change reading (post hoc, validation sites; verdicts by the rule in evaluation/stats.py)

### c01_p2_saropt
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| likelihood vs the hand-set rules, average precision | +0.1619 | [+0.0923, +0.2188] | [+0.0923, +0.2188] | 0.0002 | 0.0014 | 0.0625 | 100% | +2.04 | **real** |
| likelihood of 30% or more vs what the rules flag, F1 | +0.0410 | [-0.0558, +0.1295] | [-0.0558, +0.1295] | 0.403 | 1 | 0.5 | 60% | +0.34 | **noise** |
| hotspots that hold up, the same two | +0.2982 | [+0.1488, +0.4315] | [+0.1488, +0.4315] | 0.0002 | 0.0014 | 0.0625 | 83% | +1.54 | **real** |
| likelihood vs comparing two trained maps, average precision | +0.0078 | [-0.0753, +0.0716] | [-0.0753, +0.0716] | 0.844 | 1 | 0.812 | 80% | +0.08 | **noise** |
| all dates vs the first and the last, average precision | -0.0343 | [-0.1084, +0.0151] | [-0.1084, +0.0151] | 0.343 | 1 | 0.625 | 40% | -0.42 | **noise** |
| 20 m neighbourhood vs single pixels, average precision | +0.0326 | [-0.0215, +0.1004] | [-0.0215, +0.1004] | 0.292 | 1 | 0.438 | 80% | +0.41 | **noise** |
| with the change in the two images vs without, average precision | +0.0095 | [-0.0436, +0.0556] | [-0.0436, +0.0556] | 0.691 | 1 | 0.625 | 80% | +0.16 | **noise** |

### c06_p2_balanced
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| likelihood vs the hand-set rules, average precision | +0.2304 | [+0.0992, +0.4135] | [+0.0992, +0.4135] | 0.0002 | 0.0014 | 0.0625 | 100% | +1.12 | **real** |
| likelihood of 30% or more vs what the rules flag, F1 | +0.1159 | [-0.0258, +0.2949] | [-0.0258, +0.2949] | 0.144 | 0.578 | 0.312 | 80% | +0.55 | **noise** |
| hotspots that hold up, the same two | +0.4063 | [+0.2338, +0.5264] | [+0.2338, +0.5264] | 0.0002 | 0.0014 | 0.0625 | 83% | +1.96 | **real** |
| likelihood vs comparing two trained maps, average precision | +0.0361 | [-0.0125, +0.0875] | [-0.0125, +0.0875] | 0.149 | 0.578 | 0.5 | 40% | +0.56 | **noise** |
| all dates vs the first and the last, average precision | -0.0244 | [-0.0693, +0.0177] | [-0.0693, +0.0177] | 0.318 | 0.635 | 0.438 | 40% | -0.42 | **noise** |
| 20 m neighbourhood vs single pixels, average precision | +0.0565 | [+0.0201, +0.1099] | [+0.0201, +0.1099] | 0.0002 | 0.0014 | 0.0625 | 100% | +0.93 | **real** |
| with the change in the two images vs without, average precision | +0.0039 | [-0.0433, +0.0366] | [-0.0433, +0.0366] | 0.756 | 0.756 | 0.875 | 80% | +0.07 | **noise** |

Agreement with Dynamic World, not accuracy against ground truth.
