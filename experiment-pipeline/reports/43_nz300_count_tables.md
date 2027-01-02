# 43 の数（experiments/explore_tools/tally43.py 43 が作る）

論文の値（m64_R0.2_rect、GPU 版）。膨らみは同じ長さだけ外へ膨らませた線の VCC。Ink の解像度 500 は reports/43_nz300_ink.md の値。

| | 300 個すべて（300） | 1 段目だけ（1 つの集まりから 1 個）（182） | 緯度経度で置いたもの（13） | FR で置いたもの（287） |
|---|--:|--:|--:|--:|
| VCC が直線より低い | 61 | 39 | 11 | 50 |
| VCC が CUBu より低い | 185 | 119 | 11 | 174 |
| VCC が膨らみより低い | 298 | 181 | 13 | 285 |
| CUBu の VCC が直線より高い | 300 | 182 | 13 | 287 |
| Ink が CUBu より良い（解像度 1000、評価の値） | 105 | 62 | 0 | 105 |
| Ink が CUBu より良い（解像度 500） | 0 | 0 | 0 | 0 |
| Ink が 0 より大きい（解像度 1000、評価の値） | 221 | 141 | 1 | 220 |
| 長さが CUBu 以下 | 0 | 0 | 0 | 0 |
| 凸包の外が CUBu 以下 | 30 | 22 | 1 | 29 |
| VCC と Ink（1000）の両方で CUBu に勝つ | 91 | 56 | 0 | 91 |
| 5 つの評価すべてで CUBu に負けない（Ink は 1000） | 0 | 0 | 0 | 0 |

## 分野ごと（Netzschleuder の最初のタグ）

| 分野 | 数 | VCC < 直線 | VCC < CUBu | VCC < 膨らみ | Ink > CUBu（1000） | Ink > CUBu（500） |
|---|--:|--:|--:|--:|--:|--:|
| Biological | 111 | 17 | 67 | 110 | 45 | 0 |
| Social | 80 | 11 | 38 | 79 | 20 | 0 |
| Technological | 31 | 10 | 24 | 31 | 15 | 0 |
| Transportation | 30 | 12 | 25 | 30 | 8 | 0 |
| Informational | 29 | 7 | 22 | 29 | 13 | 0 |
| Economic | 11 | 4 | 5 | 11 | 2 | 0 |
| Chemical | 4 | 0 | 4 | 4 | 2 | 0 |
| Political | 4 | 0 | 0 | 4 | 0 | 0 |

## 大きさ・密度との順位相関（Spearman）

| | VCC / 直線の VCC | VCC / CUBu の VCC | Ink − CUBu の Ink（1000） |
|---|--:|--:|--:|
| ノード数 | -0.67 | -0.59 | +0.55 |
| エッジ数 | -0.14 | -0.15 | +0.15 |
| エッジ数 / ノード数 | +0.55 | +0.42 | -0.33 |

## ノード数で 4 つに分けたとき

| ノード数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 51〜590 | 75 | 3 | 9 | 5 |
| 594〜1378 | 75 | 13 | 39 | 21 |
| 1458〜4441 | 75 | 18 | 68 | 51 |
| 4475〜2.995e+04 | 75 | 27 | 69 | 28 |

## エッジ数で 4 つに分けたとき

| エッジ数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 353〜2823 | 75 | 15 | 35 | 14 |
| 2832〜8084 | 75 | 12 | 48 | 43 |
| 8267〜2.19e+04 | 75 | 14 | 51 | 37 |
| 2.209e+04〜7.968e+04 | 75 | 20 | 51 | 11 |

## エッジ数 / ノード数で 4 つに分けたとき

| エッジ数 / ノード数の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |
|---|--:|--:|--:|--:|
| 1.018〜1.856 | 75 | 28 | 65 | 28 |
| 1.884〜3.748 | 75 | 17 | 61 | 48 |
| 3.885〜9.302 | 75 | 11 | 43 | 26 |
| 9.319〜197.6 | 75 | 5 | 16 | 3 |

## 1 個ずつ

| データ | 集まり | 分野 | ノード | エッジ | VCC 直線 | VCC 提案 | VCC CUBu | 膨らみ | Ink 提案 | Ink CUBu | Ink 500 提案 | Ink 500 CUBu | 長さ 提案 | 長さ CUBu |
|---|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| nz_advogato_fr | advogato | Social | 5277 | 42607 | 19.167 | 19.558 | 21.221 | 23.772 | 16.1% | 16.6% | 3.2% | 12.0% | 1.308 | 1.067 |
| nz_air500_fr | air500 | Transportation | 500 | 13038 | 5.483 | 7.219 | 6.112 | 9.736 | 7.9% | 27.6% | -2.6% | 24.5% | 1.782 | 1.050 |
| nz_airports_struc2vec_usa_fr | airports_struc2vec | Transportation | 1186 | 13597 | 7.781 | 9.852 | 8.253 | 12.753 | 16.3% | 25.7% | 6.4% | 22.2% | 1.791 | 1.038 |
| nz_amazon_webbase_fr | amazon_webbase | Informational | 2879 | 3886 | 10.613 | 10.036 | 11.453 | 12.454 | 40.2% | 39.5% | 23.1% | 29.2% | 1.170 | 1.050 |
| nz_aminer_social_influence_coauthors_t24_sub0_fr | aminer_social_influence | Social | 1127 | 6690 | 8.329 | 8.848 | 9.338 | 10.662 | 21.6% | 18.4% | 9.1% | 16.1% | 1.326 | 1.063 |
| nz_anybeat_fr | anybeat | Social | 12645 | 49132 | 25.647 | 25.659 | 28.565 | 30.763 | 10.8% | 13.0% | 0.5% | 9.3% | 1.269 | 1.059 |
| nz_arabidopsis_interactome_fr | arabidopsis_interactome | Biological | 4519 | 10721 | 11.363 | 11.439 | 12.375 | 13.917 | 20.2% | 13.4% | 4.7% | 10.3% | 1.243 | 1.056 |
| nz_arxiv_authors_grqc_fr | arxiv_authors | Social | 4158 | 13422 | 7.882 | 8.257 | 8.533 | 10.518 | 12.6% | 7.2% | -1.3% | 5.2% | 1.375 | 1.040 |
| nz_as_topology_sources_whois_fr | as_topology_sources | Technological | 7476 | 56943 | 14.083 | 15.500 | 15.230 | 20.997 | 15.8% | 12.7% | 1.6% | 9.0% | 1.563 | 1.043 |
| nz_austria_comorbidity_raw_icd_male_fr | austria_comorbidity | Biological | 803 | 35926 | 9.529 | 13.629 | 10.043 | 14.085 | 7.5% | 32.6% | 3.3% | 29.6% | 1.746 | 1.036 |
| nz_baad_terrorist_orgs_co_location_fr | baad_terrorist_orgs | Social | 72 | 2556 | 3.989 | 6.252 | 4.142 | 6.518 | 16.5% | 50.2% | -3.6% | 36.0% | 1.754 | 1.060 |
| nz_bible_nouns_fr | bible_nouns | Informational | 1707 | 9059 | 8.968 | 9.415 | 9.998 | 11.397 | 21.6% | 17.7% | 7.5% | 14.4% | 1.287 | 1.061 |
| nz_biogrid_fission_yeast_v3_5_188_fr | biogrid | Biological | 4478 | 63152 | 20.397 | 21.996 | 22.274 | 26.531 | 10.9% | 18.5% | 1.9% | 14.5% | 1.427 | 1.059 |
| nz_bioplex_3_0_hct116_directed_fr | bioplex | Biological | 10033 | 70921 | 22.041 | 21.754 | 24.567 | 26.767 | 8.2% | 11.8% | 0.3% | 9.2% | 1.256 | 1.070 |
| nz_bnlearn_munin_fr | bnlearn | Informational | 1041 | 1397 | 3.140 | 3.223 | 3.428 | 3.999 | -0.3% | 6.7% | -3.5% | 7.7% | 1.266 | 1.030 |
| nz_board_directors_net1m_2007_05_01_fr | board_directors | Social | 682 | 2351 | 1.135 | 1.120 | 1.226 | 1.865 | -34.3% | 18.4% | -37.4% | 15.5% | 1.468 | 1.010 |
| nz_brain_coactivation_rsfmri_fr | brain_coactivation | Biological | 634 | 18624 | 5.527 | 7.113 | 5.989 | 8.969 | 6.0% | 18.8% | -2.3% | 18.7% | 1.727 | 1.044 |
| nz_budapest_connectome_all_20k_fr | budapest_connectome | Biological | 1015 | 70654 | 8.482 | 8.505 | 9.486 | 10.526 | 6.0% | 28.1% | -1.4% | 26.2% | 1.272 | 1.068 |
| nz_california_estuaries_metaweb_fr | california_estuaries | Biological | 499 | 11166 | 6.463 | 7.653 | 7.322 | 9.851 | 32.1% | 31.0% | 16.3% | 27.7% | 1.486 | 1.070 |
| nz_celegans_2019_male_chemical_corrected_fr | celegans_2019 | Biological | 559 | 4500 | 4.305 | 5.379 | 4.633 | 6.469 | 5.7% | 13.7% | -9.0% | 13.6% | 1.518 | 1.031 |
| nz_celegans_genetic_byrne_fr | celegans_genetic_byrne | Biological | 454 | 49651 | 8.910 | 11.509 | 9.907 | 13.608 | 19.1% | 23.1% | 3.2% | 16.7% | 1.631 | 1.088 |
| nz_celegans_interactomes_phenotypes_fr | celegans_interactomes | Biological | 889 | 22652 | 8.168 | 9.871 | 9.069 | 11.146 | 15.1% | 24.9% | 1.0% | 23.0% | 1.386 | 1.064 |
| nz_celegans_metabolic_fr | celegans_metabolic | Biological | 453 | 2025 | 4.810 | 5.842 | 5.171 | 6.618 | 25.4% | 17.1% | 9.2% | 14.6% | 1.360 | 1.047 |
| nz_chess_fr | chess | Social | 7115 | 55779 | 18.001 | 18.677 | 19.799 | 22.242 | 5.2% | 7.7% | -1.4% | 6.0% | 1.308 | 1.054 |
| nz_chicago_road_fr | chicago_road | Transportation | 12979 | 20627 | 9.635 | 9.704 | 10.260 | 11.312 | 5.1% | 2.3% | -2.3% | 1.9% | 1.181 | 1.038 |
| nz_cisco_hosts_g12_fr | cisco_hosts | Technological | 2454 | 4503 | 8.213 | 8.119 | 8.999 | 9.726 | 32.7% | 38.1% | 15.3% | 29.5% | 1.150 | 1.048 |
| nz_cjeu_citations_fr | cjeu_citations | Informational | 11883 | 43547 | 20.523 | 20.322 | 22.736 | 24.058 | 5.9% | 5.6% | -0.9% | 4.6% | 1.197 | 1.069 |
| nz_codex_kg_codex_s_fr | codex_kg | Informational | 2034 | 33091 | 12.570 | 12.396 | 14.267 | 14.837 | 18.1% | 19.1% | 5.2% | 15.6% | 1.182 | 1.077 |
| nz_collectri_source_fr | collectri | Biological | 7773 | 47191 | 26.122 | 27.534 | 28.751 | 32.292 | 16.6% | 18.4% | 3.7% | 10.7% | 1.335 | 1.062 |
| nz_collins_yeast_fr | collins_yeast | Biological | 1004 | 8319 | 3.870 | 4.415 | 4.145 | 5.954 | -0.7% | 19.8% | -7.6% | 18.9% | 1.712 | 1.026 |
| nz_compgeom_collab_fr | compgeom_collab | Social | 3621 | 9461 | 8.700 | 9.166 | 9.498 | 10.853 | 14.2% | 9.3% | 0.5% | 8.1% | 1.270 | 1.048 |
| nz_congress_twitter_fr | congress_twitter | Social | 475 | 10222 | 6.739 | 8.975 | 7.704 | 10.075 | 17.4% | 26.2% | 4.5% | 22.6% | 1.597 | 1.079 |
| nz_copenhagen_sms_fr | copenhagen | Social | 457 | 628 | 1.484 | 1.596 | 1.594 | 2.180 | -15.6% | 2.8% | -16.7% | 3.9% | 1.325 | 1.019 |
| nz_cora_arxiv_dblp_arxiv_acl_fr | cora_arxiv_dblp | Informational | 9663 | 22693 | 14.671 | 14.933 | 15.677 | 17.317 | 1.0% | 2.8% | -2.4% | 2.1% | 1.203 | 1.044 |
| nz_cpan_distributions_fr | cpan | Technological | 2719 | 5016 | 8.566 | 8.553 | 9.448 | 9.915 | 30.7% | 26.9% | 14.2% | 19.7% | 1.160 | 1.053 |
| nz_cptond_china_transit_beijing_bus_geo | cptond_china_transit | Transportation | 16305 | 25962 | 1.576 | 1.501 | 1.613 | 2.051 | -11.5% | 5.0% | -5.6% | 4.0% | 1.351 | 1.001 |
| nz_cricsheet_matches_fr | cricsheet | Social | 109 | 1057 | 2.305 | 2.490 | 2.624 | 3.499 | 9.2% | 39.4% | -4.0% | 36.3% | 1.552 | 1.061 |
| nz_cs_phd_fr | cs_phd | Social | 1025 | 1043 | 2.019 | 1.970 | 2.151 | 2.854 | -11.7% | 5.7% | -12.8% | 7.0% | 1.323 | 1.017 |
| nz_cube_sudoku_fr | cube_sudoku | Informational | 386 | 4428 | 3.872 | 4.124 | 4.423 | 5.720 | 29.0% | 46.9% | 15.1% | 39.2% | 1.390 | 1.062 |
| nz_darkweb_fr | darkweb | Informational | 7178 | 24879 | 25.274 | 24.413 | 27.327 | 29.890 | 23.1% | 25.4% | 6.7% | 17.5% | 1.162 | 1.067 |
| nz_debian_dependencies_woody_fr | debian_dependencies | Technological | 10695 | 40080 | 22.609 | 21.934 | 24.822 | 26.802 | 9.2% | 9.9% | -0.3% | 7.6% | 1.211 | 1.064 |
| nz_dnc_fr | dnc | Social | 849 | 10384 | 5.611 | 7.555 | 5.898 | 9.877 | 15.4% | 28.5% | 4.0% | 25.0% | 2.094 | 1.022 |
| nz_dracor_ger_kraus_die_letzten_tage_der_menschheit_fr | dracor | Social | 249 | 5123 | 3.769 | 5.530 | 3.915 | 6.803 | -16.3% | 34.0% | -18.3% | 31.5% | 1.857 | 1.018 |
| nz_drosophila_flybi_fr | drosophila_flybi | Biological | 2705 | 8458 | 10.319 | 11.075 | 11.300 | 13.981 | 24.3% | 19.0% | 10.8% | 15.5% | 1.384 | 1.057 |
| nz_ecoli_transcription_v1_1_fr | ecoli_transcription | Biological | 328 | 456 | 1.658 | 2.050 | 1.792 | 3.026 | -9.8% | 12.2% | -14.0% | 12.3% | 1.361 | 1.023 |
| nz_ego_social_gplus_100329698645326486178_fr | ego_social | Social | 2211 | 79585 | 15.361 | 17.195 | 17.138 | 19.752 | 8.8% | 23.3% | 0.9% | 20.5% | 1.457 | 1.060 |
| nz_endow_sites_mosuo_yongning_fr | endow_sites | Social | 230 | 353 | 2.198 | 2.572 | 2.496 | 3.286 | 1.6% | 25.3% | 2.8% | 29.1% | 1.251 | 1.041 |
| nz_erdos_collaboration_erdos02_fr | erdos_collaboration | Social | 6927 | 11850 | 16.530 | 16.339 | 18.214 | 19.399 | 28.9% | 17.5% | 9.1% | 12.0% | 1.186 | 1.066 |
| nz_eu_airlines_fr | eu_airlines | Transportation | 417 | 2953 | 5.019 | 7.398 | 5.483 | 7.865 | 14.8% | 28.3% | 8.3% | 29.0% | 1.622 | 1.048 |
| nz_euroroad_fr | euroroad | Transportation | 1039 | 1305 | 2.356 | 2.471 | 2.531 | 3.025 | -7.4% | 2.4% | -8.5% | 3.8% | 1.268 | 1.024 |
| nz_eva_ownership_fr | eva_ownership | Economic | 4475 | 4652 | 5.444 | 5.302 | 5.808 | 7.852 | 7.3% | 11.7% | -4.3% | 9.7% | 1.351 | 1.026 |
| nz_faa_routes_fr | faa_routes | Transportation | 1226 | 2408 | 4.858 | 5.072 | 5.336 | 6.152 | 15.8% | 10.7% | 7.0% | 11.0% | 1.291 | 1.047 |
| nz_facebook_friends_fr | facebook_friends | Social | 329 | 1954 | 2.518 | 3.162 | 2.702 | 4.409 | -8.8% | 20.7% | -13.0% | 21.4% | 1.835 | 1.029 |
| nz_facebook_organizations_l1_fr | facebook_organizations | Social | 5793 | 30753 | 8.012 | 8.957 | 8.508 | 11.944 | 9.1% | 8.8% | -2.3% | 6.7% | 1.542 | 1.030 |
| nz_facebook_slavko_fr | facebook_slavko | Social | 324 | 2218 | 3.182 | 3.984 | 3.575 | 5.106 | 8.8% | 24.6% | 1.9% | 24.4% | 1.661 | 1.042 |
| nz_faculty_hiring_us_academia_fr | faculty_hiring_us | Economic | 3284 | 51805 | 15.344 | 19.444 | 16.600 | 23.528 | 32.7% | 42.4% | 18.1% | 32.4% | 1.975 | 1.049 |
| nz_fedivertex_pleroma_federation_2026_01_fr | fedivertex | Social | 440 | 43429 | 9.430 | 13.694 | 10.398 | 14.866 | 6.6% | 41.3% | -0.4% | 39.9% | 1.924 | 1.065 |
| nz_fifa_committees_2015_fr | fifa_committees | Social | 414 | 4805 | 2.800 | 3.194 | 2.990 | 4.773 | -5.0% | 42.3% | -19.7% | 40.8% | 1.631 | 1.035 |
| nz_fullerene_structures_c6000_fr | fullerene_structures | Chemical | 6000 | 9000 | 5.938 | 6.118 | 6.295 | 7.206 | 10.6% | 3.7% | -1.0% | 3.4% | 1.215 | 1.034 |
| nz_fungal_networks_ag_m_i_4r_u_n_42d_1_fr | fungal_networks | Biological | 2366 | 3665 | 3.771 | 3.883 | 4.042 | 4.710 | 4.7% | 4.4% | -0.1% | 5.9% | 1.240 | 1.031 |
| nz_game_thrones_all_books_fr | game_thrones | Social | 796 | 2823 | 4.385 | 5.400 | 4.731 | 6.526 | 16.9% | 16.1% | 2.9% | 14.2% | 1.452 | 1.037 |
| nz_garfield_citations_zewail_fr | garfield_citations | Informational | 6640 | 54173 | 13.671 | 13.872 | 15.257 | 16.860 | 9.5% | 10.0% | -0.1% | 8.2% | 1.247 | 1.062 |
| nz_gb_public_transport_london_fr | gb_public_transport | Transportation | 16221 | 18259 | 8.908 | 9.228 | 9.293 | 10.708 | -3.2% | 0.3% | -1.4% | 0.3% | 1.208 | 1.020 |
| nz_gd2006_java_fr | gd2006_java | Technological | 1538 | 7817 | 9.738 | 10.112 | 10.758 | 11.955 | 24.6% | 23.6% | 10.8% | 21.0% | 1.257 | 1.061 |
| nz_genetic_multiplex_sacchpomb_fr | genetic_multiplex | Biological | 4078 | 55251 | 19.330 | 21.137 | 21.257 | 26.364 | 12.9% | 18.7% | 2.9% | 15.2% | 1.501 | 1.053 |
| nz_german_autobahn_fr | german_autobahn | Transportation | 1168 | 1243 | 2.194 | 2.322 | 2.329 | 2.853 | -12.2% | 0.7% | -12.7% | 1.9% | 1.287 | 1.021 |
| nz_gerstein_regulatory_yeast_fr | gerstein_regulatory | Biological | 4441 | 12864 | 19.483 | 19.430 | 21.997 | 22.494 | 30.1% | 25.7% | 12.2% | 19.1% | 1.200 | 1.076 |
| nz_hamsterster_full_fr | hamsterster | Social | 2000 | 16098 | 9.259 | 10.028 | 10.229 | 12.318 | 17.8% | 17.9% | 4.7% | 15.6% | 1.389 | 1.057 |
| nz_hint_interactomes_fly_cocomplex_fr | hint_interactomes | Biological | 7208 | 53666 | 17.106 | 17.617 | 18.868 | 22.317 | 13.2% | 13.0% | 1.4% | 9.1% | 1.364 | 1.058 |
| nz_host_pathogen_eid2_species_fr | host_pathogen_eid2 | Biological | 10861 | 19820 | 16.927 | 16.877 | 17.963 | 20.006 | 0.2% | 2.7% | -2.1% | 1.7% | 1.192 | 1.039 |
| nz_human_brains_nkienh_0182376_1_dti_ds06481_fr | human_brains | Biological | 4394 | 79683 | 8.043 | 8.817 | 8.701 | 11.404 | 4.4% | 9.2% | -2.0% | 8.0% | 1.528 | 1.035 |
| nz_human_connectomes_multiscale_hcp_18_layer0_fr | human_connectomes_multiscale | Biological | 1014 | 46070 | 8.981 | 9.149 | 10.167 | 10.864 | 18.4% | 20.0% | 7.8% | 18.2% | 1.262 | 1.088 |
| nz_human_interactome_2014_hi_ii_14_fr | human_interactome_2014 | Biological | 4100 | 13358 | 15.733 | 16.271 | 17.442 | 19.347 | 20.7% | 15.4% | 5.3% | 11.3% | 1.276 | 1.063 |
| nz_human_interactomes_ndex_wright2025_matrixdb_fr | human_interactomes_ndex | Biological | 11537 | 75780 | 30.673 | 30.961 | 33.723 | 36.232 | 8.5% | 12.0% | 0.6% | 7.9% | 1.248 | 1.069 |
| nz_human_microbiome_fr | human_microbiome | Biological | 289 | 2016 | 2.793 | 3.582 | 2.993 | 5.028 | -3.0% | 15.7% | -9.7% | 14.2% | 1.812 | 1.028 |
| nz_humannet_v2_ht_fr | humannet | Biological | 12596 | 78603 | 28.731 | 28.066 | 32.351 | 33.359 | 5.1% | 10.6% | -0.3% | 8.0% | 1.205 | 1.076 |
| nz_humap_complexes_v1_complex_pairs_fr | humap_complexes | Biological | 4286 | 56767 | 6.576 | 7.047 | 6.702 | 11.127 | -3.1% | 7.3% | -8.1% | 5.9% | 2.174 | 1.011 |
| nz_huri_hi_union_fr | huri | Biological | 8986 | 63203 | 22.679 | 23.284 | 24.903 | 28.882 | 9.2% | 12.2% | 0.6% | 8.8% | 1.363 | 1.054 |
| nz_india_bus_routes_delhi_fr | india_bus_routes | Transportation | 1554 | 3600 | 6.739 | 7.018 | 7.383 | 8.335 | 19.5% | 7.8% | 5.6% | 6.4% | 1.259 | 1.049 |
| nz_intact_evidence_negative_fr | intact | Biological | 359 | 666 | 2.243 | 2.797 | 2.408 | 3.785 | -2.2% | 10.5% | -10.6% | 8.9% | 1.426 | 1.026 |
| nz_interactome_figeys_fr | interactome_figeys | Biological | 2217 | 6418 | 11.580 | 12.072 | 12.733 | 14.322 | 31.0% | 24.4% | 16.0% | 20.2% | 1.267 | 1.068 |
| nz_interactome_stelzl_fr | interactome_stelzl | Biological | 1615 | 3106 | 8.597 | 9.225 | 9.375 | 10.899 | 22.9% | 14.0% | 8.6% | 11.4% | 1.311 | 1.053 |
| nz_interactome_vidal_maayan_fr | interactome_vidal | Biological | 2783 | 6007 | 11.992 | 12.202 | 13.230 | 14.552 | 22.7% | 12.7% | 7.5% | 10.0% | 1.245 | 1.066 |
| nz_interactome_yeast_fr | interactome_yeast | Biological | 1458 | 1948 | 5.120 | 5.148 | 5.533 | 6.320 | 14.5% | 10.0% | 5.7% | 9.8% | 1.252 | 1.037 |
| nz_internet_top_pop_kdl_fr | internet_top_pop | Technological | 754 | 895 | 0.637 | 0.621 | 0.685 | 1.034 | -28.9% | 0.8% | -28.7% | 1.0% | 1.352 | 1.011 |
| nz_itc99_b22_fr | itc99 | Technological | 29951 | 57425 | 23.047 | 22.465 | 25.086 | 25.675 | 0.5% | 2.4% | -0.6% | 2.1% | 1.128 | 1.061 |
| nz_iui_collab_fr | iui_collab | Social | 553 | 1158 | 1.170 | 1.235 | 1.258 | 1.902 | -27.5% | 7.9% | -36.0% | 6.6% | 1.348 | 1.013 |
| nz_jlaw_citegraph_laws_2026_10_20_fr | jlaw_citegraph | Informational | 8107 | 65032 | 21.504 | 21.813 | 23.458 | 26.667 | 10.6% | 13.4% | 0.5% | 9.6% | 1.292 | 1.061 |
| nz_kegg_metabolic_hsa_fr | kegg_metabolic | Biological | 1865 | 5769 | 10.772 | 11.021 | 12.066 | 12.921 | 24.1% | 17.8% | 8.2% | 13.5% | 1.220 | 1.062 |
| nz_kleinberg_web_california_fr | kleinberg_web | Informational | 5925 | 15770 | 15.058 | 15.196 | 16.655 | 18.214 | 16.5% | 11.9% | 2.2% | 9.6% | 1.248 | 1.063 |
| nz_kujala_public_transport_dublin_walk_geo | kujala_public_transport | Transportation | 4608 | 61512 | 3.387 | 3.177 | 3.494 | 3.577 | -16.2% | 1.2% | -10.3% | 1.3% | 1.133 | 1.011 |
| nz_lastfm_finland_fr | lastfm_finland | Social | 8003 | 16824 | 12.535 | 12.749 | 13.364 | 15.186 | 0.4% | 2.4% | -3.4% | 1.7% | 1.233 | 1.038 |
| nz_librec_trust_ciaodvd_trust_fr | librec_trust | Social | 4562 | 33058 | 13.427 | 14.725 | 14.864 | 18.544 | 21.4% | 19.6% | 7.0% | 15.1% | 1.417 | 1.055 |
| nz_lightning_network_2022_06_05_geo | lightning_network | Economic | 3620 | 20897 | 22.068 | 21.132 | 25.325 | 22.826 | -1.7% | 66.1% | -0.9% | 59.2% | 1.091 | 1.030 |
| nz_liner_shipping_2015_fr | liner_shipping | Transportation | 977 | 16680 | 6.169 | 7.531 | 6.815 | 9.458 | 14.6% | 24.6% | -0.0% | 22.1% | 1.533 | 1.050 |
| nz_malaria_genes_combined_fr | malaria_genes | Biological | 307 | 21901 | 7.374 | 9.841 | 8.202 | 10.546 | 6.5% | 30.6% | -3.0% | 26.8% | 1.684 | 1.087 |
| nz_mangal_hines_et_al_2019_fr | mangal | Biological | 714 | 51379 | 9.605 | 10.717 | 10.957 | 13.341 | 23.3% | 26.9% | 9.3% | 24.7% | 1.455 | 1.085 |
| nz_matpower_case_activsg25k_fr | matpower | Technological | 25000 | 30111 | 11.986 | 12.057 | 12.530 | 14.083 | -2.7% | 0.8% | -1.5% | 0.9% | 1.183 | 1.025 |
| nz_messal_shale_fr | messal_shale | Biological | 700 | 6395 | 7.920 | 10.572 | 8.759 | 10.787 | 17.2% | 24.1% | 5.3% | 20.8% | 1.436 | 1.069 |
| nz_mist_ppi_mouse_fr | mist | Biological | 18625 | 74406 | 33.624 | 32.581 | 36.887 | 38.873 | 6.1% | 9.8% | -0.1% | 6.6% | 1.181 | 1.071 |
| nz_mosquito_ppi_fr | mosquito_ppi | Biological | 6162 | 64071 | 16.509 | 18.816 | 17.961 | 23.676 | 13.0% | 13.4% | 1.9% | 10.7% | 1.558 | 1.048 |
| nz_mouse_mesoscale_model_fr | mouse_mesoscale | Biological | 426 | 29163 | 9.140 | 12.528 | 9.942 | 13.621 | 5.2% | 33.7% | -10.2% | 24.7% | 1.650 | 1.071 |
| nz_mturk_workers_fr | mturk_workers | Social | 994 | 5007 | 4.258 | 5.012 | 4.481 | 7.105 | 3.8% | 13.7% | -5.9% | 11.2% | 1.696 | 1.021 |
| nz_myocardial_inflamome_fr | myocardial_inflamome | Biological | 2531 | 5381 | 10.567 | 10.802 | 11.656 | 12.747 | 30.3% | 22.6% | 14.7% | 17.4% | 1.225 | 1.059 |
| nz_netscience_fr | netscience | Social | 379 | 914 | 1.036 | 0.993 | 1.130 | 1.687 | -32.7% | 10.6% | -42.6% | 8.8% | 1.372 | 1.014 |
| nz_network_science_book_metabolic_fr | network_science_book | Social | 1039 | 4741 | 9.630 | 9.575 | 11.045 | 11.713 | 29.5% | 24.5% | 15.7% | 19.9% | 1.216 | 1.063 |
| nz_new_zealand_collab_fr | new_zealand_collab | Social | 1463 | 4246 | 10.119 | 10.142 | 11.095 | 12.052 | 35.5% | 32.7% | 21.4% | 27.2% | 1.240 | 1.064 |
| nz_ocds_procurement_bulgaria_162_fr | ocds_procurement | Economic | 7935 | 17418 | 18.972 | 18.978 | 20.911 | 22.627 | 17.1% | 10.7% | 1.6% | 7.4% | 1.207 | 1.067 |
| nz_odlis_fr | odlis | Informational | 2898 | 16376 | 13.274 | 13.591 | 14.763 | 16.118 | 18.6% | 15.8% | 5.2% | 14.2% | 1.235 | 1.077 |
| nz_paris_transportation_geo | paris_transportation | Transportation | 15494 | 27089 | 0.655 | 0.616 | 0.664 | 1.067 | -4.1% | -0.3% | -1.9% | -0.1% | 1.262 | 1.001 |
| nz_parlnet_fr_an2002_fr | parlnet | Political | 594 | 28709 | 8.824 | 13.165 | 9.262 | 15.831 | 1.9% | 39.7% | -7.1% | 37.1% | 2.053 | 1.029 |
| nz_pchic_blood_cells_pchic_vs_rchic_fr | pchic_blood_cells | Biological | 13551 | 53280 | 8.954 | 9.940 | 9.259 | 13.912 | -0.8% | 5.6% | -3.2% | 4.4% | 1.686 | 1.015 |
| nz_physics_collab_arxiv_fr | physics_collab | Social | 8798 | 27416 | 11.069 | 11.295 | 11.863 | 13.886 | 3.3% | 4.5% | -3.6% | 3.4% | 1.272 | 1.040 |
| nz_pira_gill_period3_fr | pira_gill | Social | 391 | 864 | 1.315 | 1.405 | 1.390 | 2.269 | -20.3% | 8.2% | -23.1% | 8.2% | 1.495 | 1.015 |
| nz_plant_hypocotyl_poppy_3_fr | plant_hypocotyl | Biological | 4417 | 21867 | 6.197 | 6.429 | 6.655 | 7.607 | 10.9% | 4.5% | -1.0% | 3.2% | 1.229 | 1.041 |
| nz_platynereis_connectome_fr | platynereis_connectome | Biological | 2675 | 13122 | 10.436 | 10.579 | 11.494 | 12.754 | 17.6% | 10.4% | 2.6% | 8.7% | 1.235 | 1.067 |
| nz_product_space_hs_fr | product_space | Economic | 866 | 2532 | 2.729 | 3.250 | 2.882 | 4.393 | -11.8% | 4.9% | -18.3% | 4.3% | 1.607 | 1.016 |
| nz_pypsa_eur_grid_v0_7_geo | pypsa_eur_grid | Technological | 6863 | 8848 | 0.985 | 1.007 | 1.003 | 1.244 | -4.2% | 0.1% | -2.2% | 0.6% | 1.190 | 1.006 |
| nz_ragusa_genealogy_ragusa_fr | ragusa_genealogy | Social | 5998 | 11317 | 9.491 | 9.795 | 10.211 | 11.514 | 6.9% | 3.4% | -4.0% | 3.0% | 1.231 | 1.041 |
| nz_railway_delays_italy_fr | railway_delays | Transportation | 2367 | 8430 | 5.168 | 5.370 | 5.575 | 6.609 | 14.9% | 11.3% | 1.9% | 9.7% | 1.280 | 1.039 |
| nz_rat_brain_bams_2013_fr | rat_brain_bams | Biological | 493 | 25979 | 8.988 | 10.320 | 9.892 | 13.157 | 33.1% | 37.8% | 18.3% | 30.9% | 1.415 | 1.058 |
| nz_rocketfuel_routers_7018_fr | rocketfuel | Technological | 11745 | 14261 | 9.403 | 9.398 | 9.908 | 11.587 | 10.6% | 5.2% | -2.6% | 3.3% | 1.225 | 1.031 |
| nz_roget_thesaurus_fr | roget_thesaurus | Informational | 994 | 3640 | 5.985 | 7.170 | 6.546 | 7.865 | 21.5% | 9.5% | 6.8% | 8.7% | 1.344 | 1.052 |
| nz_roman_roads_geo | roman_roads | Transportation | 10406 | 14642 | 0.345 | 0.342 | 0.348 | 0.524 | -2.9% | 0.1% | -1.4% | 0.1% | 1.127 | 1.003 |
| nz_rome_roads_fr | rome_roads | Transportation | 3353 | 4831 | 5.526 | 5.739 | 5.977 | 6.783 | 12.7% | 4.8% | 2.3% | 5.1% | 1.234 | 1.038 |
| nz_rt_retweets_pol_fr | rt_retweets | Social | 18470 | 48053 | 24.574 | 25.135 | 25.782 | 31.093 | 0.3% | 3.5% | -1.0% | 2.1% | 1.291 | 1.031 |
| nz_russian_troll_mentions_fr | russian_troll_mentions | Social | 1149 | 2587 | 5.457 | 5.593 | 5.940 | 6.967 | 22.7% | 22.9% | 11.5% | 20.0% | 1.297 | 1.046 |
| nz_sanak_food_webs_nearshore_fr | sanak_food_webs | Biological | 513 | 6613 | 6.255 | 8.387 | 6.911 | 9.093 | 17.0% | 23.2% | 3.4% | 20.2% | 1.489 | 1.071 |
| nz_scigrid_gas_v1_1_1_geo | scigrid_gas | Technological | 4783 | 5682 | 0.520 | 0.458 | 0.534 | 0.787 | -14.3% | 0.4% | -11.9% | 1.0% | 1.241 | 1.002 |
| nz_scn_functional_networks_scn1_fr | scn_functional_networks | Biological | 379 | 1681 | 2.147 | 2.453 | 2.284 | 2.997 | -2.3% | 8.2% | -12.6% | 8.3% | 1.377 | 1.029 |
| nz_sep_hyperlinks_2018_fall_fr | sep_hyperlinks | Informational | 1617 | 14196 | 9.091 | 9.227 | 10.178 | 10.851 | 22.2% | 17.1% | 8.2% | 14.4% | 1.231 | 1.073 |
| nz_signed_biological_ecoli_fr | signed_biological | Biological | 1376 | 3150 | 8.349 | 8.207 | 9.288 | 9.853 | 28.4% | 25.7% | 15.7% | 21.9% | 1.201 | 1.057 |
| nz_slovenian_cs_collab_fr | slovenian_cs_collab | Social | 239 | 568 | 1.430 | 1.551 | 1.562 | 2.157 | -10.8% | 10.3% | -13.8% | 11.5% | 1.335 | 1.021 |
| nz_soccer_passing_england_fr | soccer_passing | Social | 253 | 2668 | 2.000 | 2.386 | 2.111 | 3.291 | -20.3% | 34.7% | -32.4% | 31.8% | 1.733 | 1.018 |
| nz_software_callgraphs_linux_fr | software_callgraphs | Technological | 5285 | 11352 | 12.897 | 12.941 | 14.049 | 15.240 | 15.5% | 7.9% | 1.3% | 6.2% | 1.198 | 1.059 |
| nz_software_dependencies_java_fr | software_dependencies | Technological | 2378 | 14619 | 14.368 | 14.359 | 15.741 | 17.027 | 19.2% | 17.0% | 3.6% | 15.7% | 1.151 | 1.060 |
| nz_software_documentation_java_fr | software_documentation | Technological | 1364 | 11079 | 10.433 | 10.608 | 12.028 | 12.602 | 28.4% | 23.7% | 13.5% | 18.6% | 1.226 | 1.067 |
| nz_sp_high_school_facebook_fr | sp_high_school | Social | 156 | 1437 | 2.467 | 3.114 | 2.886 | 3.946 | 15.6% | 35.2% | 5.0% | 32.8% | 1.573 | 1.061 |
| nz_sp_infectious_day_2009_07_15_fr | sp_infectious | Social | 417 | 2841 | 2.862 | 3.315 | 3.117 | 4.577 | 3.9% | 20.3% | -5.5% | 19.1% | 1.649 | 1.030 |
| nz_sp_sfhh_conference_fr | sp_sfhh_conference | Social | 403 | 9565 | 8.112 | 11.864 | 8.945 | 11.767 | -7.4% | 31.8% | -7.6% | 29.6% | 1.730 | 1.075 |
| nz_spanish_highschools_6_fr | spanish_highschools | Social | 534 | 9527 | 4.519 | 5.786 | 5.089 | 6.935 | 10.2% | 35.6% | -3.8% | 35.6% | 1.522 | 1.062 |
| nz_stem_forma_mentis_students_fr | stem_forma_mentis | Informational | 4483 | 10628 | 17.281 | 16.938 | 19.163 | 20.212 | 33.6% | 24.4% | 16.1% | 18.3% | 1.198 | 1.074 |
| nz_swissrailnet_space_of_changes_geo | swissrailnet | Transportation | 1626 | 19457 | 7.548 | 6.818 | 7.964 | 8.033 | 5.1% | 41.6% | -3.7% | 37.8% | 1.260 | 1.037 |
| nz_terrorist_attacks_colocation_fr | terrorist_attacks | Social | 51 | 1178 | 3.184 | 4.525 | 3.404 | 5.279 | -25.6% | 15.4% | -56.8% | 9.0% | 1.771 | 1.075 |
| nz_tflink_zebrafish_fr | tflink | Biological | 13773 | 25955 | 39.687 | 37.445 | 43.499 | 42.511 | 22.2% | 22.5% | 6.1% | 12.7% | 1.096 | 1.071 |
| nz_tntp_philadelphia_fr | tntp | Transportation | 13389 | 21246 | 9.289 | 9.478 | 9.843 | 10.953 | 1.6% | 1.7% | -2.2% | 1.4% | 1.189 | 1.034 |
| nz_tree_of_life_9031_fr | tree-of-life | Biological | 4755 | 68358 | 7.972 | 8.361 | 8.616 | 12.067 | 4.9% | 8.8% | -1.9% | 7.4% | 1.588 | 1.032 |
| nz_trrust_human_fr | trrust | Biological | 2804 | 8267 | 14.728 | 14.897 | 16.319 | 17.889 | 26.4% | 20.4% | 10.1% | 15.2% | 1.244 | 1.069 |
| nz_trumpworld_fr | trumpworld | Social | 2669 | 3380 | 6.854 | 6.967 | 7.516 | 8.536 | 19.6% | 18.6% | 7.6% | 15.2% | 1.226 | 1.041 |
| nz_truth_social_quotes_fr | truth_social | Social | 3040 | 6450 | 14.768 | 15.119 | 16.378 | 17.366 | 36.6% | 27.4% | 19.2% | 20.5% | 1.237 | 1.067 |
| nz_turkish_program_preferences_fr | turkish_program_preferences | Economic | 622 | 5620 | 4.351 | 5.410 | 4.827 | 6.535 | 20.6% | 29.3% | 4.5% | 28.4% | 1.449 | 1.058 |
| nz_uc_irvine_messages_fr | uc_irvine_messages | Social | 1893 | 13835 | 13.976 | 14.814 | 15.432 | 17.581 | 23.3% | 27.6% | 11.0% | 22.6% | 1.375 | 1.067 |
| nz_ugandan_village_friendship_4_fr | ugandan_village | Social | 320 | 2076 | 6.024 | 8.253 | 6.559 | 8.532 | 21.0% | 25.0% | 9.3% | 21.7% | 1.517 | 1.071 |
| nz_uni_email_fr | uni_email | Social | 1133 | 5451 | 7.300 | 7.641 | 8.141 | 9.162 | 27.1% | 19.7% | 13.1% | 17.0% | 1.285 | 1.066 |
| nz_urban_streets_ahmedabad_fr | urban_streets | Transportation | 2870 | 4375 | 4.394 | 4.570 | 4.701 | 5.545 | 8.4% | 4.5% | 2.5% | 5.9% | 1.253 | 1.034 |
| nz_us_agencies_california_fr | us_agencies | Social | 3575 | 43820 | 13.542 | 14.998 | 14.946 | 19.080 | 15.8% | 19.5% | 4.7% | 15.7% | 1.522 | 1.054 |
| nz_us_airports_bts_2010_fr | us_airports | Transportation | 1572 | 17214 | 8.593 | 10.368 | 9.267 | 13.670 | 19.9% | 26.8% | 8.3% | 21.2% | 1.713 | 1.040 |
| nz_us_congress_h112_fr | us_congress | Social | 450 | 77872 | 11.119 | 14.349 | 11.844 | 15.640 | -2.6% | 22.9% | -6.8% | 18.3% | 1.710 | 1.077 |
| nz_us_county_fb_strong_ties_fr | us_county_fb | Social | 3106 | 22574 | 4.683 | 4.834 | 5.149 | 5.865 | 15.0% | 12.7% | 2.2% | 9.6% | 1.262 | 1.042 |
| nz_us_roads_dc_fr | us_roads | Transportation | 9522 | 14807 | 8.067 | 8.160 | 8.533 | 9.593 | 3.1% | 1.9% | -2.8% | 1.5% | 1.199 | 1.033 |
| nz_us_rollcall_h60_fr | us_rollcall | Social | 398 | 78626 | 11.191 | 15.647 | 11.725 | 16.694 | -17.1% | 11.9% | -23.7% | 9.4% | 1.602 | 1.068 |
| nz_utah_schools_elem1_day2_fr | utah_schools | Social | 339 | 12803 | 6.361 | 8.761 | 7.223 | 9.522 | 2.6% | 35.8% | -4.0% | 34.0% | 1.746 | 1.085 |
| nz_virus_host_db_release_220_fr | virus_host_db | Biological | 10364 | 12718 | 10.089 | 10.043 | 10.761 | 12.058 | -0.5% | 5.6% | -3.5% | 3.8% | 1.156 | 1.033 |
| nz_water_distribution_exeter_bwsn_network_2_fr | water_distribution_exeter | Technological | 12527 | 14323 | 6.230 | 6.413 | 6.503 | 7.680 | -5.8% | 0.5% | -4.9% | 0.5% | 1.233 | 1.020 |
| nz_webkb_webkb_wisconsin_cocite_fr | webkb | Informational | 348 | 16625 | 6.397 | 8.131 | 6.838 | 10.618 | 9.0% | 29.0% | 1.8% | 28.7% | 1.848 | 1.048 |
| nz_wiki_norms_fr | wiki_norms | Informational | 1872 | 15367 | 11.975 | 12.475 | 13.227 | 14.968 | 21.9% | 20.5% | 8.1% | 17.1% | 1.303 | 1.069 |
| nz_wiki_science_fr | wiki_science | Informational | 677 | 6517 | 4.254 | 4.947 | 4.694 | 6.196 | 13.0% | 21.3% | 3.8% | 20.4% | 1.528 | 1.042 |
| nz_wiki_talk_gl_fr | wiki_talk | Social | 7920 | 19879 | 24.322 | 23.165 | 27.133 | 26.457 | 21.7% | 21.2% | 5.0% | 14.3% | 1.101 | 1.072 |
| nz_wikilens_ratings_links_fr | wikilens_ratings | Social | 3931 | 5346 | 9.754 | 9.796 | 10.810 | 11.538 | 27.6% | 27.6% | 9.7% | 20.1% | 1.130 | 1.054 |
| nz_wikipedia_article_networks_chameleon_fr | wikipedia_article_networks | Informational | 2277 | 31371 | 7.648 | 8.478 | 8.141 | 12.369 | 9.0% | 20.2% | -0.0% | 18.3% | 1.655 | 1.038 |
| nz_wikipedia_link_nah_fr | wikipedia_link | Informational | 2554 | 8750 | 7.535 | 7.969 | 8.334 | 10.726 | 20.8% | 14.7% | 7.8% | 12.1% | 1.460 | 1.043 |
| nz_wikispeedia_navigation_fr | wikispeedia | Informational | 4179 | 51733 | 19.342 | 19.180 | 21.459 | 22.950 | 13.7% | 14.8% | 2.1% | 11.9% | 1.221 | 1.078 |
| nz_word_adjacency_darwin_fr | word_adjacency | Informational | 7377 | 44205 | 25.858 | 26.126 | 28.466 | 31.432 | 12.8% | 13.6% | 1.1% | 8.7% | 1.299 | 1.061 |
| nz_word_assoc_usf_fr | word_assoc_usf | Informational | 10617 | 63788 | 26.609 | 26.453 | 29.988 | 31.401 | 16.7% | 18.8% | 4.2% | 11.4% | 1.226 | 1.082 |
| nz_yeast_biogrid_2007_fr | yeast_biogrid_2007 | Biological | 5128 | 31189 | 19.664 | 19.834 | 21.844 | 23.820 | 11.5% | 13.5% | 1.3% | 10.8% | 1.274 | 1.072 |
| nz_yeast_interactome_ccsb_y2h_union_fr | yeast_interactome_ccsb | Biological | 1647 | 2518 | 6.550 | 6.837 | 7.172 | 8.281 | 21.0% | 12.9% | 9.7% | 11.9% | 1.266 | 1.048 |
| nz_yeast_pin_fr | yeast_pin | Biological | 2224 | 6609 | 10.562 | 10.924 | 11.743 | 13.011 | 24.1% | 15.7% | 9.4% | 13.1% | 1.263 | 1.065 |
| nz_yeast_transcription_fr | yeast_transcription | Biological | 664 | 1065 | 2.721 | 3.103 | 2.960 | 4.275 | -4.7% | 10.9% | -16.1% | 9.0% | 1.328 | 1.025 |
| nz_youtube_interactions_contacts_fr | youtube_interactions | Social | 13679 | 76741 | 23.508 | 23.489 | 25.824 | 28.552 | 4.1% | 8.3% | -0.7% | 6.0% | 1.242 | 1.063 |
| nz_aminer_social_influence_coauthors_t145_sub0_fr | aminer_social_influence | Social | 671 | 2237 | 4.362 | 5.525 | 4.720 | 6.276 | 12.1% | 10.7% | 1.7% | 11.4% | 1.451 | 1.040 |
| nz_austria_comorbidity_icd_male_age_60_69_fr | austria_comorbidity | Biological | 369 | 3221 | 4.658 | 6.180 | 5.133 | 6.700 | 10.0% | 30.6% | 3.0% | 30.0% | 1.638 | 1.047 |
| nz_biogrid_escherichia_coli_k12_mg1655_v4_4_249_fr | biogrid | Biological | 1078 | 1833 | 5.875 | 6.210 | 6.581 | 7.316 | 20.3% | 14.4% | 10.5% | 13.0% | 1.277 | 1.050 |
| nz_bioplex_hct116_2019_05_fr | bioplex | Biological | 3082 | 5015 | 9.703 | 9.862 | 10.643 | 11.656 | 27.1% | 17.4% | 11.2% | 13.2% | 1.210 | 1.055 |
| nz_bnlearn_munin3_fr | bnlearn | Informational | 1041 | 1306 | 3.228 | 3.325 | 3.505 | 4.111 | 1.5% | 6.4% | -1.5% | 8.0% | 1.251 | 1.033 |
| nz_board_directors_net1m_2010_12_01_fr | board_directors | Social | 783 | 2520 | 1.240 | 1.189 | 1.347 | 1.899 | -29.8% | 18.3% | -34.2% | 15.5% | 1.382 | 1.012 |
| nz_celegans_2019_male_chemical_synapse_fr | celegans_2019 | Biological | 328 | 2832 | 3.762 | 4.855 | 4.331 | 5.823 | 23.9% | 26.7% | 13.8% | 23.8% | 1.560 | 1.059 |
| nz_celegans_interactomes_wi2007_fr | celegans_interactomes | Biological | 1108 | 1500 | 4.681 | 4.789 | 5.111 | 5.963 | 15.6% | 14.0% | 8.4% | 14.1% | 1.257 | 1.040 |
| nz_cptond_china_transit_yibin_bus_geo | cptond_china_transit | Transportation | 1542 | 2345 | 1.089 | 1.087 | 1.101 | 1.533 | -24.7% | 1.7% | -13.8% | 1.9% | 1.386 | 1.001 |
| nz_debian_dependencies_hamm_fr | debian_dependencies | Technological | 2229 | 5543 | 10.840 | 11.035 | 12.013 | 13.007 | 23.8% | 18.0% | 9.5% | 14.7% | 1.227 | 1.057 |
| nz_ego_social_gplus_101133961721621664586_fr | ego_social | Social | 780 | 21662 | 6.992 | 9.297 | 7.647 | 11.378 | 4.9% | 26.7% | -5.0% | 24.9% | 1.759 | 1.048 |
| nz_faculty_hiring_us_field_cell_biology_fr | faculty_hiring_us | Economic | 649 | 2836 | 6.565 | 9.674 | 7.367 | 10.653 | 34.1% | 37.5% | 29.5% | 37.8% | 1.782 | 1.064 |
| nz_fedivertex_misskey_active_user_2025_07_fr | fedivertex | Social | 769 | 7726 | 7.045 | 9.860 | 7.523 | 10.604 | 14.0% | 23.7% | 5.8% | 20.9% | 1.584 | 1.042 |
| nz_fullerene_structures_c2160_fr | fullerene_structures | Chemical | 2160 | 3240 | 3.836 | 3.941 | 4.164 | 4.781 | 3.2% | 3.7% | -1.0% | 5.0% | 1.250 | 1.034 |
| nz_fungal_networks_pv_m_5xi_u_n_18d_1_fr | fungal_networks | Biological | 1032 | 1252 | 1.933 | 1.977 | 2.068 | 2.510 | -10.9% | 1.8% | -11.6% | 2.9% | 1.262 | 1.019 |
| nz_garfield_citations_kohonen_fr | garfield_citations | Informational | 3704 | 12673 | 12.776 | 12.961 | 14.077 | 15.304 | 18.2% | 11.7% | 3.4% | 9.9% | 1.225 | 1.063 |
| nz_gb_public_transport_manchester_fr | gb_public_transport | Transportation | 10742 | 12275 | 7.054 | 7.339 | 7.382 | 8.697 | -4.6% | 0.7% | -2.8% | 0.7% | 1.234 | 1.020 |
| nz_genetic_multiplex_celegans_fr | genetic_multiplex | Biological | 3692 | 7650 | 14.001 | 14.135 | 15.500 | 16.410 | 24.0% | 17.2% | 7.6% | 13.2% | 1.197 | 1.063 |
| nz_gerstein_regulatory_ecoli_fr | gerstein_regulatory | Biological | 1373 | 2952 | 7.924 | 8.086 | 8.812 | 9.663 | 30.1% | 25.8% | 16.0% | 21.9% | 1.218 | 1.058 |
| nz_hint_interactomes_ecoli_binary_fr | hint_interactomes | Biological | 1358 | 2780 | 6.509 | 6.975 | 7.081 | 8.314 | 21.6% | 14.6% | 9.9% | 13.1% | 1.305 | 1.051 |
| nz_human_brains_nkienh_0158411_1_dti_ds01216_fr | human_brains | Biological | 921 | 11874 | 4.750 | 5.799 | 5.102 | 7.072 | 5.9% | 15.9% | -2.7% | 16.8% | 1.600 | 1.036 |
| nz_human_connectomes_multiscale_ul_21_layer0_fr | human_connectomes_multiscale | Biological | 1012 | 12004 | 5.721 | 5.905 | 6.543 | 7.219 | 21.5% | 20.1% | 7.5% | 16.4% | 1.291 | 1.062 |
| nz_human_interactomes_ndex_wright2025_ptmcode2_fr | human_interactomes_ndex | Biological | 5226 | 17334 | 13.023 | 13.275 | 14.129 | 15.976 | 10.5% | 7.1% | -1.1% | 5.3% | 1.243 | 1.054 |
| nz_humannet_v2_sc_lc_fr | humannet | Biological | 2577 | 23972 | 13.039 | 13.321 | 14.571 | 16.426 | 12.8% | 15.9% | 1.9% | 13.0% | 1.318 | 1.071 |
| nz_huri_lit_bm_fr | huri | Biological | 5582 | 12539 | 17.174 | 17.145 | 19.137 | 20.437 | 16.3% | 9.8% | 2.0% | 7.0% | 1.220 | 1.068 |
| nz_india_bus_routes_hyderabad_fr | india_bus_routes | Transportation | 1086 | 2953 | 6.217 | 6.455 | 6.975 | 7.897 | 25.9% | 19.1% | 14.7% | 16.4% | 1.271 | 1.054 |
| nz_iscas89_circuits_s5378_fr | iscas89_circuits | Technological | 2993 | 4391 | 5.996 | 6.100 | 6.440 | 7.271 | 12.6% | 5.7% | 1.1% | 5.2% | 1.227 | 1.039 |
| nz_itc99_b12_fr | itc99 | Technological | 1076 | 2093 | 3.832 | 3.925 | 4.275 | 4.923 | 8.6% | 11.8% | 3.7% | 13.3% | 1.271 | 1.044 |
| nz_jlaw_citegraph_laws_2026_10_03_fr | jlaw_citegraph | Informational | 8110 | 64991 | 20.894 | 21.074 | 23.049 | 25.943 | 12.3% | 13.6% | 1.4% | 9.7% | 1.279 | 1.066 |
| nz_kegg_metabolic_lin_fr | kegg_metabolic | Biological | 935 | 2598 | 6.257 | 7.504 | 6.823 | 8.659 | 20.0% | 14.3% | 5.5% | 13.0% | 1.355 | 1.050 |
| nz_lightning_network_2023_07_16_geo | lightning_network | Economic | 3477 | 20971 | 21.586 | 20.492 | 25.158 | 23.090 | -2.2% | 65.5% | -1.0% | 58.4% | 1.081 | 1.031 |
| nz_malaria_genes_hvr_6_fr | malaria_genes | Biological | 291 | 3251 | 3.684 | 5.007 | 3.902 | 6.220 | -4.8% | 19.7% | -10.5% | 19.6% | 1.718 | 1.029 |
| nz_matpower_case3120sp_fr | matpower | Technological | 3120 | 3684 | 5.225 | 5.467 | 5.572 | 6.551 | 9.9% | 3.8% | 0.5% | 4.2% | 1.249 | 1.035 |
| nz_mist_ppi_fission_yeast_fr | mist | Biological | 3592 | 14558 | 15.487 | 15.452 | 17.005 | 18.717 | 19.8% | 16.1% | 5.6% | 12.2% | 1.242 | 1.065 |
| nz_obo_ontologies_uberon_2017_fr | obo_ontologies | Biological | 13905 | 31776 | 20.789 | 20.499 | 22.308 | 24.010 | -0.4% | 2.5% | -0.9% | 2.3% | 1.176 | 1.047 |
| nz_ocds_procurement_south_africa_143_fr | ocds_procurement | Economic | 7003 | 8058 | 12.695 | 12.594 | 13.753 | 14.829 | 22.9% | 13.2% | 3.1% | 8.0% | 1.166 | 1.049 |
| nz_parlnet_fr_an1988_fr | parlnet | Political | 300 | 6213 | 5.606 | 8.617 | 5.806 | 10.245 | -4.5% | 20.2% | -6.4% | 20.8% | 2.020 | 1.021 |
| nz_plant_hypocotyl_ara_col_1_fr | plant_hypocotyl | Biological | 2210 | 12188 | 4.198 | 4.339 | 4.615 | 5.264 | 19.3% | 11.2% | 6.1% | 8.5% | 1.247 | 1.045 |
| nz_pypsa_eur_grid_v0_4_geo | pypsa_eur_grid | Technological | 5853 | 7739 | 0.824 | 0.874 | 0.832 | 1.100 | -14.4% | 0.1% | -9.7% | 0.3% | 1.249 | 1.002 |
| nz_rocketfuel_routers_1221_fr | rocketfuel | Technological | 3515 | 4322 | 5.981 | 6.014 | 6.298 | 7.594 | 15.7% | 9.6% | 3.2% | 7.8% | 1.253 | 1.031 |
| nz_rt_retweets_oman_fr | rt_retweets | Social | 4904 | 6226 | 11.354 | 11.384 | 12.147 | 13.331 | 24.7% | 14.7% | 7.1% | 10.2% | 1.166 | 1.047 |
| nz_scn_functional_networks_scn5_fr | scn_functional_networks | Biological | 176 | 803 | 2.060 | 2.833 | 2.374 | 3.524 | -9.7% | 17.4% | -12.2% | 18.0% | 1.624 | 1.039 |
| nz_sep_hyperlinks_2007_spr_fr | sep_hyperlinks | Informational | 890 | 4847 | 5.954 | 7.045 | 6.688 | 7.999 | 28.1% | 18.7% | 13.4% | 17.0% | 1.369 | 1.061 |
| nz_software_callgraphs_xmms_fr | software_callgraphs | Technological | 971 | 1802 | 2.836 | 3.098 | 3.055 | 3.978 | -3.6% | 9.8% | -14.3% | 8.4% | 1.287 | 1.024 |
| nz_software_dependencies_jung_c_fr | software_dependencies | Technological | 879 | 2047 | 2.541 | 2.854 | 2.792 | 3.917 | -12.2% | 12.0% | -21.6% | 9.8% | 1.416 | 1.020 |
| nz_spanish_highschools_1_fr | spanish_highschools | Social | 409 | 6509 | 4.485 | 5.572 | 5.122 | 6.950 | 22.4% | 26.3% | 4.6% | 21.4% | 1.615 | 1.069 |
| nz_tntp_chicago_sketch_fr | tntp | Transportation | 933 | 1475 | 0.562 | 0.527 | 0.599 | 1.013 | -19.9% | 0.5% | -18.6% | 0.5% | 1.266 | 1.013 |
| nz_tree_of_life_105559_fr | tree-of-life | Biological | 574 | 2404 | 2.505 | 2.639 | 2.632 | 3.886 | -12.4% | 8.4% | -16.5% | 6.6% | 1.492 | 1.017 |
| nz_ugandan_village_friendship_16_fr | ugandan_village | Social | 372 | 1372 | 5.531 | 7.294 | 6.175 | 7.501 | 22.8% | 21.7% | 12.4% | 20.1% | 1.418 | 1.061 |
| nz_urban_streets_richmond_fr | urban_streets | Transportation | 697 | 1084 | 0.518 | 0.486 | 0.566 | 0.830 | -20.7% | 0.4% | -20.0% | 0.9% | 1.250 | 1.014 |
| nz_us_agencies_newhampshire_fr | us_agencies | Social | 644 | 4525 | 7.363 | 10.341 | 7.945 | 10.710 | 13.8% | 26.3% | 6.6% | 23.7% | 1.520 | 1.059 |
| nz_us_congress_h104_fr | us_congress | Social | 445 | 62154 | 10.604 | 14.018 | 11.649 | 15.160 | -4.0% | 24.8% | -8.7% | 18.8% | 1.716 | 1.079 |
| nz_us_rollcall_h51_fr | us_rollcall | Social | 348 | 59767 | 10.415 | 14.443 | 11.124 | 15.793 | -14.9% | 15.3% | -18.4% | 17.7% | 1.624 | 1.088 |
| nz_utah_schools_mid1_day2_1m_fr | utah_schools | Social | 590 | 15480 | 8.980 | 11.860 | 10.082 | 12.470 | -0.6% | 24.3% | -3.3% | 23.4% | 1.552 | 1.088 |
| nz_virus_host_db_release_91_fr | virus_host_db | Biological | 6696 | 8353 | 8.070 | 8.238 | 8.675 | 9.648 | 9.1% | 10.4% | -3.0% | 6.3% | 1.142 | 1.037 |
| nz_webkb_webkb_cornell_cocite_fr | webkb | Informational | 346 | 13416 | 5.903 | 7.965 | 6.484 | 10.190 | 15.9% | 29.8% | 8.7% | 28.5% | 1.903 | 1.056 |
| nz_wiki_talk_br_fr | wiki_talk | Social | 1021 | 2314 | 6.273 | 6.402 | 7.058 | 7.294 | 29.3% | 36.3% | 17.2% | 31.2% | 1.140 | 1.059 |
| nz_yeast_interactome_ccsb_ccsb_yi1_fr | yeast_interactome_ccsb | Biological | 964 | 1487 | 3.738 | 4.140 | 4.087 | 5.134 | 4.4% | 8.7% | -7.2% | 7.1% | 1.272 | 1.029 |
| nz_aminer_social_influence_coauthors_t131_sub0_fr | aminer_social_influence | Social | 554 | 1238 | 2.395 | 2.777 | 2.538 | 3.753 | -5.8% | 8.0% | -10.4% | 8.3% | 1.471 | 1.023 |
| nz_austria_comorbidity_icd_female_2007_2008_fr | austria_comorbidity | Biological | 323 | 1850 | 3.728 | 5.376 | 4.139 | 5.691 | 4.7% | 23.4% | -2.2% | 23.6% | 1.572 | 1.038 |
| nz_biogrid_middle_east_respiratory_syndrome_related_coronavirus_fr | biogrid | Biological | 993 | 1062 | 5.409 | 8.533 | 5.713 | 8.432 | -0.4% | 23.9% | -16.9% | 18.0% | 1.323 | 1.023 |
| nz_bioplex_hct116_2021_05_fr | bioplex | Biological | 2761 | 4128 | 8.476 | 8.729 | 9.227 | 10.142 | 26.2% | 16.9% | 10.6% | 13.2% | 1.207 | 1.050 |
| nz_board_directors_net1m_2004_09_01_fr | board_directors | Social | 437 | 1852 | 1.097 | 1.231 | 1.170 | 1.940 | -39.4% | 21.1% | -43.7% | 17.1% | 1.610 | 1.008 |
| nz_celegans_2019_male_gap_junction_corrected_fr | celegans_2019 | Biological | 484 | 1597 | 3.105 | 4.281 | 3.295 | 5.171 | -5.4% | 7.0% | -9.3% | 6.3% | 1.669 | 1.023 |
| nz_cptond_china_transit_chongzuo_bus_geo | cptond_china_transit | Transportation | 905 | 1278 | 1.506 | 1.442 | 1.517 | 1.761 | -13.3% | 4.6% | -7.3% | 4.6% | 1.392 | 1.001 |
| nz_ego_social_gplus_117503822947457399073_fr | ego_social | Social | 301 | 11279 | 6.200 | 9.213 | 6.639 | 9.993 | 5.9% | 27.0% | -0.2% | 25.7% | 1.847 | 1.041 |
| nz_faculty_hiring_us_field_biomedical_engineering_fr | faculty_hiring_us | Economic | 437 | 1831 | 5.274 | 7.942 | 5.992 | 8.705 | 30.0% | 35.6% | 26.4% | 35.6% | 1.792 | 1.061 |
| nz_fedivertex_lemmy_cross_instance_2025_07_fr | fedivertex | Social | 88 | 1591 | 3.427 | 5.479 | 3.782 | 5.706 | 3.3% | 32.9% | -3.9% | 32.6% | 2.063 | 1.067 |
| nz_fullerene_structures_c720_fr | fullerene_structures | Chemical | 720 | 1080 | 0.955 | 0.975 | 1.041 | 1.392 | -24.0% | -0.0% | -23.2% | 0.6% | 1.286 | 1.018 |
| nz_fungal_networks_pv_m_i_4r_u_n_35d_3_fr | fungal_networks | Biological | 760 | 852 | 0.496 | 0.420 | 0.508 | 1.029 | -36.3% | 0.8% | -39.5% | 1.1% | 1.397 | 1.005 |
| nz_gerstein_regulatory_ecoli_2006_fr | gerstein_regulatory | Biological | 970 | 1849 | 3.973 | 4.472 | 4.293 | 5.704 | 0.5% | 22.6% | -15.3% | 18.2% | 1.280 | 1.029 |
| nz_hint_interactomes_worm_cocomplex_fr | hint_interactomes | Biological | 2398 | 2888 | 15.856 | 15.311 | 17.641 | 17.565 | 31.3% | 35.0% | 12.6% | 25.5% | 1.111 | 1.050 |
| nz_human_brains_hnu1_0025455_4_dti_ds00446_fr | human_brains | Biological | 394 | 5332 | 3.349 | 4.107 | 3.751 | 4.958 | 22.0% | 21.5% | 12.2% | 20.2% | 1.447 | 1.061 |
| nz_human_connectomes_multiscale_hcp_39_layer1_fr | human_connectomes_multiscale | Biological | 462 | 16844 | 6.415 | 8.038 | 7.294 | 8.941 | 11.4% | 21.3% | -2.6% | 19.2% | 1.481 | 1.088 |
| nz_human_interactomes_ndex_wright2023_bmi_human_specific_fr | human_interactomes_ndex | Biological | 910 | 10470 | 7.713 | 10.849 | 8.253 | 11.940 | 4.8% | 17.9% | -0.3% | 18.0% | 1.651 | 1.039 |
| nz_humannet_v2_sc_ts_fr | humannet | Biological | 168 | 970 | 2.303 | 2.761 | 2.477 | 3.845 | -14.4% | 24.9% | -25.9% | 22.8% | 1.674 | 1.027 |
| nz_iscas89_circuits_s838_1_fr | iscas89_circuits | Technological | 512 | 819 | 1.397 | 1.377 | 1.530 | 2.010 | -16.1% | 5.5% | -16.6% | 7.5% | 1.313 | 1.023 |
| nz_itc99_b11_opt_c_fr | itc99 | Technological | 579 | 1109 | 3.265 | 3.739 | 3.616 | 4.462 | 11.7% | 10.8% | 7.8% | 12.7% | 1.344 | 1.040 |
| nz_kegg_metabolic_spm_fr | kegg_metabolic | Biological | 765 | 1930 | 5.300 | 6.528 | 5.872 | 7.627 | 23.9% | 19.5% | 12.6% | 17.8% | 1.406 | 1.053 |
| nz_malaria_genes_hvr_2_fr | malaria_genes | Biological | 112 | 743 | 1.716 | 2.197 | 1.915 | 2.981 | -13.0% | 23.8% | -21.2% | 25.1% | 1.626 | 1.030 |
| nz_matpower_case2383wp_fr | matpower | Technological | 2383 | 2886 | 4.542 | 4.680 | 4.889 | 5.605 | 7.9% | 4.6% | 1.1% | 5.5% | 1.230 | 1.034 |
| nz_obo_ontologies_hpo_2024_fr | obo_ontologies | Biological | 19025 | 23383 | 11.581 | 11.724 | 12.236 | 13.939 | -3.6% | 2.1% | -3.1% | 1.6% | 1.215 | 1.027 |
| nz_openstreetmap_12_fl_tracts_street_networks_12031016804_fr | openstreetmap | Transportation | 435 | 466 | 0.425 | 0.373 | 0.444 | 0.833 | -31.3% | 0.0% | -32.6% | 0.3% | 1.329 | 1.006 |
| nz_parlnet_se1994_fr | parlnet | Political | 398 | 3709 | 4.128 | 5.162 | 4.682 | 6.275 | 13.7% | 24.7% | -2.0% | 22.6% | 1.534 | 1.060 |
| nz_plant_hypocotyl_ara_ler_3_fr | plant_hypocotyl | Biological | 1972 | 10524 | 3.713 | 3.852 | 4.031 | 4.714 | 18.2% | 9.5% | 5.7% | 7.7% | 1.255 | 1.040 |
| nz_rocketfuel_routers_3967_fr | rocketfuel | Technological | 424 | 891 | 1.493 | 1.520 | 1.634 | 2.470 | -22.5% | 13.2% | -28.5% | 13.6% | 1.406 | 1.019 |
| nz_rt_retweets_israel_fr | rt_retweets | Social | 3698 | 4164 | 7.296 | 7.281 | 7.805 | 9.385 | 17.9% | 11.2% | 4.2% | 9.4% | 1.282 | 1.038 |
| nz_sep_hyperlinks_2004_fall_fr | sep_hyperlinks | Informational | 597 | 2405 | 4.310 | 5.109 | 4.827 | 5.980 | 21.8% | 16.2% | 8.4% | 14.8% | 1.404 | 1.051 |
| nz_software_dependencies_sjbullet_fr | software_dependencies | Technological | 249 | 802 | 2.365 | 3.111 | 2.570 | 3.791 | 10.4% | 15.1% | 2.3% | 14.5% | 1.461 | 1.033 |
| nz_tntp_berlin_mitte_prenzlauerberg_friedrichshain_fr | tntp | Transportation | 974 | 1611 | 0.731 | 0.654 | 0.786 | 1.137 | -30.0% | 1.0% | -32.2% | 1.1% | 1.344 | 1.014 |
| nz_tree_of_life_680646_fr | tree-of-life | Biological | 387 | 1338 | 2.143 | 2.185 | 2.286 | 3.165 | -9.9% | 11.8% | -18.3% | 9.2% | 1.382 | 1.022 |
| nz_us_agencies_connecticut_fr | us_agencies | Social | 605 | 2851 | 6.242 | 8.030 | 6.658 | 8.688 | 21.2% | 24.9% | 8.6% | 22.8% | 1.412 | 1.050 |
| nz_us_congress_h99_fr | us_congress | Social | 443 | 49764 | 9.765 | 12.880 | 10.691 | 13.851 | -12.6% | 22.3% | -17.2% | 18.5% | 1.602 | 1.075 |
| nz_us_rollcall_h44_fr | us_rollcall | Social | 308 | 46723 | 9.733 | 12.959 | 10.114 | 14.479 | -5.7% | 17.7% | -16.5% | 16.2% | 1.646 | 1.073 |
| nz_virus_host_db_release_86_fr | virus_host_db | Biological | 5647 | 6858 | 8.102 | 8.167 | 8.834 | 10.162 | 9.5% | 9.4% | -3.6% | 6.6% | 1.211 | 1.037 |
| nz_aminer_social_influence_citations_t24_fr | aminer_social_influence | Social | 1350 | 4055 | 5.793 | 6.022 | 6.403 | 7.414 | 21.1% | 14.5% | 9.7% | 13.1% | 1.287 | 1.054 |
| nz_austria_comorbidity_raw_icd_male_50_59_2005_2006_fr | austria_comorbidity | Biological | 544 | 8854 | 6.753 | 9.126 | 7.228 | 9.863 | 8.8% | 32.1% | 4.2% | 29.6% | 1.536 | 1.042 |
| nz_biogrid_rat_fr | biogrid | Biological | 2989 | 5870 | 12.943 | 13.314 | 14.312 | 15.327 | 25.1% | 17.5% | 7.9% | 12.6% | 1.201 | 1.061 |
| nz_bioplex_1_0_293t_directed_fr | bioplex | Biological | 7616 | 23715 | 20.304 | 20.307 | 22.348 | 23.488 | 12.2% | 10.0% | 0.4% | 7.1% | 1.185 | 1.072 |
| nz_board_directors_net1m_2008_10_01_fr | board_directors | Social | 851 | 2664 | 1.385 | 1.327 | 1.518 | 2.133 | -22.8% | 20.8% | -29.9% | 18.8% | 1.365 | 1.013 |
| nz_celegans_2019_hermaphrodite_chemical_corrected_fr | celegans_2019 | Biological | 446 | 4172 | 4.470 | 5.561 | 4.923 | 6.526 | 7.0% | 19.1% | -8.0% | 19.1% | 1.502 | 1.042 |
| nz_cptond_china_transit_jiangmen_bus_geo | cptond_china_transit | Transportation | 3668 | 4949 | 0.808 | 0.769 | 0.813 | 1.002 | -36.6% | 0.5% | -24.4% | 0.8% | 1.357 | 1.001 |
| nz_ego_social_gplus_102778563580121606331_fr | ego_social | Social | 1371 | 41123 | 10.513 | 11.229 | 11.811 | 13.760 | 15.8% | 26.9% | 4.5% | 23.2% | 1.404 | 1.065 |
| nz_faculty_hiring_us_field_computer_science_fr | faculty_hiring_us | Economic | 623 | 4819 | 6.961 | 10.097 | 7.683 | 11.036 | 26.8% | 36.4% | 24.7% | 35.8% | 1.839 | 1.054 |
| nz_fedivertex_peertube_follow_2026_03_fr | fedivertex | Social | 1544 | 46652 | 15.800 | 14.728 | 17.897 | 18.297 | 18.1% | 28.2% | 4.3% | 25.4% | 1.158 | 1.052 |
| nz_fullerene_structures_c3840_fr | fullerene_structures | Chemical | 3840 | 5760 | 5.186 | 5.324 | 5.549 | 6.303 | 9.1% | 4.6% | -0.1% | 5.2% | 1.223 | 1.034 |
| nz_fungal_networks_pv_m_i_u_hf_18d_3_fr | fungal_networks | Biological | 1281 | 1712 | 2.766 | 2.740 | 2.954 | 3.504 | -5.1% | 3.3% | -6.3% | 4.9% | 1.258 | 1.025 |
| nz_gerstein_regulatory_human_fr | gerstein_regulatory | Biological | 3084 | 6839 | 13.104 | 13.013 | 14.352 | 14.997 | 36.1% | 31.9% | 17.4% | 22.9% | 1.168 | 1.065 |
| nz_hint_interactomes_yeast_binary_fr | hint_interactomes | Biological | 5341 | 24782 | 18.436 | 18.670 | 20.576 | 22.427 | 14.6% | 12.5% | 2.4% | 10.1% | 1.271 | 1.074 |
| nz_human_brains_hnu1_0025450_2_dti_talairach_fr | human_brains | Biological | 949 | 22091 | 6.580 | 7.967 | 7.370 | 9.656 | 20.4% | 23.7% | 7.5% | 22.4% | 1.508 | 1.060 |
| nz_human_connectomes_multiscale_hcp_41_layer0_fr | human_connectomes_multiscale | Biological | 1014 | 35161 | 8.600 | 8.820 | 9.877 | 10.192 | 16.0% | 19.2% | 5.3% | 17.4% | 1.239 | 1.087 |
| nz_human_interactomes_ndex_wright2025_pips_fr | human_interactomes_ndex | Biological | 5102 | 36698 | 13.814 | 14.660 | 15.007 | 18.179 | 11.5% | 11.0% | 0.9% | 9.0% | 1.372 | 1.050 |
| nz_humannet_v2_dp_fr | humannet | Biological | 3886 | 25683 | 3.880 | 3.802 | 4.035 | 5.587 | -7.3% | 8.9% | -11.4% | 8.0% | 1.667 | 1.013 |
| nz_iscas89_circuits_s15850_1_fr | iscas89_circuits | Technological | 10056 | 13863 | 10.355 | 10.449 | 10.858 | 12.336 | -2.9% | 0.6% | -1.6% | 0.5% | 1.207 | 1.027 |
| nz_itc99_b20_opt_c_fr | itc99 | Technological | 12984 | 26961 | 15.405 | 15.276 | 16.743 | 17.707 | 3.6% | 2.8% | -1.2% | 2.4% | 1.161 | 1.055 |
| nz_kegg_metabolic_vch_fr | kegg_metabolic | Biological | 1378 | 3863 | 8.781 | 8.968 | 9.749 | 10.688 | 28.6% | 21.5% | 14.6% | 17.0% | 1.240 | 1.061 |
| nz_malaria_genes_hvr_9_fr | malaria_genes | Biological | 297 | 7562 | 4.606 | 6.064 | 5.203 | 7.301 | 17.6% | 36.1% | 6.8% | 33.4% | 1.729 | 1.067 |
| nz_matpower_case6495rte_fr | matpower | Technological | 6495 | 8084 | 6.981 | 7.164 | 7.446 | 8.596 | 10.3% | 3.7% | -3.3% | 2.8% | 1.233 | 1.034 |
| nz_obo_ontologies_go_2007_fr | obo_ontologies | Biological | 14306 | 25618 | 14.677 | 14.648 | 15.872 | 17.053 | 5.3% | 3.2% | -1.9% | 2.6% | 1.173 | 1.051 |
| nz_parlnet_it_ca2006_fr | parlnet | Political | 619 | 12766 | 6.634 | 8.773 | 7.468 | 9.858 | 9.8% | 26.8% | -3.0% | 24.6% | 1.575 | 1.063 |
| nz_plant_hypocotyl_ara_laterne_1_fr | plant_hypocotyl | Biological | 2712 | 15617 | 4.299 | 4.468 | 4.625 | 5.490 | 15.5% | 6.6% | 1.8% | 4.7% | 1.259 | 1.041 |
