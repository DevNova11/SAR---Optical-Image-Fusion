### logs/postP5/eval_m1_long3k_s1_val.json vs logs/eval_r2_d5_w64_early__l1_ssim__refine_s1_val.json (headline_25)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [psnr] | +0.0515 | [-0.1299, +0.2575] | [-0.1772, +0.3907] | 0.752 | 0.752 | 1 | 17% | +0.11 | **noise** |
| eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [ssim] | +0.0111 | [+0.0047, +0.0184] | [+0.0013, +0.0221] | 0.0224 | 0.0672 | 0.0938 | 83% | +0.64 | **suggestive** |
| eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [ssim_composite] | +0.0108 | [+0.0044, +0.0183] | [+0.0012, +0.0219] | 0.0224 | 0.0672 | 0.0938 | 83% | +0.62 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.

### land cover on each fill, classifier semantics/weights/exp/c01_p2_saropt_s0.pt (headline_25); agreement with Dynamic World, not ground truth
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| downstream eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [mIoU] | -0.0019 | [-0.0162, +0.0108] | [-0.0070, +0.0131] | 0.796 | 1 | 0.438 | 67% | +0.35 | **noise** |
| downstream eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Forest] | +0.0217 | [+0.0043, +0.0462] | [-0.0031, +0.0691] | 0.145 | 0.579 | 0.188 | 67% | +0.76 | **suggestive** |
| downstream eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Agriculture] | +0.0011 | [-0.0049, +0.0097] | [-0.0033, +0.0125] | 0.528 | 1 | 0.0625 | 83% | +1.18 | **noise** |
| downstream eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Urban] | -0.0033 | [-0.0130, +0.0061] | [-0.0169, +0.0087] | 0.529 | 1 | 0.5 | 40% | -0.33 | **noise** |
| downstream eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Bare Land] | -0.0320 | [-0.0799, +0.0107] | [-0.0331, +0.0034] | 0.681 | - | 1 | 25% | -0.43 | **insufficient** |
| downstream eval_m1_long3k_s1_val vs eval_r2_d5_w64_early__l1_ssim__refine_s1_val [IoU Water] | +0.0028 | [-0.0170, +0.0232] | [+0.0015, +0.0234] | 0.0341 | 0.17 | 1 | 75% | -0.14 | **suggestive** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
