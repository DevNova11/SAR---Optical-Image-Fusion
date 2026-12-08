### results/eval_P5_stagea_s0_test.json vs results/eval_P5_p2_crcdnet_s0_test.json (headline_25) without custom_25p2986_55p3123
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [psnr] | +0.3883 | [+0.1953, +0.5891] | [+0.1190, +0.7173] | 0.0016 | 0.0016 | 0.0625 | 83% | +0.78 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim] | +0.0160 | [+0.0117, +0.0203] | [+0.0101, +0.0233] | 0.0002 | 0.0006 | 0.0312 | 100% | +1.44 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim_composite] | +0.0101 | [+0.0067, +0.0133] | [+0.0062, +0.0140] | 0.0002 | 0.0006 | 0.0312 | 100% | +1.20 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
