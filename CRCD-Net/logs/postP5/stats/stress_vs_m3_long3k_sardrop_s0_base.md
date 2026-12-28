### m3_long3k_sardrop_s0 vs stagea_c01 under stress (val, psnr, Holm over 6 claims)

| claim | diff | AOI 95% CI | AOIs | AOI p (Holm) | verdict |
|---|---|---|---|---|---|
| m3_long3k_sardrop_s0 fill vs Gaussian fill @ baseline [psnr] | +0.841 | [+0.465, +1.467] | 6 | 0.0012 | **real** |
| stagea_c01 fill vs Gaussian fill @ baseline [psnr] | +0.668 | [+0.323, +1.231] | 6 | 0.0012 | **real** |
| m3_long3k_sardrop_s0 fill vs stagea_c01 fill @ baseline [psnr] | +0.174 | [+0.058, +0.308] | 6 | 0.0016 | **real** |
| m3_long3k_sardrop_s0 fill vs Gaussian fill @ sar_missing_current [psnr] | +0.286 | [+0.125, +0.455] | 6 | 0.0012 | **real** |
| stagea_c01 fill vs Gaussian fill @ sar_missing_current [psnr] | -0.152 | [-0.588, +0.209] | 6 | 0.503 | **noise** |
| m3_long3k_sardrop_s0 fill vs stagea_c01 fill @ sar_missing_current [psnr] | +0.437 | [+0.176, +0.809] | 6 | 0.0012 | **real** |

Post hoc. Reconstruction of synthetic-cloud pixels on val, not ground truth.
