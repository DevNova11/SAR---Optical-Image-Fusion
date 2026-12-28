### logs/postP5/eval_m2_sardrop_s0_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [psnr] | -0.2529 | [-0.4713, -0.0815] | [-0.5734, -0.0475] | 0.0002 | 0.0006 | 0.0625 | 17% | -0.51 | **real** |
| eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [ssim] | -0.0071 | [-0.0114, -0.0035] | [-0.0132, -0.0021] | 0.0002 | 0.0006 | 0.0312 | 0% | -0.70 | **real** |
| eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [ssim_composite] | -0.0069 | [-0.0112, -0.0032] | [-0.0132, -0.0017] | 0.0002 | 0.0006 | 0.0625 | 17% | -0.67 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [mIoU] | +0.0102 | [-0.0016, +0.0215] | [-0.0124, +0.0166] | 0.3 | 1 | 0.5 | 67% | -0.35 | **noise** |
| downstream eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Forest] | +0.0017 | [-0.0092, +0.0124] | [-0.0128, +0.0147] | 0.955 | 1 | 0.25 | 33% | -0.71 | **noise** |
| downstream eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Agriculture] | +0.0059 | [-0.0061, +0.0276] | [-0.0069, +0.0497] | 0.532 | 1 | 0.688 | 50% | +0.30 | **noise** |
| downstream eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Urban] | -0.0018 | [-0.0100, +0.0050] | [-0.0070, +0.0015] | 0.675 | 1 | 0.5 | 60% | -0.47 | **noise** |
| downstream eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Bare Land] | +0.0430 | [+0.0008, +0.1019] | [+0.0000, +0.0443] | 0.174 | - | 0.5 | 50% | +0.61 | **insufficient** |
| downstream eval_m2_sardrop_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Water] | +0.0023 | [-0.0146, +0.0107] | [-0.0490, +0.0048] | 0.944 | 1 | 0.375 | 25% | -0.82 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
