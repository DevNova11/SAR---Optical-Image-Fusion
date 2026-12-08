# Bare-land diagnosis (p2): 190212 hidden pixels labelled Bare Land by DW, 25% masks

| spectra | B2 | B3 | B4 | B8 | NDVI | brightness | RMSE vs true |
|---|---|---|---|---|---|---|---|
| true | 0.239 | 0.288 | 0.330 | 0.356 | 0.041 | 0.303 | 0.0000 |
| gaussian | 0.176 | 0.214 | 0.238 | 0.260 | 0.044 | 0.222 | 0.1225 |
| p2_crcdnet_s0 | 0.156 | 0.197 | 0.219 | 0.245 | 0.057 | 0.204 | 0.1301 |
| p2_unet_full_s0 | 0.164 | 0.204 | 0.224 | 0.270 | 0.098 | 0.215 | 0.1248 |

| nearest train centroid (LDA) | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|
| true | 0.00 | 0.00 | 0.40 | 0.60 | 0.00 |
| gaussian | 0.00 | 0.00 | 0.61 | 0.34 | 0.06 |
| p2_crcdnet_s0 | 0.00 | 0.00 | 0.47 | 0.46 | 0.07 |
| p2_unet_full_s0 | 0.00 | 0.01 | 0.66 | 0.29 | 0.04 |

| drift (fill - true) towards class, fraction of Bare->class centroid distance | Forest | Agriculture | Urban | Water |
|---|---|---|---|---|
| gaussian | +0.719 | +0.863 | +1.291 | +0.563 |
| p2_crcdnet_s0 | +0.889 | +1.075 | +1.590 | +0.674 |
| p2_unet_full_s0 | +0.834 | +1.024 | +1.507 | +0.587 |

| trained classifier on these pixels | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|
| true | 0.00 | 0.00 | 0.72 | 0.27 | 0.01 |
| gaussian | 0.00 | 0.00 | 0.53 | 0.19 | 0.28 |
| nofill | 0.09 | 0.11 | 0.26 | 0.16 | 0.38 |
| p2_crcdnet_s0 | 0.00 | 0.02 | 0.44 | 0.26 | 0.28 |
| p2_unet_full_s0 | 0.01 | 0.06 | 0.46 | 0.21 | 0.26 |

| true brightness quartile | gaussian | p2_crcdnet_s0 | p2_unet_full_s0 (mean bias) |
|---|---|---|---|
| 0.000-0.258 | -0.0164 | -0.0299 | -0.0183 |
| 0.258-0.305 | -0.0741 | -0.0877 | -0.0809 |
| 0.305-0.342 | -0.1039 | -0.1184 | -0.1143 |
| 0.342-0.500 | -0.1300 | -0.1593 | -0.1378 |

| AOI | bare px | true brightness | true NDVI | gaussian RMSE | p2_crcdnet_s0 RMSE | p2_unet_full_s0 RMSE |
|---|---|---|---|---|---|---|
| custom_18p6600_81p2000 | 3 | 0.113 | 0.762 | 0.0084 | 0.0095 | 0.0038 |
| dubai_islands_v2 | 188762 | 0.304 | 0.040 | 0.1226 | 0.1302 | 0.1249 |
| nagarjuna_sagar | 1447 | 0.193 | 0.074 | 0.1192 | 0.1123 | 0.1077 |

| SAR mean (VV, VH dB) | Forest | Agriculture | Urban | Bare Land | Water |
|---|---|---|---|---|---|
| train | -9.3, -15.1 | -10.5, -16.9 | -6.0, -14.7 | -10.6, -19.0 | -17.8, -24.4 |
| val_hidden | -9.0, -15.5 | -11.3, -18.4 | -6.2, -14.7 | -11.6, -20.2 | -18.5, -26.2 |
