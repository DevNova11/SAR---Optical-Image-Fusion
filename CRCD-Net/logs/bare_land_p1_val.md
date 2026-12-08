# Bare-land diagnosis (p1): 190212 hidden pixels labelled Bare Land by DW, 25% masks

| spectra | B2 | B3 | B4 | B8 | NDVI | brightness | RMSE vs true |
|---|---|---|---|---|---|---|---|
| true | 0.239 | 0.288 | 0.330 | 0.356 | 0.041 | 0.303 | 0.0000 |
| gaussian | 0.176 | 0.214 | 0.238 | 0.260 | 0.044 | 0.222 | 0.1225 |
| e01_crcdnet_v2 | 0.149 | 0.189 | 0.213 | 0.241 | 0.053 | 0.198 | 0.1392 |
| e02_unet_d4 | 0.161 | 0.198 | 0.221 | 0.249 | 0.060 | 0.207 | 0.1249 |

| nearest train centroid (LDA) | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|
| true | 0.00 | 0.00 | 0.40 | 0.60 | 0.00 |
| gaussian | 0.00 | 0.00 | 0.61 | 0.34 | 0.06 |
| e01_crcdnet_v2 | 0.00 | 0.00 | 0.26 | 0.40 | 0.34 |
| e02_unet_d4 | 0.00 | 0.01 | 0.63 | 0.33 | 0.04 |

| drift (fill - true) towards class, fraction of Bare->class centroid distance | Forest | Agriculture | Urban | Water |
|---|---|---|---|---|
| gaussian | +0.719 | +0.863 | +1.291 | +0.563 |
| e01_crcdnet_v2 | +0.948 | +1.149 | +1.693 | +0.710 |
| e02_unet_d4 | +0.865 | +1.046 | +1.551 | +0.655 |

| trained classifier on these pixels | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|
| true | 0.00 | 0.00 | 0.37 | 0.63 | 0.00 |
| gaussian | 0.00 | 0.00 | 0.25 | 0.56 | 0.18 |
| nofill | 0.14 | 0.07 | 0.21 | 0.44 | 0.13 |
| e01_crcdnet_v2 | 0.00 | 0.02 | 0.26 | 0.36 | 0.36 |
| e02_unet_d4 | 0.01 | 0.05 | 0.27 | 0.45 | 0.23 |

| true brightness quartile | gaussian | e01_crcdnet_v2 | e02_unet_d4 (mean bias) |
|---|---|---|---|
| 0.000-0.258 | -0.0164 | -0.0336 | -0.0241 |
| 0.258-0.305 | -0.0741 | -0.0952 | -0.0864 |
| 0.305-0.342 | -0.1039 | -0.1281 | -0.1209 |
| 0.342-0.500 | -0.1300 | -0.1624 | -0.1519 |

| AOI | bare px | true brightness | true NDVI | gaussian RMSE | e01_crcdnet_v2 RMSE | e02_unet_d4 RMSE |
|---|---|---|---|---|---|---|
| custom_18p6600_81p2000 | 3 | 0.113 | 0.762 | 0.0084 | 0.0065 | 0.0066 |
| dubai_islands_v2 | 188762 | 0.304 | 0.040 | 0.1226 | 0.1395 | 0.1250 |
| nagarjuna_sagar | 1447 | 0.193 | 0.074 | 0.1192 | 0.1071 | 0.1044 |

| SAR mean (VV, VH dB) | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|
| train | -9.3, -15.1 | -10.5, -16.9 | -6.0, -14.7 | -10.6, -19.0 | -17.8, -24.4 |
| val_hidden | -9.0, -15.5 | -11.3, -18.4 | -6.2, -14.7 | -11.6, -20.2 | -18.5, -26.2 |
