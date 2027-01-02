# eb の Ink を解像度 500 と 1000 で（experiments/explore_tools/ink37.py が作る）

直線に対するインクの減り。大きいほど良い。しきい値 50（評価と同じ）。

| データ | 描画 | Ink 500 | Ink 1000 |
|---|---|--:|--:|
| airlines | m64_R0.2_rect | 17.1% | 30.2% |
|  | cubu | 46.6% | 53.8% |
| eurosis | m64_R0.2_rect | 6.7% | 22.2% |
|  | cubu | 23.0% | 28.0% |
| migration | m64_R0.2_rect | 2.2% | 20.3% |
|  | cubu | 30.6% | 39.0% |
| census_migration_1 | m64_R0.2_rect | -9.6% | -9.4% |
|  | cubu | 16.5% | 17.2% |
| airtraffic | m64_R0.2_rect | -1.2% | 7.1% |
|  | cubu | 41.3% | 47.3% |
| amazon200k | m64_R0.2_rect | -0.4% | -0.9% |
|  | cubu | 0.3% | 0.4% |
| panama | m64_R0.2_rect | -0.6% | -1.1% |
|  | cubu | -0.6% | -0.9% |
| wiki-Vote | m64_R0.2_rect | -5.5% | 2.4% |
|  | cubu | 7.9% | 10.0% |
| facebook_combined_fr | m64_R0.2_rect | -2.9% | 0.9% |
|  | cubu | 17.3% | 19.5% |
| lastfm_asia_fr | m64_R0.2_rect | 0.6% | 13.0% |
|  | cubu | 6.0% | 8.3% |
| eb_yeast_fr | m64_R0.2_rect | 9.7% | 24.3% |
|  | cubu | 13.3% | 16.4% |
| eb_net50_fr | m64_R0.2_rect | -0.3% | 1.5% |
|  | cubu | 29.7% | 34.8% |
| eb_net100_fr | m64_R0.2_rect | -0.7% | -0.4% |
|  | cubu | 17.1% | 23.2% |
| eb_us_flights | m64_R0.2_rect | 14.9% | 31.7% |
|  | cubu | 41.1% | 51.1% |
| eb_metro_berlin | m64_R0.2_rect | -17.8% | -18.9% |
|  | cubu | -0.1% | -1.0% |
| eb_us_migration | m64_R0.2_rect | 3.4% | 14.7% |
|  | cubu | 58.3% | 61.4% |
| eb_cubu_segmentation_lamp | m64_R0.2_rect | 12.7% | 25.3% |
|  | cubu | 64.8% | 73.8% |
| eb_cubu_us_counties_lamp | m64_R0.2_rect | 27.4% | 48.0% |
|  | cubu | 41.1% | 51.7% |
| eb_cubu_us_counties_lsp | m64_R0.2_rect | 10.6% | 27.7% |
|  | cubu | 40.4% | 48.0% |
| eb_noise | m64_R0.2_rect | 32.1% | 35.8% |
|  | cubu | 36.3% | 37.0% |
