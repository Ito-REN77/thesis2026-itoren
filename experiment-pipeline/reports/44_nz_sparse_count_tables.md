# 44 の数（experiments/explore_tools/tally43.py 44 が作る）

論文の値（m64_R0.2_rect、GPU 版）。膨らみは同じ長さだけ外へ膨らませた線の VCC。Ink の解像度 500 は reports/44_nz_sparse_ink.md の値。

| | 63 個すべて（63） | 1 段目だけ（1 つの集まりから 1 個）（36） | 緯度経度で置いたもの（12） | FR で置いたもの（51） |
|---|--:|--:|--:|--:|
| VCC が直線より低い | 33 | 18 | 10 | 23 |
| VCC が CUBu より低い | 61 | 35 | 10 | 51 |
| VCC が膨らみより低い | 63 | 36 | 12 | 51 |
| CUBu の VCC が直線より高い | 62 | 36 | 11 | 51 |
| Ink が CUBu より良い（解像度 1000、評価の値） | 24 | 15 | 0 | 24 |
| Ink が CUBu より良い（解像度 500） | 0 | 0 | 0 | 0 |
| Ink が 0 より大きい（解像度 1000、評価の値） | 40 | 26 | 0 | 40 |
| 長さが CUBu 以下 | 1 | 1 | 0 | 1 |
| 凸包の外が CUBu 以下 | 9 | 8 | 2 | 7 |
| VCC と Ink（1000）の両方で CUBu に勝つ | 24 | 15 | 0 | 24 |
| 5 つの評価すべてで CUBu に負けない（Ink は 1000） | 0 | 0 | 0 | 0 |

## 分野ごと（Netzschleuder の最初のタグ）

| 分野 | 数 | VCC < 直線 | VCC < CUBu | VCC < 膨らみ | Ink > CUBu（1000） | Ink > CUBu（500） |
|---|--:|--:|--:|--:|--:|--:|
| Biological | 19 | 8 | 19 | 19 | 11 | 0 |
| Technological | 16 | 8 | 14 | 16 | 6 | 0 |
| Transportation | 15 | 9 | 15 | 15 | 1 | 0 |
| Social | 8 | 5 | 8 | 8 | 3 | 0 |
| Informational | 2 | 1 | 2 | 2 | 1 | 0 |
| Chemical | 1 | 0 | 1 | 1 | 1 | 0 |
| Online | 1 | 1 | 1 | 1 | 0 | 0 |
| Economic | 1 | 1 | 1 | 1 | 1 | 0 |

## 大きさ・密度との順位相関（Spearman）

| | VCC / 直線の VCC | VCC / CUBu の VCC | Ink − CUBu の Ink（1000） |
|---|--:|--:|--:|
| ノード数 | -0.29 | -0.20 | -0.29 |
| エッジ数 | -0.17 | -0.37 | -0.02 |
| エッジ数 / ノード数 | +0.11 | -0.35 | +0.42 |

## ノード数で 4 つに分けたとき

| ノード数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 2148〜5315 | 16 | 6 | 16 | 10 |
| 5329〜7974 | 16 | 6 | 14 | 9 |
| 8410〜1.436e+04 | 16 | 10 | 16 | 5 |
| 1.458e+04〜5.83e+04 | 15 | 11 | 15 | 0 |

## エッジ数で 4 つに分けたとき

| エッジ数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 5566〜8897 | 16 | 9 | 14 | 6 |
| 8907〜1.627e+04 | 16 | 4 | 16 | 8 |
| 1.657e+04〜3.127e+04 | 16 | 7 | 16 | 10 |
| 3.69e+04〜1.078e+05 | 15 | 13 | 15 | 0 |

## エッジ数 / ノード数で 4 つに分けたとき

| エッジ数 / ノード数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 1.032〜1.279 | 16 | 8 | 16 | 5 |
| 1.288〜1.5 | 16 | 8 | 14 | 1 |
| 1.567〜2.151 | 16 | 9 | 16 | 8 |
| 2.277〜11.03 | 15 | 8 | 15 | 10 |

## 1 個ずつ

| データ | 集まり | 分野 | ノード | エッジ | VCC 直線 | VCC 提案 | VCC CUBu | 膨らみ | Ink 提案 | Ink CUBu | Ink 500 提案 | Ink 500 CUBu | 長さ 提案 | 長さ CUBu |
|---|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| nz_as_topology_sources_bgp_updates_fr | as_topology_sources | Technological | 17417 | 42484 | 28.381 | 27.810 | 31.035 | 32.433 | 6.8% | 7.5% | -0.8% | 5.5% | 1.160 | 1.068 |
| nz_biogrid_worm_v3_5_188_fr | biogrid | Biological | 5315 | 21155 | 13.025 | 13.602 | 14.170 | 17.316 | 13.8% | 10.4% | 1.2% | 8.3% | 1.369 | 1.054 |
| nz_bioplex_1_0_293t_fr | bioplex | Biological | 7616 | 23715 | 20.304 | 20.307 | 22.257 | 23.488 | 12.2% | 9.8% | 0.4% | 7.0% | 1.185 | 1.072 |
| nz_cptond_china_transit_shanghai_bus_geo | cptond_china_transit | Transportation | 17058 | 26730 | 1.189 | 1.167 | 1.200 | 1.726 | -13.4% | 3.2% | -5.0% | 3.5% | 1.358 | 1.000 |
| nz_debian_dependencies_potato_fr | debian_dependencies | Technological | 5329 | 16571 | 16.057 | 16.098 | 17.431 | 19.644 | 17.3% | 12.4% | 3.3% | 9.4% | 1.232 | 1.061 |
| nz_digg_reply_fr | digg_reply | Social | 29652 | 84781 | 50.924 | 48.289 | 55.622 | 57.145 | 2.5% | 7.4% | -0.5% | 5.6% | 1.158 | 1.073 |
| nz_erdos_collaboration_erdos99_fr | erdos_collaboration | Social | 6045 | 9900 | 14.471 | 14.479 | 15.730 | 17.043 | 21.8% | 12.3% | 3.8% | 8.5% | 1.192 | 1.058 |
| nz_fullerene_structures_c4860_fr | fullerene_structures | Chemical | 4860 | 7290 | 5.881 | 6.089 | 6.293 | 7.135 | 12.0% | 4.5% | 0.8% | 4.7% | 1.214 | 1.037 |
| nz_gb_public_transport_west_midlands_fr | gb_public_transport | Transportation | 11743 | 15022 | 7.934 | 8.139 | 8.264 | 9.543 | -3.0% | 0.4% | -1.3% | 0.4% | 1.203 | 1.019 |
| nz_genetic_multiplex_mus_fr | genetic_multiplex | Biological | 7402 | 16858 | 17.822 | 18.096 | 19.367 | 21.326 | 14.2% | 10.0% | 0.3% | 6.5% | 1.216 | 1.062 |
| nz_hint_interactomes_mouse_cocomplex_fr | hint_interactomes | Biological | 6287 | 19432 | 22.322 | 22.285 | 25.188 | 25.353 | 23.1% | 21.0% | 6.1% | 14.4% | 1.192 | 1.079 |
| nz_human_brains_mrn1313_f6v_1_dti_ds06481_fr | human_brains | Biological | 2148 | 23702 | 4.086 | 4.209 | 4.504 | 5.313 | 17.0% | 11.7% | 4.3% | 8.8% | 1.286 | 1.047 |
| nz_human_interactome_2014_lit_bm_13_fr | human_interactome_2014 | Biological | 4919 | 9876 | 14.667 | 14.894 | 16.271 | 17.659 | 18.0% | 10.5% | 2.7% | 8.0% | 1.222 | 1.064 |
| nz_human_interactomes_ndex_huang2018_hprd_fr | human_interactomes_ndex | Biological | 9219 | 36900 | 25.293 | 24.875 | 28.163 | 29.821 | 8.4% | 10.0% | -0.2% | 7.7% | 1.217 | 1.073 |
| nz_humannet_v2_mm_lc_fr | humannet | Biological | 4905 | 11209 | 16.690 | 16.718 | 18.404 | 19.546 | 17.2% | 12.5% | 2.2% | 9.4% | 1.196 | 1.067 |
| nz_huri_hi_ii_14_fr | huri | Biological | 3985 | 13049 | 15.530 | 15.840 | 17.378 | 19.128 | 20.9% | 16.9% | 5.8% | 12.5% | 1.280 | 1.062 |
| nz_inploid_fr | inploid | Online | 14360 | 49334 | 29.519 | 29.075 | 32.250 | 35.001 | 12.3% | 13.2% | 0.9% | 8.5% | 1.228 | 1.060 |
| nz_itc99_b17_c_fr | itc99 | Technological | 33741 | 63297 | 19.747 | 19.393 | 21.427 | 22.227 | 0.6% | 2.2% | -0.6% | 1.9% | 1.137 | 1.055 |
| nz_kleinberg_web_epa_fr | kleinberg_web | Informational | 4253 | 8897 | 12.975 | 13.428 | 14.296 | 15.623 | 28.8% | 21.4% | 12.3% | 16.6% | 1.230 | 1.067 |
| nz_matpower_case13659pegase_fr | matpower | Technological | 13659 | 18625 | 8.597 | 8.694 | 9.008 | 10.471 | -3.0% | 1.0% | -2.6% | 0.8% | 1.225 | 1.023 |
| nz_mist_ppi_rat_fr | mist | Biological | 6803 | 14636 | 18.401 | 18.696 | 20.276 | 21.921 | 16.3% | 12.9% | 1.7% | 9.5% | 1.211 | 1.065 |
| nz_network_science_book_email_fr | network_science_book | Social | 56576 | 92013 | 51.959 | 48.752 | 55.960 | 56.962 | 2.0% | 6.0% | -0.4% | 3.6% | 1.107 | 1.067 |
| nz_ocds_procurement_united_kingdom_119_fr | ocds_procurement | Economic | 6645 | 8446 | 14.895 | 14.563 | 16.182 | 16.734 | 24.5% | 16.5% | 3.7% | 9.4% | 1.126 | 1.060 |
| nz_openstreetmap_12_fl_counties_street_networks_12099_palm_beac_fr | openstreetmap | Transportation | 47605 | 62769 | 10.742 | 10.938 | 11.042 | 12.797 | -2.9% | 0.0% | -1.2% | 0.4% | 1.199 | 1.010 |
| nz_pypsa_eur_grid_v0_6_geo | pypsa_eur_grid | Technological | 6737 | 8706 | 0.993 | 1.016 | 1.007 | 1.254 | -4.5% | -0.5% | -2.0% | 0.1% | 1.200 | 1.006 |
| nz_python_dependency_fr | python_dependency | Technological | 58302 | 107819 | 52.752 | 49.094 | 57.662 | 56.392 | 0.5% | 5.3% | -0.3% | 4.8% | 1.073 | 1.060 |
| nz_rocketfuel_routers_1239_fr | rocketfuel | Technological | 10180 | 12816 | 11.681 | 11.661 | 12.439 | 13.892 | 6.9% | 5.8% | -2.1% | 4.0% | 1.180 | 1.035 |
| nz_rt_retweets_lolgop_fr | rt_retweets | Social | 9765 | 10075 | 39.152 | 36.334 | 40.734 | 42.930 | 12.0% | 18.6% | 0.0% | 14.1% | 1.081 | 1.044 |
| nz_scigrid_gas_v1_1_2_geo | scigrid_gas | Technological | 4659 | 5566 | 0.515 | 0.457 | 0.530 | 0.794 | -14.4% | 0.5% | -11.6% | 1.1% | 1.246 | 1.002 |
| nz_tntp_sydney_fr | tntp | Transportation | 32956 | 38787 | 10.726 | 10.965 | 11.024 | 12.712 | -1.7% | 0.4% | -0.7% | 0.4% | 1.192 | 1.011 |
| nz_virus_host_db_release_225_fr | virus_host_db | Biological | 14248 | 16658 | 10.502 | 10.296 | 11.087 | 12.611 | -1.2% | 8.4% | -2.1% | 6.7% | 1.139 | 1.031 |
| nz_wiki_talk_lv_fr | wiki_talk | Social | 41278 | 49563 | 68.326 | 63.154 | 72.172 | 70.358 | 2.3% | 8.5% | -0.2% | 5.5% | 1.037 | 1.049 |
| nz_word_adjacency_spanish_fr | word_adjacency | Informational | 11558 | 43050 | 32.978 | 32.087 | 36.430 | 37.329 | 11.4% | 13.1% | 0.7% | 8.2% | 1.186 | 1.072 |
| nz_cptond_china_transit_luan_bus_geo | cptond_china_transit | Transportation | 6612 | 8825 | 0.894 | 0.854 | 0.891 | 1.156 | -30.3% | 3.4% | -18.8% | 2.8% | 1.384 | 1.001 |
| nz_human_interactomes_ndex_wright2025_bind_fr | human_interactomes_ndex | Biological | 5981 | 16650 | 17.098 | 17.069 | 18.636 | 19.979 | 17.5% | 13.0% | 2.6% | 9.0% | 1.190 | 1.063 |
| nz_iscas89_circuits_s13207_fr | iscas89_circuits | Technological | 8410 | 11545 | 8.305 | 8.613 | 8.702 | 10.042 | -2.2% | 0.8% | -3.0% | 0.9% | 1.222 | 1.027 |
| nz_itc99_b21_opt_c_fr | itc99 | Technological | 13161 | 27168 | 15.209 | 15.325 | 16.529 | 17.531 | 4.4% | 3.2% | -1.4% | 2.7% | 1.166 | 1.056 |
| nz_matpower_case_activsg10k_fr | matpower | Technological | 10000 | 12217 | 8.697 | 8.807 | 9.193 | 10.387 | 5.7% | 2.3% | -3.1% | 1.6% | 1.198 | 1.033 |
| nz_obo_ontologies_mondo_2019_fr | obo_ontologies | Biological | 21875 | 39899 | 23.750 | 23.038 | 25.716 | 27.062 | 1.6% | 3.3% | -1.0% | 2.1% | 1.151 | 1.057 |
| nz_pypsa_eur_grid_v0_3_geo | pypsa_eur_grid | Technological | 5848 | 7731 | 0.823 | 0.872 | 0.834 | 1.112 | -14.8% | 0.1% | -10.6% | 0.3% | 1.259 | 1.002 |
| nz_rt_retweets_bahrain_fr | rt_retweets | Social | 4676 | 7977 | 12.568 | 12.958 | 13.601 | 15.424 | 16.4% | 9.4% | 1.1% | 6.7% | 1.235 | 1.052 |
| nz_tntp_birmingham_fr | tntp | Transportation | 14578 | 20913 | 9.319 | 9.530 | 9.768 | 11.063 | -2.7% | 0.4% | -1.6% | 0.5% | 1.194 | 1.027 |
| nz_virus_host_db_release_209_fr | virus_host_db | Biological | 7598 | 9696 | 9.022 | 9.069 | 9.678 | 10.729 | 0.4% | 5.3% | -3.8% | 4.0% | 1.139 | 1.034 |
| nz_cptond_china_transit_tangshan_bus_geo | cptond_china_transit | Transportation | 4499 | 6176 | 0.957 | 0.938 | 0.964 | 1.268 | -22.2% | 4.0% | -14.1% | 4.0% | 1.323 | 1.001 |
| nz_itc99_b15_c_fr | itc99 | Technological | 9371 | 17763 | 14.097 | 13.950 | 15.345 | 16.169 | 9.5% | 4.7% | -1.1% | 3.5% | 1.162 | 1.059 |
| nz_kujala_public_transport_prague_geo | kujala_public_transport | Transportation | 5147 | 6713 | 1.924 | 1.836 | 1.954 | 2.017 | -16.2% | -4.2% | -5.9% | -1.4% | 1.069 | 1.004 |
| nz_obo_ontologies_uberon_2014_fr | obo_ontologies | Biological | 12538 | 31273 | 19.742 | 19.603 | 21.776 | 22.767 | 8.5% | 6.6% | -0.7% | 4.9% | 1.176 | 1.067 |
| nz_openstreetmap_09_ct_counties_street_networks_09015_windham_c_fr | openstreetmap | Transportation | 4957 | 6283 | 5.390 | 5.534 | 5.669 | 6.680 | 5.7% | 2.7% | -5.2% | 2.2% | 1.233 | 1.029 |
| nz_rt_retweets_p2_fr | rt_retweets | Social | 4902 | 6016 | 10.745 | 10.805 | 11.615 | 12.684 | 19.4% | 9.3% | 2.4% | 6.1% | 1.187 | 1.049 |
| nz_virus_host_db_release_204_fr | virus_host_db | Biological | 7076 | 8907 | 8.972 | 9.074 | 9.815 | 10.558 | 10.0% | 10.7% | -2.7% | 7.2% | 1.147 | 1.042 |
| nz_cptond_china_transit_hefei_bus_geo | cptond_china_transit | Transportation | 9051 | 13183 | 1.106 | 1.091 | 1.117 | 1.493 | -28.3% | 1.1% | -15.6% | 1.1% | 1.390 | 1.001 |
| nz_itc99_b21_c_fr | itc99 | Technological | 21053 | 39496 | 19.736 | 19.439 | 21.527 | 22.201 | 2.0% | 2.6% | -0.8% | 2.2% | 1.139 | 1.059 |
| nz_kujala_public_transport_berlin_v1_0_geo | kujala_public_transport | Transportation | 4601 | 6600 | 0.747 | 0.722 | 0.763 | 1.034 | -20.2% | 3.7% | -20.4% | 4.8% | 1.246 | 1.003 |
| nz_obo_ontologies_go_2023_fr | obo_ontologies | Biological | 42769 | 86077 | 24.247 | 23.669 | 25.796 | 27.577 | -1.1% | 3.8% | -0.7% | 3.6% | 1.152 | 1.040 |
| nz_openstreetmap_17_il_counties_street_networks_17167_sangamon__fr | openstreetmap | Transportation | 10828 | 15139 | 7.782 | 7.974 | 8.208 | 9.379 | -0.5% | 1.3% | -3.2% | 1.0% | 1.212 | 1.028 |
| nz_rt_retweets_mittromney_fr | rt_retweets | Social | 7974 | 8534 | 12.734 | 12.544 | 13.569 | 14.251 | 6.6% | 6.7% | -2.6% | 4.5% | 1.117 | 1.040 |
| nz_virus_host_db_release_213_fr | virus_host_db | Biological | 7785 | 10024 | 9.778 | 9.754 | 10.465 | 11.495 | 5.9% | 7.7% | -3.9% | 5.1% | 1.141 | 1.039 |
| nz_cptond_china_transit_xuancheng_bus_geo | cptond_china_transit | Transportation | 4502 | 6278 | 1.722 | 1.644 | 1.759 | 1.796 | -28.8% | 2.0% | -16.8% | 2.0% | 1.408 | 1.001 |
| nz_itc99_b15_opt_fr | itc99 | Technological | 7577 | 16273 | 11.282 | 11.290 | 12.372 | 13.249 | 15.3% | 7.0% | 0.3% | 5.0% | 1.183 | 1.058 |
| nz_kujala_public_transport_winnipeg_geo | kujala_public_transport | Transportation | 5079 | 5846 | 1.395 | 1.280 | 1.405 | 1.460 | -38.2% | 0.2% | -23.2% | -0.1% | 1.124 | 1.001 |
| nz_obo_ontologies_hpo_2022_fr | obo_ontologies | Biological | 16810 | 21071 | 11.312 | 11.481 | 11.963 | 13.671 | -1.9% | 2.2% | -3.8% | 1.7% | 1.219 | 1.030 |
| nz_cptond_china_transit_shaoxing_bus_geo | cptond_china_transit | Transportation | 12041 | 17124 | 0.803 | 0.777 | 0.813 | 1.141 | -29.8% | 0.1% | -16.8% | 0.2% | 1.371 | 1.001 |
| nz_itc99_b22_c_fr | itc99 | Technological | 30676 | 57507 | 20.369 | 19.844 | 21.915 | 22.935 | -0.6% | 1.8% | -0.6% | 1.6% | 1.134 | 1.050 |
