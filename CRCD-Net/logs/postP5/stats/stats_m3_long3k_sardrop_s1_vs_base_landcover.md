### logs/postP5/eval_m3_long3k_sardrop_s1_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s1_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [psnr] | +0.0317 | [-0.0961, +0.1683] | [-0.0475, +0.1119] | 0.446 | 0.446 | 0.5 | 67% | +0.09 | **noise** |
| eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [ssim] | +0.0052 | [+0.0025, +0.0086] | [+0.0016, +0.0090] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.67 | **real** |
| eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [ssim_composite] | +0.0049 | [+0.0022, +0.0084] | [+0.0016, +0.0085] | 0.0002 | 0.0006 | 0.0625 | 83% | +0.63 | **negligible** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [mIoU] | -0.0061 | [-0.0214, +0.0067] | [-0.0116, +0.0103] | 0.681 | 1 | 0.875 | 33% | -0.06 | **noise** |
| downstream eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Forest] | +0.0076 | [-0.0091, +0.0367] | [-0.0103, +0.0601] | 0.614 | 1 | 0.5 | 33% | +0.40 | **noise** |
| downstream eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Agriculture] | +0.0065 | [-0.0053, +0.0213] | [-0.0053, +0.0212] | 0.377 | 1 | 0.625 | 33% | -0.21 | **noise** |
| downstream eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Urban] | -0.0037 | [-0.0141, +0.0034] | [-0.0159, +0.0052] | 0.421 | 1 | 0.25 | 40% | -0.63 | **noise** |
| downstream eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Bare Land] | -0.0468 | [-0.0914, -0.0064] | [-0.0478, +0.0000] | 0.683 | - | 1 | 0% | -0.45 | **insufficient** |
| downstream eval_m3_long3k_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Water] | +0.0058 | [-0.0116, +0.0238] | [+0.0036, +0.0130] | 0.0449 | 0.224 | 1 | 75% | -0.15 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
