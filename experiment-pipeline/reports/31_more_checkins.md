# 31 傾向に合うデータをさらに 50 個

## 何をしたか
30 の傾向（実際の位置を持ち、ノードが密で、エッジがノードの間隔より十分長い）に合うデータを、さらに 50 個作った。CUBu、論文の値（m = 64d, R = 0.2d）、29 で選んだ値（m = 1d, R = 1.6d）で束ねて比べた。論文には使わない。

- データを作る: `experiments/explore_tools/make_more4.py`（新しい入手はなし）
- 束ねる・評価: `strong_full.py run/eval/table --set 31` → [31_more_data_tables.md](31_more_data_tables.md)
- 特徴量と結果: `features30.py --new --tag 31 <データ名…>` → [31_new_data_features.md](31_new_data_features.md)
- 番号つきの一覧（論文の値。名前は伏せた）: [figures/31_gallery_1.png](figures/31_gallery_1.png) 〜 [figures/31_gallery_7.png](figures/31_gallery_7.png)、対応は [31_gallery_key.md](31_gallery_key.md)

## なぜ
伊藤が「もう50個たのむ」と指示した。

## 作ったデータ（50 個）
| 種類 | 数 | データ |
|---|--:|---|
| Gowalla の都市（0.01°） | 12 | NYC, Bay Area, LA, Chicago, Boston, DC, Stockholm, London, Austin, Dallas, Houston, Seattle |
| Gowalla の地域 | 14 | New England, Mid-Atlantic, Upper Midwest, Pacific NW, Colorado, Arizona, Carolinas, Georgia, Ohio Valley, Denmark, 北欧, Austria–Switzerland, Poland（0.05°）、Netherlands（0.025°） |
| Gowalla の全体（0.1°） | 2 | 米国本土、欧州 |
| Brightkite | 14 | 都市 8 つ（NYC, Bay Area, LA, Chicago, Boston, DC, Denver, Seattle）、Colorado, New England, Mid-Atlantic, Pacific NW, 日本（関東〜関西、0.05°）、米国本土（0.1°） |
| FlyWire | 8 | 横から（細胞体の z と y、50, 100, 200）、神経の代表点を上から（pos_x と pos_z、50, 100, 200）、しきい値 30（上から、代表点） |

FlyWire の z は 10 倍した（x と y は 4 nm、z は 40 nm の単位。30 と同じ）。

## 結果
数値は [31_new_data_features.md](31_new_data_features.md) の上の要約と表にある。
- 論文の値で、50 個中 47 個の VCC が CUBu より低かった。CUBu に対する比の中央値は、29 までの 104 個より小さく、30 の 28 個より大きい。
- 良かったのは、米国全体の Brightkite、Mid-Atlantic、欧州全体と米国全体の Gowalla、Bay Area だった。広い範囲を細かいマスで分け、ノードが多いものである。
- CUBu に負けた 3 個（London, DC, Arizona）は、エッジが 1000 本前後と少ない。都市のデータは、マスを 0.01° にしてもノードが数百にとどまるものが多かった。
- m1_R1.6 は、50 個すべてで論文の値より VCC が低かった。凸包の外に 3% を超えて出るデータは 17 個あった。

## 確かめたこと
- 走らせている途中でセッションが終わり、48 個で止まった。`strong_full.py run` に、出力と記録が両方あるものを飛ばす処理を足し、残りの 2 個（flywire_top_30 の m1_R1.6、flywire_pos_30）を走らせた。
- flywire_top_30 の論文の値は 4387 秒かかった。ほかの FlyWire より大幅に長い。同じ時間に GPU を使う別のプログラムが動いていた可能性があるが、確かめていない。

## 問題
- 都市単位のデータは小さく、傾向に合うとは言いにくい。次に増やすなら、広い範囲を細かく分けたものがよい。

## 判断してほしいこと
- 一覧（31_gallery_*）から気に入ったデータの番号を選んでほしい。
