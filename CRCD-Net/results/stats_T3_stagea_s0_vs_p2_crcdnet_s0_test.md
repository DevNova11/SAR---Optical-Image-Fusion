### results/eval_P5_stagea_s0_test.json vs results/eval_P5_p2_crcdnet_s0_test.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [psnr] | +0.3785 | [+0.2039, +0.5659] | [+0.1286, +0.6920] | 0.0008 | 0.0008 | 0.0312 | 86% | +0.79 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim] | +0.0177 | [+0.0126, +0.0230] | [+0.0113, +0.0252] | 0.0002 | 0.0006 | 0.0156 | 100% | +1.26 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim_composite] | +0.0130 | [+0.0081, +0.0191] | [+0.0076, +0.0212] | 0.0002 | 0.0006 | 0.0156 | 100% | +0.87 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
