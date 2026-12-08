### logs/real_clouds/realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val.json vs logs/real_clouds/realcloud_eval_pairs_rc1_p2_crcdnet_s0_val.json (real)
| claim (A vs B) | diff A-B | scene 95% CI | AOI 95% CI | AOI p | AOI p adj | sign-flip p | AOIs improved | d_z | verdict |
|---|---|---|---|---|---|---|---|---|---|
| realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val vs realcloud_eval_pairs_rc1_p2_crcdnet_s0_val [psnr] | +0.3752 | [+0.1198, +0.6723] | [-0.0266, +0.8570] | 0.064 | 0.064 | 0.219 | 67% | +0.53 | **suggestive** |
| realcloud_eval_pairs_rc1_r2_d5_w64_early__l1_ssim__refine_s0_val vs realcloud_eval_pairs_rc1_p2_crcdnet_s0_val [ssim] | +0.0135 | [+0.0060, +0.0208] | [+0.0047, +0.0215] | 0.0028 | 0.0056 | 0.0625 | 83% | +0.71 | **real** |

Rule: see `evaluation/stats.py` (RULE). Scores are agreement with Dynamic World weak labels or reconstruction of synthetic-cloud pixels, not ground truth.
