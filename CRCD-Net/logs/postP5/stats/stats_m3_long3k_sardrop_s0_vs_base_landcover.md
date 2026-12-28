### logs/postP5/eval_m3_long3k_sardrop_s0_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [psnr] | +0.1738 | [+0.0626, +0.2818] | [+0.0582, +0.3076] | 0.0008 | 0.0016 | 0.0625 | 83% | +0.62 | **real** |
| eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [ssim] | +0.0045 | [+0.0025, +0.0068] | [+0.0015, +0.0080] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.83 | **negligible** |
| eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [ssim_composite] | +0.0038 | [+0.0020, +0.0057] | [+0.0012, +0.0064] | 0.0008 | 0.0016 | 0.0625 | 83% | +0.79 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [mIoU] | +0.0175 | [+0.0019, +0.0353] | [-0.0043, +0.0262] | 0.117 | 0.587 | 0.625 | 50% | +0.22 | **suggestive** |
| downstream eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Forest] | +0.0035 | [-0.0312, +0.0292] | [-0.0570, +0.0380] | 0.872 | 0.872 | 0.75 | 33% | -0.26 | **noise** |
| downstream eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Agriculture] | +0.0153 | [-0.0056, +0.0413] | [-0.0168, +0.0714] | 0.204 | 0.766 | 0.0625 | 83% | +0.71 | **noise** |
| downstream eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Urban] | +0.0227 | [+0.0043, +0.0399] | [-0.0123, +0.0446] | 0.192 | 0.766 | 0.188 | 80% | +0.85 | **suggestive** |
| downstream eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Bare Land] | +0.0279 | [-0.0027, +0.1027] | [+0.0000, +0.0283] | 0.683 | - | 1 | 20% | +0.45 | **insufficient** |
| downstream eval_m3_long3k_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Water] | +0.0179 | [+0.0002, +0.0334] | [-0.0110, +0.0255] | 0.435 | 0.87 | 0.75 | 50% | -0.24 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
