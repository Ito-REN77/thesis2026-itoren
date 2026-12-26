# 30 傾向から良いデータを探して試す

## 何をしたか
29 までの 104 個のデータで、データの形の特徴量と提案手法の結果の関係を調べた。その傾向に合うデータを 28 個作り、CUBu、論文の値（m = 64d, R = 0.2d）、29 で選んだ値（m = 1d, R = 1.6d）で束ねて比べた。論文には使わない（論文のパラメータは airlines だけで決める）。

- 特徴量と相関: `python experiments/explore_tools/features30.py <データ名…>` → [30_features_tables.md](30_features_tables.md)
- データを作る: `experiments/explore_tools/make_more3.py`（新しい入手はなし。external/datasets/ の元データから作る）
- 束ねる・評価: `strong_full.py run/eval/table/fig --set 30` → [30_new_data_tables.md](30_new_data_tables.md)
- 新しいデータの特徴量と結果: `features30.py --new <データ名…>` → [30_new_data_features.md](30_new_data_features.md)
- 図: [figures/30_brightkite_us_east_fine.png](figures/30_brightkite_us_east_fine.png)、[figures/30_gowalla_us_northeast_xfine.png](figures/30_gowalla_us_northeast_xfine.png)、[figures/30_flywire_pos_50.png](figures/30_flywire_pos_50.png)、[figures/30_flywire_top_100.png](figures/30_flywire_top_100.png)
- 番号つきの一覧（論文の値。名前は伏せた）: [figures/30_gallery_1.png](figures/30_gallery_1.png) 〜 [figures/30_gallery_4.png](figures/30_gallery_4.png)、対応は [30_gallery_key.md](30_gallery_key.md)

## なぜ
伊藤が「これらの傾向からいいデータを探して実験して」と指示した。

## 傾向（104 個）
特徴量は、ノードの最近傍距離の中央値 d を単位にした。CUBu に対する VCC の比と最も強く相関したのは、エッジの長さの 90 パーセンタイル（len_p90）だった。次が、直線のエッジの中点から最も近いノードまでの距離（mid_med）である。エッジの長さの中央値も同じ向きだった。どれも、値が大きいほど提案手法が CUBu より良い。

- 良いデータ: ノードが実際の位置に密にあり、エッジがノードの間隔よりずっと長い（チェックイン、FlyWire、Gnutella）。
- 悪いデータ: エッジが近くのノードどうしだけを結ぶ（自転車シェア、次数の高い社会ネットワーク）。

## 作ったデータ（28 個）
| 種類 | データ |
|---|---|
| Gowalla | 米国東部（0.1°, 0.05°）、北東部（0.025°）、California、Florida、五大湖、南東部、Sweden、Benelux（0.05°）、ドイツ・英国・Texas（0.025°） |
| Brightkite | 米国東部（0.1°, 0.05°）、北東部（0.025°）、California、Florida、五大湖（0.05°） |
| FlyWire | 正面から（細胞体の位置、シナプス 70, 150, 200, 300 個以上）、上から（細胞体の x と z、50, 100, 200）、神経の代表点（pos_x, pos_y、50, 100, 200） |

## 結果
数値は [30_new_data_features.md](30_new_data_features.md) の上の要約と表にある。
- 論文の値のままでも、28 個すべてで VCC が CUBu より低かった。CUBu に対する比の中央値は、29 までの 104 個より小さい。傾向から選んだデータは、実際に提案手法に向いていた。
- 最も良かったのは、米国北東部と東部のチェックイン（Brightkite、Gowalla）だった。29 までの最上位と同じ種類である。
- m1_R1.6 は、28 個すべてで論文の値より VCC が低かった。ただし、凸包の外に 3% を超えて出るデータもあった（California と Florida のチェックイン、FlyWire の一部）。海に面した地域や、ノードの範囲の端にエッジが集まるデータである。
- 図では、brightkite_us_east_fine の m1_R1.6 が、都市の間を結ぶ太い流れと、都市のまわりの輪の両方をはっきり見せた。

## 確かめたこと
- FlyWire の上からの図は、初めは縦に極端につぶれ、凸包の外が大きくなった。座標の単位が x と y は 4 nm、z は 40 nm（FlyWire のボクセル）だったためである。z を 10 倍して作り直し、走らせ直した。表と図は作り直した後のもの。
- 番号つきの一覧は、論文の値の出力を使った。`strong_full.py` の m64_R0.2_rect は `fermat_grid_gpu.PAPER` と同じ設定（PAPER の値を表示して確かめた）なので、`<name>.ours.npy` として写して gallery.py に渡した。

## 問題
- m1_R1.6 は、エッジがノードの範囲の端を通るデータで外へ出やすい。どのデータでも使える値ではない。

## 判断してほしいこと
- 一覧（30_gallery_*）から気に入ったデータの番号を選んでほしい。
- 論文に、密なチェックイン（例: brightkite_us_east_fine）のような例を足すか。
