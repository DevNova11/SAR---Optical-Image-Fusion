# Stage C results (change detection vs Dynamic World change; weak labels, not ground truth)
Protocol P2: calibrated thresholds and change heads chosen on the selection slice; val scored once.

### change_benchmark_c01_p2_saropt_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | argmax | 0.046 / 0.032 (×6.140) | 0.121 / 0.101 (×4.094) | 0.110 / 0.077 (×9.394) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c01_p2_saropt | calibrated | 0.050 / 0.035 (×6.433) | 0.108 / 0.085 (×4.035) | 0.114 / 0.071 (×7.010) |
| gaussian | trained:c01_p2_saropt | argmax | 0.039 / 0.025 (×6.672) | 0.113 / 0.091 (×4.353) | 0.092 / 0.062 (×11.485) |
| gaussian | trained:c01_p2_saropt | calibrated | 0.042 / 0.028 (×7.503) | 0.094 / 0.069 (×3.365) | 0.094 / 0.046 (×6.849) |
| nofill | trained:c01_p2_saropt | argmax | 0.081 / 0.073 (×5.187) | 0.101 / 0.074 (×4.334) | 0.093 / 0.059 (×9.817) |
| nofill | trained:c01_p2_saropt | calibrated | 0.084 / 0.073 (×5.097) | 0.091 / 0.065 (×3.471) | 0.098 / 0.047 (×6.258) |
| true | trained:c01_p2_saropt | argmax | 0.111 / 0.111 (×2.204) | 0.180 / 0.203 (×2.317) | 0.406 / 0.502 (×2.750) |
| true | trained:c01_p2_saropt | calibrated | 0.136 / 0.125 (×0.736) | 0.179 / 0.208 (×0.837) | 0.479 / 0.564 (×1.969) |

### change_benchmark_c04_p2_temporal_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | argmax | 0.038 / 0.027 (×3.786) | 0.120 / 0.104 (×3.156) | 0.128 / 0.095 (×4.497) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c04_p2_temporal | calibrated | 0.049 / 0.040 (×6.663) | 0.117 / 0.091 (×6.182) | 0.124 / 0.086 (×4.724) |
| gaussian | trained:c04_p2_temporal | argmax | 0.041 / 0.030 (×3.631) | 0.124 / 0.109 (×2.943) | 0.111 / 0.071 (×4.362) |
| gaussian | trained:c04_p2_temporal | calibrated | 0.052 / 0.044 (×6.917) | 0.121 / 0.096 (×6.123) | 0.108 / 0.064 (×4.399) |
| nofill | trained:c04_p2_temporal | argmax | 0.089 / 0.095 (×2.237) | 0.122 / 0.100 (×2.495) | 0.152 / 0.108 (×2.843) |
| nofill | trained:c04_p2_temporal | calibrated | 0.148 / 0.165 (×2.427) | 0.129 / 0.101 (×4.611) | 0.151 / 0.100 (×4.042) |
| true | trained:c04_p2_temporal | argmax | 0.074 / 0.073 (×1.849) | 0.155 / 0.161 (×1.958) | 0.373 / 0.479 (×1.908) |
| true | trained:c04_p2_temporal | calibrated | 0.091 / 0.082 (×0.955) | 0.186 / 0.201 (×2.681) | 0.400 / 0.494 (×2.308) |

### change_benchmark_c05_p2_storyholdout_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | argmax | 0.039 / 0.025 (×6.309) | 0.104 / 0.084 (×4.553) | 0.114 / 0.079 (×8.553) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c05_p2_storyholdout | calibrated | 0.041 / 0.027 (×6.591) | 0.094 / 0.070 (×8.090) | 0.117 / 0.067 (×5.910) |
| gaussian | trained:c05_p2_storyholdout | argmax | 0.036 / 0.022 (×6.516) | 0.103 / 0.082 (×4.441) | 0.096 / 0.061 (×9.252) |
| gaussian | trained:c05_p2_storyholdout | calibrated | 0.038 / 0.024 (×6.692) | 0.091 / 0.067 (×6.827) | 0.104 / 0.050 (×5.172) |
| nofill | trained:c05_p2_storyholdout | argmax | 0.082 / 0.077 (×6.273) | 0.084 / 0.062 (×5.281) | 0.081 / 0.052 (×12.057) |
| nofill | trained:c05_p2_storyholdout | calibrated | 0.087 / 0.080 (×5.871) | 0.082 / 0.057 (×7.513) | 0.086 / 0.049 (×8.499) |
| true | trained:c05_p2_storyholdout | argmax | 0.101 / 0.096 (×2.301) | 0.160 / 0.175 (×2.238) | 0.411 / 0.500 (×2.645) |
| true | trained:c05_p2_storyholdout | calibrated | 0.117 / 0.103 (×0.763) | 0.165 / 0.175 (×2.846) | 0.523 / 0.612 (×1.614) |

### change_benchmark_c07_p2_stack2_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | argmax | 0.059 / 0.047 (×1.303) | 0.099 / 0.099 (×1.071) | 0.099 / 0.070 (×3.118) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c07_p2_stack2 | calibrated | 0.078 / 0.065 (×3.036) | 0.131 / 0.126 (×1.436) | 0.082 / 0.062 (×11.560) |
| gaussian | trained:c07_p2_stack2 | argmax | 0.061 / 0.050 (×1.277) | 0.093 / 0.086 (×1.095) | 0.097 / 0.067 (×3.034) |
| gaussian | trained:c07_p2_stack2 | calibrated | 0.079 / 0.066 (×2.580) | 0.118 / 0.104 (×1.359) | 0.080 / 0.058 (×11.436) |
| nofill | trained:c07_p2_stack2 | argmax | 0.058 / 0.043 (×1.002) | 0.095 / 0.092 (×1.079) | 0.111 / 0.083 (×2.629) |
| nofill | trained:c07_p2_stack2 | calibrated | 0.078 / 0.064 (×1.813) | 0.108 / 0.095 (×0.957) | 0.091 / 0.068 (×8.093) |
| true | trained:c07_p2_stack2 | argmax | 0.082 / 0.078 (×0.739) | 0.113 / 0.127 (×0.912) | 0.161 / 0.164 (×1.784) |
| true | trained:c07_p2_stack2 | calibrated | 0.110 / 0.107 (×0.932) | 0.162 / 0.194 (×0.936) | 0.134 / 0.145 (×6.404) |

### change_benchmark_c08_p2_ftgauss_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | argmax | 0.064 / 0.056 (×4.890) | 0.127 / 0.113 (×3.959) | 0.107 / 0.082 (×9.226) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c08_p2_ftgauss | calibrated | 0.064 / 0.050 (×4.016) | 0.119 / 0.095 (×3.365) | 0.115 / 0.077 (×6.735) |
| gaussian | trained:c08_p2_ftgauss | argmax | 0.057 / 0.047 (×4.884) | 0.127 / 0.111 (×3.901) | 0.097 / 0.070 (×9.689) |
| gaussian | trained:c08_p2_ftgauss | calibrated | 0.062 / 0.046 (×3.985) | 0.117 / 0.092 (×2.813) | 0.099 / 0.058 (×6.527) |
| nofill | trained:c08_p2_ftgauss | argmax | 0.063 / 0.056 (×6.254) | 0.098 / 0.073 (×5.068) | 0.085 / 0.060 (×11.132) |
| nofill | trained:c08_p2_ftgauss | calibrated | 0.068 / 0.058 (×5.683) | 0.091 / 0.065 (×4.193) | 0.093 / 0.058 (×7.818) |
| true | trained:c08_p2_ftgauss | argmax | 0.094 / 0.099 (×2.982) | 0.167 / 0.186 (×2.767) | 0.291 / 0.362 (×3.869) |
| true | trained:c08_p2_ftgauss | calibrated | 0.127 / 0.124 (×1.254) | 0.182 / 0.203 (×0.958) | 0.355 / 0.428 (×2.895) |

### change_benchmark_c09_p2_ftfusion_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | argmax | 0.063 / 0.055 (×4.833) | 0.129 / 0.113 (×3.928) | 0.110 / 0.081 (×8.907) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:c09_p2_ftfusion | calibrated | 0.064 / 0.050 (×4.277) | 0.119 / 0.095 (×5.176) | 0.119 / 0.075 (×5.692) |
| gaussian | trained:c09_p2_ftfusion | argmax | 0.056 / 0.046 (×4.962) | 0.126 / 0.109 (×3.995) | 0.088 / 0.059 (×9.746) |
| gaussian | trained:c09_p2_ftfusion | calibrated | 0.060 / 0.045 (×4.375) | 0.118 / 0.091 (×3.508) | 0.094 / 0.047 (×5.664) |
| nofill | trained:c09_p2_ftfusion | argmax | 0.063 / 0.058 (×6.306) | 0.097 / 0.069 (×5.122) | 0.085 / 0.058 (×10.964) |
| nofill | trained:c09_p2_ftfusion | calibrated | 0.068 / 0.059 (×6.309) | 0.091 / 0.063 (×4.243) | 0.091 / 0.055 (×7.382) |
| true | trained:c09_p2_ftfusion | argmax | 0.091 / 0.095 (×2.973) | 0.167 / 0.182 (×2.803) | 0.305 / 0.373 (×3.903) |
| true | trained:c09_p2_ftfusion | calibrated | 0.119 / 0.115 (×1.252) | 0.181 / 0.196 (×1.141) | 0.367 / 0.444 (×3.091) |

### change_benchmark_cc01_p2_saropt_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | argmax | 0.033 / 0.021 (×9.253) | 0.114 / 0.086 (×7.480) | 0.055 / 0.042 (×15.907) |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc01_p2_saropt | calibrated | 0.035 / 0.020 (×4.686) | 0.113 / 0.080 (×2.033) | 0.093 / 0.052 (×5.670) |
| gaussian | head:cc01_p2_saropt | argmax | 0.032 / 0.019 (×9.356) | 0.117 / 0.089 (×7.270) | 0.043 / 0.027 (×17.418) |
| gaussian | head:cc01_p2_saropt | calibrated | 0.037 / 0.019 (×3.366) | 0.120 / 0.085 (×1.963) | 0.076 / 0.032 (×5.883) |
| nofill | head:cc01_p2_saropt | argmax | 0.092 / 0.096 (×5.235) | 0.151 / 0.134 (×4.862) | 0.056 / 0.045 (×16.518) |
| nofill | head:cc01_p2_saropt | calibrated | 0.099 / 0.071 (×1.082) | 0.168 / 0.149 (×1.174) | 0.105 / 0.059 (×4.441) |
| true | head:cc01_p2_saropt | argmax | 0.084 / 0.087 (×5.153) | 0.192 / 0.216 (×4.660) | 0.079 / 0.072 (×10.364) |
| true | head:cc01_p2_saropt | calibrated | 0.145 / 0.131 (×0.471) | 0.208 / 0.228 (×0.872) | 0.249 / 0.180 (×1.052) |

### change_benchmark_cc05_p2_storyholdout_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | argmax | 0.038 / 0.029 (×8.711) | 0.097 / 0.071 (×8.600) | 0.032 / 0.022 (×24.735) |
| fusion:r2_d5_w64_early__l1_ssim__refine | head:cc05_p2_storyholdout | calibrated | 0.038 / 0.026 (×5.031) | 0.090 / 0.056 (×1.888) | 0.094 / 0.041 (×2.184) |
| gaussian | head:cc05_p2_storyholdout | argmax | 0.035 / 0.024 (×8.514) | 0.101 / 0.075 (×8.070) | 0.024 / 0.014 (×24.331) |
| gaussian | head:cc05_p2_storyholdout | calibrated | 0.037 / 0.023 (×4.169) | 0.099 / 0.062 (×1.430) | 0.092 / 0.035 (×2.488) |
| nofill | head:cc05_p2_storyholdout | argmax | 0.067 / 0.059 (×5.188) | 0.130 / 0.120 (×6.051) | 0.034 / 0.029 (×26.809) |
| nofill | head:cc05_p2_storyholdout | calibrated | 0.060 / 0.039 (×2.043) | 0.114 / 0.074 (×0.978) | 0.090 / 0.039 (×2.629) |
| true | head:cc05_p2_storyholdout | argmax | 0.086 / 0.087 (×5.232) | 0.157 / 0.177 (×6.387) | 0.061 / 0.047 (×19.757) |
| true | head:cc05_p2_storyholdout | calibrated | 0.101 / 0.092 (×1.831) | 0.171 / 0.182 (×0.861) | 0.220 / 0.112 (×0.370) |

### change_benchmark_shipped_val.json (headline_25|both|all; 24 pairs, 6 AOIs)
| pipeline | mode | urban_gain F1 whole / hidden (area ratio) | forest_loss F1 whole / hidden (area ratio) | water_change F1 whole / hidden (area ratio) |
|---|---|---|---|---|
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | argmax | 0.030 / 0.025 (×4.417) | 0.093 / 0.062 (×2.254) | 0.044 / 0.032 (×9.082) |
| fusion:r2_d5_w64_early__l1_ssim__refine | rule | calibrated | 0.038 / 0.028 (×1.848) | 0.106 / 0.067 (×1.036) | 0.035 / 0.024 (×15.246) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | argmax | 0.061 / 0.040 (×5.436) | 0.139 / 0.108 (×4.399) | 0.119 / 0.079 (×8.880) |
| fusion:r2_d5_w64_early__l1_ssim__refine | trained:classifier_dw | calibrated | 0.065 / 0.043 (×5.290) | 0.104 / 0.077 (×2.801) | 0.112 / 0.075 (×9.674) |
| gaussian | rule | argmax | 0.028 / 0.021 (×4.595) | 0.093 / 0.062 (×2.283) | 0.025 / 0.013 (×13.886) |
| gaussian | rule | calibrated | 0.036 / 0.025 (×2.153) | 0.099 / 0.060 (×1.117) | 0.027 / 0.016 (×16.577) |
| gaussian | trained:classifier_dw | argmax | 0.057 / 0.036 (×5.786) | 0.146 / 0.117 (×4.290) | 0.122 / 0.080 (×8.333) |
| gaussian | trained:classifier_dw | calibrated | 0.062 / 0.042 (×5.615) | 0.102 / 0.075 (×2.244) | 0.141 / 0.048 (×2.793) |
| nofill | trained:classifier_dw | argmax | 0.123 / 0.111 (×4.130) | 0.136 / 0.103 (×4.456) | 0.062 / 0.034 (×15.110) |
| nofill | trained:classifier_dw | calibrated | 0.132 / 0.115 (×3.529) | 0.095 / 0.063 (×3.307) | 0.060 / 0.032 (×16.012) |
| true | rule | argmax | 0.038 / 0.037 (×3.855) | 0.137 / 0.148 (×1.808) | 0.150 / 0.207 (×5.399) |
| true | rule | calibrated | 0.045 / 0.040 (×2.647) | 0.172 / 0.190 (×0.628) | 0.156 / 0.209 (×4.952) |
| true | trained:classifier_dw | argmax | 0.152 / 0.135 (×1.524) | 0.217 / 0.234 (×2.540) | 0.571 / 0.743 (×1.898) |
| true | trained:classifier_dw | calibrated | 0.156 / 0.128 (×0.359) | 0.195 / 0.215 (×0.929) | 0.560 / 0.722 (×2.003) |

## Known stories (true optical rows; full tables in logs/change_stories_*.md)
| file | story | model | DW Δ | argmax Δ (ratio) | soft Δ (ratio) | DW gross | argmax gross | calibrated gross |
|---|---|---|---|---|---|---|---|---|
| change_stories_c01_p2_saropt.json | dubai_islands_v2 | trained:c01_p2_saropt_s0 | +0.001 | -0.006 (-5.55) | -0.000 (-0.43) | 0.002 | 0.061 | 0.033 |
| change_stories_c01_p2_saropt.json | dubai_islands_v2 | trained:c01_p2_saropt_s1 | +0.001 | -0.004 (-3.70) | -0.003 (-3.18) | 0.002 | 0.038 | 0.025 |
| change_stories_c01_p2_saropt.json | dubai_islands_v2 | trained:c01_p2_saropt_s2 | +0.001 | -0.013 (-12.46) | -0.014 (-13.65) | 0.002 | 0.025 | 0.007 |
| change_stories_c04_p2_temporal.json | dubai_islands_v2 | trained:c04_p2_temporal_s0 | +0.001 | -0.020 (-19.28) | -0.005 (-5.19) | 0.002 | 0.035 | 0.015 |
| change_stories_c04_p2_temporal.json | dubai_islands_v2 | trained:c04_p2_temporal_s1 | +0.001 | +0.000 (0.03) | +0.006 (5.41) | 0.002 | 0.031 | 0.028 |
| change_stories_c04_p2_temporal.json | dubai_islands_v2 | trained:c04_p2_temporal_s2 | +0.001 | +0.010 (9.56) | +0.005 (4.78) | 0.002 | 0.041 | 0.031 |
| change_stories_c05_p2_storyholdout.json | bengaluru_sarjapur | trained:c05_p2_storyholdout_s0 | +0.025 | +0.059 (2.41) | +0.087 (3.56) | 0.027 | 0.062 | 0.041 |
| change_stories_c05_p2_storyholdout.json | bengaluru_sarjapur | trained:c05_p2_storyholdout_s1 | +0.025 | +0.057 (2.31) | +0.082 (3.34) | 0.027 | 0.059 | 0.026 |
| change_stories_c05_p2_storyholdout.json | bengaluru_sarjapur | trained:c05_p2_storyholdout_s2 | +0.025 | +0.056 (2.28) | +0.079 (3.21) | 0.027 | 0.060 | 0.036 |
| change_stories_c05_p2_storyholdout.json | chimakurthy_quarry | trained:c05_p2_storyholdout_s0 | -0.150 | -0.046 (0.31) | -0.054 (0.36) | 0.234 | 0.184 | 0.322 |
| change_stories_c05_p2_storyholdout.json | chimakurthy_quarry | trained:c05_p2_storyholdout_s1 | -0.150 | -0.200 (1.33) | -0.097 (0.65) | 0.234 | 0.279 | 0.305 |
| change_stories_c05_p2_storyholdout.json | chimakurthy_quarry | trained:c05_p2_storyholdout_s2 | -0.150 | -0.038 (0.25) | -0.005 (0.03) | 0.234 | 0.162 | 0.112 |
| change_stories_c05_p2_storyholdout.json | dubai_islands_v2 | trained:c05_p2_storyholdout_s0 | +0.001 | -0.005 (-4.71) | -0.002 (-2.26) | 0.002 | 0.041 | 0.019 |
| change_stories_c05_p2_storyholdout.json | dubai_islands_v2 | trained:c05_p2_storyholdout_s1 | +0.001 | +0.015 (14.52) | +0.011 (10.23) | 0.002 | 0.067 | 0.019 |
| change_stories_c05_p2_storyholdout.json | dubai_islands_v2 | trained:c05_p2_storyholdout_s2 | +0.001 | -0.034 (-32.49) | -0.028 (-27.06) | 0.002 | 0.047 | 0.026 |
| change_stories_c07_p2_stack2.json | dubai_islands_v2 | trained:c07_p2_stack2_s0 | +0.001 | +0.006 (6.01) | +0.006 (5.38) | 0.002 | 0.011 | 0.017 |
| change_stories_c07_p2_stack2.json | dubai_islands_v2 | trained:c07_p2_stack2_s1 | +0.001 | +0.001 (1.19) | -0.001 (-1.17) | 0.002 | 0.013 | 0.017 |
| change_stories_c07_p2_stack2.json | dubai_islands_v2 | trained:c07_p2_stack2_s2 | +0.001 | +0.001 (1.44) | +0.000 (0.32) | 0.002 | 0.007 | 0.013 |
| change_stories_c08_p2_ftgauss.json | dubai_islands_v2 | trained:c08_p2_ftgauss_s0 | +0.001 | -0.033 (-31.91) | -0.027 (-25.55) | 0.002 | 0.044 | 0.035 |
| change_stories_c08_p2_ftgauss.json | dubai_islands_v2 | trained:c08_p2_ftgauss_s1 | +0.001 | -0.009 (-8.69) | -0.006 (-5.76) | 0.002 | 0.045 | 0.026 |
| change_stories_c08_p2_ftgauss.json | dubai_islands_v2 | trained:c08_p2_ftgauss_s2 | +0.001 | -0.002 (-1.58) | +0.001 (0.55) | 0.002 | 0.033 | 0.028 |
| change_stories_c09_p2_ftfusion.json | dubai_islands_v2 | trained:c09_p2_ftfusion_s0 | +0.001 | -0.033 (-31.65) | -0.029 (-28.10) | 0.002 | 0.044 | 0.034 |
| change_stories_c09_p2_ftfusion.json | dubai_islands_v2 | trained:c09_p2_ftfusion_s1 | +0.001 | -0.007 (-7.18) | -0.006 (-5.98) | 0.002 | 0.039 | 0.026 |
| change_stories_c09_p2_ftfusion.json | dubai_islands_v2 | trained:c09_p2_ftfusion_s2 | +0.001 | -0.009 (-9.08) | -0.007 (-6.64) | 0.002 | 0.035 | 0.031 |
| change_stories_cc01_p2_saropt.json | dubai_islands_v2 | head:cc01_p2_saropt_s0 | +0.001 | - (-) | - (-) | 0.002 | 0.208 | 0.004 |
| change_stories_cc01_p2_saropt.json | dubai_islands_v2 | head:cc01_p2_saropt_s1 | +0.001 | - (-) | - (-) | 0.002 | 0.011 | 0.000 |
| change_stories_cc01_p2_saropt.json | dubai_islands_v2 | head:cc01_p2_saropt_s2 | +0.001 | - (-) | - (-) | 0.002 | 0.065 | 0.004 |
| change_stories_cc05_p2_storyholdout.json | bengaluru_sarjapur | head:cc05_p2_storyholdout_s0 | +0.025 | - (-) | - (-) | 0.027 | 0.054 | 0.017 |
| change_stories_cc05_p2_storyholdout.json | bengaluru_sarjapur | head:cc05_p2_storyholdout_s1 | +0.025 | - (-) | - (-) | 0.027 | 0.113 | 0.015 |
| change_stories_cc05_p2_storyholdout.json | bengaluru_sarjapur | head:cc05_p2_storyholdout_s2 | +0.025 | - (-) | - (-) | 0.027 | 0.098 | 0.022 |
| change_stories_cc05_p2_storyholdout.json | chimakurthy_quarry | head:cc05_p2_storyholdout_s0 | -0.150 | - (-) | - (-) | 0.234 | 0.282 | 0.102 |
| change_stories_cc05_p2_storyholdout.json | chimakurthy_quarry | head:cc05_p2_storyholdout_s1 | -0.150 | - (-) | - (-) | 0.234 | 0.585 | 0.099 |
| change_stories_cc05_p2_storyholdout.json | chimakurthy_quarry | head:cc05_p2_storyholdout_s2 | -0.150 | - (-) | - (-) | 0.234 | 0.356 | 0.038 |
| change_stories_cc05_p2_storyholdout.json | dubai_islands_v2 | head:cc05_p2_storyholdout_s0 | +0.001 | - (-) | - (-) | 0.002 | 0.004 | 0.001 |
| change_stories_cc05_p2_storyholdout.json | dubai_islands_v2 | head:cc05_p2_storyholdout_s1 | +0.001 | - (-) | - (-) | 0.002 | 0.359 | 0.158 |
| change_stories_cc05_p2_storyholdout.json | dubai_islands_v2 | head:cc05_p2_storyholdout_s2 | +0.001 | - (-) | - (-) | 0.002 | 0.008 | 0.003 |
| change_stories_shipped.json | bengaluru_sarjapur | rule | +0.025 | +0.144 (5.88) | +0.113 (4.62) | 0.027 | 0.155 | 0.222 |
| change_stories_shipped.json | chimakurthy_quarry | rule | -0.150 | -0.028 (0.19) | -0.020 (0.13) | 0.234 | 0.168 | 0.117 |
| change_stories_shipped.json | dubai_islands_v2 | trained:classifier_dw | +0.001 | -0.001 (-1.34) | -0.001 (-1.05) | 0.002 | 0.016 | 0.007 |
| change_stories_shipped.json | dubai_islands_v2 | rule | +0.001 | -0.002 (-1.48) | -0.006 (-5.68) | 0.002 | 0.026 | 0.034 |

## Change heads on val (post hoc, once; F1 at the slice thresholds vs the base's argmax change)
| head | condition | urban_gain | forest_loss | water_change |
|---|---|---|---|---|
| cc01_p2_saropt_s0 | clean | 0.137 (base 0.100) | 0.176 (base 0.163) | 0.302 (base 0.308) |
| cc01_p2_saropt_s0 | cloudy | 0.062 (base 0.069) | 0.175 (base 0.110) | 0.109 (base 0.088) |
| cc01_p2_saropt_s1 | clean | 0.150 (base 0.103) | 0.266 (base 0.193) | 0.239 (base 0.411) |
| cc01_p2_saropt_s1 | cloudy | 0.152 (base 0.083) | 0.180 (base 0.096) | 0.109 (base 0.090) |
| cc01_p2_saropt_s2 | clean | 0.149 (base 0.130) | 0.207 (base 0.183) | 0.246 (base 0.500) |
| cc01_p2_saropt_s2 | cloudy | 0.069 (base 0.090) | 0.147 (base 0.098) | 0.104 (base 0.101) |
| cc05_p2_storyholdout_s0 | clean | 0.132 (base 0.097) | 0.175 (base 0.159) | 0.202 (base 0.425) |
| cc05_p2_storyholdout_s0 | cloudy | 0.084 (base 0.073) | 0.112 (base 0.101) | 0.089 (base 0.053) |
| cc05_p2_storyholdout_s1 | clean | 0.048 (base 0.098) | 0.156 (base 0.167) | 0.202 (base 0.341) |
| cc05_p2_storyholdout_s1 | cloudy | 0.038 (base 0.085) | 0.121 (base 0.083) | 0.084 (base 0.086) |
| cc05_p2_storyholdout_s2 | clean | 0.133 (base 0.107) | 0.189 (base 0.155) | 0.251 (base 0.468) |
| cc05_p2_storyholdout_s2 | cloudy | 0.043 (base 0.086) | 0.115 (base 0.069) | 0.083 (base 0.104) |
