### logs/postP5/eval_m1_long3k_s0_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s0_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [psnr] | +0.1321 | [+0.0300, +0.2235] | [+0.0450, +0.2326] | 0.0002 | 0.0006 | 0.0312 | 100% | +0.53 | **real** |
| eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [ssim] | +0.0022 | [-0.0002, +0.0046] | [-0.0004, +0.0049] | 0.0996 | 0.199 | 0.188 | 67% | +0.36 | **noise** |
| eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [ssim_composite] | +0.0016 | [-0.0006, +0.0038] | [-0.0007, +0.0038] | 0.166 | 0.199 | 0.188 | 67% | +0.30 | **noise** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [mIoU] | +0.0094 | [-0.0014, +0.0193] | [-0.0052, +0.0145] | 0.221 | 0.662 | 1 | 33% | +0.08 | **noise** |
| downstream eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Forest] | -0.0083 | [-0.0284, +0.0074] | [-0.0388, +0.0078] | 0.259 | 0.662 | 0.188 | 17% | -0.56 | **noise** |
| downstream eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Agriculture] | +0.0059 | [-0.0066, +0.0181] | [-0.0183, +0.0273] | 0.341 | 0.662 | 0.188 | 67% | +0.55 | **noise** |
| downstream eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Urban] | +0.0114 | [+0.0035, +0.0177] | [+0.0005, +0.0175] | 0.0438 | 0.175 | 0.125 | 80% | +1.12 | **suggestive** |
| downstream eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Bare Land] | +0.0294 | [-0.0166, +0.0647] | [+0.0000, +0.0301] | 0.683 | - | 1 | 20% | +0.45 | **insufficient** |
| downstream eval_m1_long3k_s0_val vs eval_r2_d5_w64_early__l1_ssim__refine_s0_val [IoU Water] | +0.0086 | [-0.0038, +0.0195] | [+0.0054, +0.0318] | 0.0301 | 0.15 | 1 | 75% | +0.01 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
