### logs/postP5/eval_m3_long3k_sardrop_s2_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s2_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [psnr] | +0.1557 | [+0.0236, +0.3117] | [-0.0461, +0.4312] | 0.191 | 0.191 | 0.312 | 83% | +0.42 | **suggestive** |
| eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [ssim] | +0.0054 | [+0.0029, +0.0086] | [+0.0022, +0.0104] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.74 | **real** |
| eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [ssim_composite] | +0.0051 | [+0.0023, +0.0084] | [+0.0019, +0.0101] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.64 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [mIoU] | -0.0047 | [-0.0154, +0.0062] | [-0.0080, +0.0041] | 0.535 | 1 | 0.469 | 50% | -0.32 | **noise** |
| downstream eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [IoU Forest] | +0.0068 | [-0.0069, +0.0197] | [-0.0158, +0.0267] | 0.394 | 1 | 0.875 | 33% | -0.18 | **noise** |
| downstream eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [IoU Agriculture] | -0.0192 | [-0.0283, -0.0062] | [-0.0355, +0.0081] | 0.309 | 1 | 1 | 50% | -0.02 | **suggestive** |
| downstream eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [IoU Urban] | -0.0055 | [-0.0128, +0.0021] | [-0.0183, +0.0063] | 0.553 | 1 | 0.312 | 40% | -0.57 | **noise** |
| downstream eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [IoU Bare Land] | -0.0156 | [-0.0513, +0.0103] | [-0.0158, +0.0000] | 0.681 | - | 1 | 0% | -0.50 | **insufficient** |
| downstream eval_m3_long3k_sardrop_s2_val vs eval_r2_d5_w64_early__l1_ssim__refine_s2_val [IoU Water] | +0.0099 | [-0.0066, +0.0358] | [+0.0060, +0.0297] | 0.0002 | 0.001 | 0.125 | 100% | +1.13 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
