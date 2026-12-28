### m2_sardrop_s0 vs stagea_c01 under stress (val, psnr, Holm over 6 claims)

| claim | diff | AOI 95% CI | AOIs | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| m2_sardrop_s0 fill vs Gaussian fill @ baseline [psnr] | +0.415 | [+0.263, +0.660] | 6 | 0.0012 | **real** |
| stagea_c01 fill vs Gaussian fill @ baseline [psnr] | +0.668 | [+0.323, +1.231] | 6 | 0.0012 | **real** |
| m2_sardrop_s0 fill vs stagea_c01 fill @ baseline [psnr] | -0.253 | [-0.573, -0.047] | 6 | 0.0012 | **real** |
| m2_sardrop_s0 fill vs Gaussian fill @ sar_missing_current [psnr] | +0.144 | [+0.043, +0.268] | 6 | 0.0012 | **real** |
| stagea_c01 fill vs Gaussian fill @ sar_missing_current [psnr] | -0.152 | [-0.588, +0.209] | 6 | 0.503 | **noise** |
| m2_sardrop_s0 fill vs stagea_c01 fill @ sar_missing_current [psnr] | +0.295 | [-0.051, +0.733] | 6 | 0.209 | **suggestive** |

Post hoc. Reconstruction of synthetic-cloud pixels on val, not ground truth.
