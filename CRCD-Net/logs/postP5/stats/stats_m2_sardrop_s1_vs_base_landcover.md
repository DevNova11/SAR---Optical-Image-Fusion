### logs/postP5/eval_m2_sardrop_s1_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s1_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [psnr] | -0.1679 | [-0.2883, -0.0649] | [-0.3436, -0.0537] | 0.0002 | 0.0006 | 0.0312 | 0% | -0.59 | **real** |
| eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [ssim] | -0.0027 | [-0.0046, -0.0010] | [-0.0055, -0.0002] | 0.0286 | 0.0572 | 0.0938 | 17% | -0.59 | **suggestive** |
| eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [ssim_composite] | -0.0025 | [-0.0044, -0.0008] | [-0.0054, +0.0000] | 0.0508 | 0.0572 | 0.219 | 33% | -0.55 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [mIoU] | +0.0276 | [-0.0082, +0.0837] | [-0.0188, +0.0325] | 0.683 | 1 | 0.844 | 17% | -0.12 | **noise** |
| downstream eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Forest] | -0.0069 | [-0.0131, +0.0009] | [-0.0120, +0.0007] | 0.102 | 0.407 | 0.375 | 33% | -0.51 | **noise** |
| downstream eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Agriculture] | -0.0052 | [-0.0167, +0.0064] | [-0.0098, +0.0010] | 0.29 | 0.869 | 0.312 | 17% | -0.48 | **noise** |
| downstream eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Urban] | -0.0145 | [-0.0278, -0.0041] | [-0.0385, -0.0011] | 0.0254 | 0.127 | 0.125 | 20% | -1.09 | **suggestive** |
| downstream eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Bare Land] | +0.1333 | [+0.0179, +0.3861] | [+0.0000, +0.1349] | 0.683 | - | 1 | 20% | +0.45 | **insufficient** |
| downstream eval_m2_sardrop_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Water] | +0.0311 | [-0.0311, +0.0889] | [-0.0487, +0.0370] | 0.51 | 1 | 0.5 | 50% | -0.39 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
