### logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json vs logs/eval_r2_d5_w64_early__l1_ssim_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_r2_d5_w64_early__l1_ssim_s0_val [psnr] | +0.0347 | [-0.0420, +0.1206] | [-0.0478, +0.1199] | 0.426 | 0.426 | 0.469 | 67% | +0.16 | **noise** |
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_r2_d5_w64_early__l1_ssim_s0_val [ssim] | +0.0042 | [+0.0019, +0.0068] | [+0.0011, +0.0073] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.65 | **negligible** |
| eval_r2_d5_w64_early__l1_ssim__refine_s0_val vs eval_r2_d5_w64_early__l1_ssim_s0_val [ssim_composite] | +0.0042 | [+0.0019, +0.0069] | [+0.0010, +0.0074] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.65 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
