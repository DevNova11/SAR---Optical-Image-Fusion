### results/eval_P5_stagea_s0_test.json vs results/eval_P5_p2_crcdnet_s0_test.json (headline_25) without bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [psnr] | +0.3867 | [+0.1765, +0.6068] | [+0.0851, +0.7448] | 0.0028 | 0.0028 | 0.0625 | 83% | +0.74 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim] | +0.0195 | [+0.0138, +0.0256] | [+0.0127, +0.0276] | 0.0002 | 0.0006 | 0.0312 | 100% | +1.34 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim_composite] | +0.0143 | [+0.0085, +0.0213] | [+0.0079, +0.0243] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.91 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
