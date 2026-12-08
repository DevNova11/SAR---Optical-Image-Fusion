### logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json vs logs/eval_E_p2_crcdnet_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_E_p2_crcdnet_s0_val [psnr] | +0.3646 | [+0.1743, +0.6022] | [+0.0824, +0.7166] | 0.0106 | 0.0106 | 0.0625 | 83% | +0.67 | **real** |
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_E_p2_crcdnet_s0_val [ssim] | +0.0165 | [+0.0131, +0.0202] | [+0.0131, +0.0204] | 0.0002 | 0.0006 | 0.0312 | 100% | +1.83 | **real** |
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_E_p2_crcdnet_s0_val [ssim_composite] | +0.0128 | [+0.0090, +0.0168] | [+0.0087, +0.0177] | 0.0002 | 0.0006 | 0.0312 | 100% | +1.28 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
