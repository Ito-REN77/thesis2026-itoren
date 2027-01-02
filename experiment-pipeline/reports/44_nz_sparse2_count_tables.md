# 46 の数（experiments/explore_tools/tally43.py 46 が作る）

論文の値（m64_R0.2_rect、GPU 版）。膨らみは同じ長さだけ外へ膨らませた線の VCC。Ink の解像度 500 は reports/44_nz_sparse2_ink.md の値。

| | 17 個すべて（17） | 1 段目だけ（1 つの集まりから 1 個）（4） | 緯度経度で置いたもの（8） | FR で置いたもの（9） |
|---|--:|--:|--:|--:|
| VCC が直線より低い | 9 | 2 | 5 | 4 |
| VCC が CUBu より低い | 16 | 4 | 7 | 9 |
| VCC が膨らみより低い | 17 | 4 | 8 | 9 |
| CUBu の VCC が直線より高い | 17 | 4 | 8 | 9 |
| Ink が CUBu より良い（解像度 1000、評価の値） | 4 | 1 | 0 | 4 |
| Ink が CUBu より良い（解像度 500） | 0 | 0 | 0 | 0 |
| Ink が 0 より大きい（解像度 1000、評価の値） | 4 | 1 | 0 | 4 |
| 長さが CUBu 以下 | 0 | 0 | 0 | 0 |
| 凸包の外が CUBu 以下 | 1 | 0 | 1 | 0 |
| VCC と Ink（1000）の両方で CUBu に勝つ | 4 | 1 | 0 | 4 |
| 5 つの評価すべてで CUBu に負けない（Ink は 1000） | 0 | 0 | 0 | 0 |

## 分野ごと（Netzschleuder の最初のタグ）

| 分野 | 数 | VCC < 直線 | VCC < CUBu | VCC < 膨らみ | Ink > CUBu（1000） | Ink > CUBu（500） |
|---|--:|--:|--:|--:|--:|--:|
| Transportation | 11 | 5 | 10 | 11 | 2 | 0 |
| Biological | 6 | 4 | 6 | 6 | 2 | 0 |

## 大きさ・密度との順位相関（Spearman）

| | VCC / 直線の VCC | VCC / CUBu の VCC | Ink − CUBu の Ink（1000） |
|---|--:|--:|--:|
| ノード数 | -0.28 | -0.39 | +0.36 |
| エッジ数 | -0.21 | -0.31 | +0.38 |
| エッジ数 / ノード数 | -0.26 | -0.27 | +0.34 |

## ノード数で 4 つに分けたとき

| ノード数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 3987〜5146 | 5 | 3 | 4 | 1 |
| 5683〜7793 | 4 | 1 | 4 | 2 |
| 9295〜1.444e+04 | 4 | 2 | 4 | 1 |
| 2.624e+04〜4.503e+04 | 4 | 3 | 4 | 0 |

## エッジ数で 4 つに分けたとき

| エッジ数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 5127〜6397 | 5 | 4 | 5 | 1 |
| 6988〜1.356e+04 | 4 | 1 | 3 | 1 |
| 1.776e+04〜3.228e+04 | 4 | 1 | 4 | 2 |
| 3.388e+04〜9.585e+04 | 4 | 3 | 4 | 0 |

## エッジ数 / ノード数で 4 つに分けたとき

| エッジ数 / ノード数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 1.046〜1.286 | 5 | 2 | 5 | 2 |
| 1.291〜1.454 | 4 | 1 | 3 | 0 |
| 1.459〜1.875 | 4 | 3 | 4 | 0 |
| 2.05〜2.48 | 4 | 3 | 4 | 2 |

## 1 個ずつ

| データ | 集まり | 分野 | ノード | エッジ | VCC 直線 | VCC 提案 | VCC CUBu | 膨らみ | Ink 提案 | Ink CUBu | Ink 500 提案 | Ink 500 CUBu | 長さ 提案 | 長さ CUBu |
|---|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| nz_cptond_china_transit_taian_bus_geo | cptond_china_transit | Transportation | 4099 | 5726 | 1.386 | 1.380 | 1.402 | 1.747 | -26.7% | 1.8% | -15.6% | 1.9% | 1.388 | 1.002 |
| nz_kujala_public_transport_dublin_v1_0_geo | kujala_public_transport | Transportation | 4571 | 5534 | 2.115 | 1.987 | 2.143 | 2.278 | -30.2% | 7.4% | -16.7% | 7.8% | 1.154 | 1.003 |
| nz_obo_ontologies_hpo_2018_fr | obo_ontologies | Biological | 13867 | 17755 | 11.420 | 11.513 | 12.081 | 13.680 | -0.3% | 2.3% | -3.2% | 1.7% | 1.210 | 1.032 |
| nz_openstreetmap_05_ar_cities_street_networks_0535710_jonesboro_fr | openstreetmap | Transportation | 3987 | 5127 | 4.925 | 5.093 | 5.177 | 6.179 | 6.1% | 2.5% | -4.6% | 2.6% | 1.251 | 1.028 |
| nz_cptond_china_transit_chengdu_bus_geo | cptond_china_transit | Transportation | 13817 | 22390 | 1.220 | 1.223 | 1.233 | 1.701 | -19.9% | 1.3% | -10.2% | 1.5% | 1.325 | 1.001 |
| nz_obo_ontologies_go_2018_fr | obo_ontologies | Biological | 45032 | 95853 | 22.277 | 21.785 | 23.647 | 25.460 | -1.3% | 3.3% | -0.6% | 3.0% | 1.154 | 1.036 |
| nz_openstreetmap_17_il_counties_street_networks_17097_lake_coun_fr | openstreetmap | Transportation | 26238 | 33875 | 9.250 | 9.429 | 9.598 | 11.128 | -4.4% | 0.3% | -2.3% | 0.6% | 1.211 | 1.016 |
| nz_cptond_china_transit_shijiazhuang_bus_geo | cptond_china_transit | Transportation | 5146 | 7129 | 0.779 | 0.799 | 0.791 | 1.136 | -21.8% | 0.9% | -11.5% | 1.2% | 1.359 | 1.000 |
| nz_obo_ontologies_uberon_2021_fr | obo_ontologies | Biological | 14439 | 32281 | 21.033 | 20.799 | 23.199 | 24.138 | 4.9% | 4.7% | -1.1% | 3.6% | 1.166 | 1.064 |
| nz_openstreetmap_05_ar_counties_street_networks_05115_pope_coun_fr | openstreetmap | Transportation | 5829 | 6988 | 4.977 | 5.153 | 5.240 | 6.296 | 4.3% | 2.3% | -6.1% | 2.4% | 1.255 | 1.026 |
| nz_cptond_china_transit_wuxi_bus_geo | cptond_china_transit | Transportation | 6972 | 10138 | 0.736 | 0.740 | 0.741 | 1.116 | -27.0% | 0.3% | -17.1% | 0.4% | 1.327 | 1.001 |
| nz_obo_ontologies_go_2010_fr | obo_ontologies | Biological | 28821 | 54034 | 17.986 | 17.755 | 19.126 | 20.898 | -1.5% | 3.0% | -1.2% | 2.6% | 1.174 | 1.037 |
| nz_cptond_china_transit_huizhou_bus_geo | cptond_china_transit | Transportation | 4181 | 6397 | 1.153 | 1.143 | 1.164 | 1.470 | -32.5% | 3.6% | -19.6% | 4.2% | 1.406 | 1.001 |
| nz_kujala_public_transport_detroit_v1_0_geo | kujala_public_transport | Transportation | 5683 | 5944 | 1.279 | 1.134 | 1.288 | 1.373 | -43.2% | -0.4% | -24.3% | -0.7% | 1.208 | 1.000 |
| nz_obo_ontologies_uberon_2012_fr | obo_ontologies | Biological | 7793 | 19329 | 15.471 | 15.555 | 17.043 | 18.240 | 12.0% | 6.9% | 0.2% | 5.4% | 1.206 | 1.062 |
| nz_cptond_china_transit_qingdao_bus_geo | cptond_china_transit | Transportation | 9295 | 13557 | 0.804 | 0.796 | 0.810 | 1.140 | -22.0% | 0.2% | -11.4% | 0.2% | 1.311 | 1.000 |
| nz_obo_ontologies_go_2020_fr | obo_ontologies | Biological | 44117 | 90454 | 23.163 | 22.561 | 24.688 | 26.338 | -1.1% | 3.0% | -0.9% | 2.8% | 1.149 | 1.040 |
