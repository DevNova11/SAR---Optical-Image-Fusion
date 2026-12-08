### logs/real_clouds/realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val.json vs logs/real_clouds/realcloud_eval_transplant_rc1_p2_crcdnet_s0_val.json (transplant)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val vs realcloud_eval_transplant_rc1_p2_crcdnet_s0_val [psnr] | +0.7153 | [+0.4268, +1.0437] | [+0.2116, +1.3263] | 0.001 | 0.001 | 0.0625 | 83% | +0.90 | **real** |
| realcloud_eval_transplant_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val vs realcloud_eval_transplant_rc1_p2_crcdnet_s0_val [ssim] | +0.0306 | [+0.0240, +0.0373] | [+0.0200, +0.0406] | 0.0002 | 0.0004 | 0.0312 | 100% | +1.79 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
