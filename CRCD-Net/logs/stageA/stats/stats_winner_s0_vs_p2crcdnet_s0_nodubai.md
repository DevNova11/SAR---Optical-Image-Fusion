### logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json vs logs/eval_E_p2_crcdnet_s0_val.json (headline_25) without dubai_islands_v2
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_E_p2_crcdnet_s0_val [psnr] | +0.3844 | [+0.1675, +0.6499] | [+0.0458, +0.8001] | 0.0166 | 0.0166 | 0.125 | 80% | +0.66 | **real** |
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_E_p2_crcdnet_s0_val [ssim] | +0.0150 | [+0.0118, +0.0182] | [+0.0122, +0.0180] | 0.0002 | 0.0006 | 0.0625 | 100% | +1.98 | **real** |
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_E_p2_crcdnet_s0_val [ssim_composite] | +0.0106 | [+0.0073, +0.0140] | [+0.0078, +0.0135] | 0.0002 | 0.0006 | 0.0625 | 100% | +1.36 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
