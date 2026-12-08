### results/eval_P5_stagea_s0_test.json vs results/eval_P5_p2_crcdnet_s0_test.json (headline_25) without custom_25p2986_55p3123, bailadila_mining_test
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [psnr] | +0.3993 | [+0.1717, +0.6429] | [+0.0676, +0.7926] | 0.0044 | 0.0044 | 0.125 | 80% | +0.73 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim] | +0.0176 | [+0.0127, +0.0224] | [+0.0115, +0.0255] | 0.0002 | 0.0006 | 0.0625 | 100% | +1.55 | **real** |
| eval_P5_stagea_s0_test vs eval_P5_p2_crcdnet_s0_test [ssim_composite] | +0.0110 | [+0.0069, +0.0147] | [+0.0064, +0.0151] | 0.0002 | 0.0006 | 0.0625 | 100% | +1.23 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
