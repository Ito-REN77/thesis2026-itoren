# 29 結果の良かったデータで m と R を見直す

## 何をしたか
27・28 の 103 個のデータで指標を計算し、提案手法（論文の値）が CUBu に最も差をつけたデータを探した。上位 7 個で質量 m と届く範囲 R を振り、最も良かった組を全データと airlines で論文の値と比べた。論文には使わない（パラメータは airlines だけで決めるため。CLAUDE.md の 5）。

- 全データの指標: `python experiments/explore_tools/eval_large.py <データ名…>`（結果は `results/explore_eval/large/<name>.eval.json`）
- 振る: `strong_full.py run/eval/table/fig --set 29`、`--set 29b`、`--set 29c`
- 表: [29_best_tuning_tables.md](29_best_tuning_tables.md)（1 回目）、[29_best_tuning_tables_b.md](29_best_tuning_tables_b.md)（2 回目）、[29_best_tuning_all.md](29_best_tuning_all.md)（全データ。`table29.py` が作る）
- 図: [figures/29b_brightkite_us_northeast_fine.png](figures/29b_brightkite_us_northeast_fine.png)、[figures/29b_flywire_100.png](figures/29b_flywire_100.png)（2 回目の全組）、[figures/29c_brightkite_us_northeast_fine.png](figures/29c_brightkite_us_northeast_fine.png)、[figures/29c_airlines.png](figures/29c_airlines.png)、[figures/29c_divvy_10.png](figures/29c_divvy_10.png)

## なぜ
伊藤が「これらから一番いい結果を模索してそれを改良」と指示した。

## 手順と結果
1. 103 個で、提案手法の VCC と CUBu の VCC の比を並べた。比が小さかったのは、米国北東部のチェックイン（Brightkite、Gowalla）、Gowalla の Texas とドイツ、FlyWire（シナプス 100 個以上）、Gnutella だった。この中から 7 個を選んだ（brightkite_us_northeast_fine, brightkite_us_northeast, gowalla_us_northeast, gowalla_texas, flywire_100, gowalla_germany_fine, p2p_gnutella25_fr）。
2. 1 回目（set 29）は m を 4d〜64d、R を 0.2d〜0.8d で振った。7 個すべてで m4_R0.8 の VCC が最も低かった。これは振った範囲の端だった。
3. 2 回目（set 29b）は m を 0.5d〜4d、R を 0.8d〜3.2d で振った。R を大きくするほど VCC は下がる。一方で、R = 3.2d では Ink が負になり、凸包の外に出る曲線が増え、図では大きな輪が外へ広がった。VCC、Ink、長さ、凸包の外、図を合わせて m1_R1.6 を選んだ。
4. 3 回目（set 29c）は、m1_R1.6 を 27・28 の全データ（103 個）と airlines で走らせ、論文の値と比べた（[29_best_tuning_all.md](29_best_tuning_all.md) の上の要約）。
   - VCC は 104 個すべてで論文の値より低く、すべてで直線と CUBu より低かった。
   - 同じ長さだけ外へ膨らませた線より VCC が低いことも、104 個すべてで成り立った。
   - 一方で、Ink の中央値は下がり、凸包の外に 3% 以上出るデータが増えた。

## 確かめたこと
- 図で見ると、良いデータと悪いデータがはっきり分かれる。
  - brightkite_us_northeast_fine などの密なチェックインでは、曲線はノードの範囲にとどまり、輪の形もはっきりする（凸包の外は 0.1% 程度）。
  - airlines では、曲線がレイアウトの外を大きく回った（凸包の外が 14.8% から 36.3% に増え、Ink は負）。自転車シェアのしきい値の高いもの（divvy_10 など）と郡の通勤でも、同じように外へ出た。
- このため、VCC が下がったデータの一部は、曲線が外の何もないところを通ったために交差が減っただけである。VCC だけでは良し悪しを決められない。
- 27・28 の一覧で、2 つのデータ名がつながって読まれ、commute_5 と gowalla_us_northeast_fine が評価から漏れていた（名前の一覧のファイルの最後に改行がなかったため）。後から 2 つを足して評価した。

## 問題
- m1_R1.6 は、エッジが長く、間に空いた場所があるデータ（airlines、しきい値の高い自転車シェア、通勤）では、曲線が外へ逃げる。論文の値の代わりにはならない。
- Ink は、描く範囲を全曲線に合わせて決めるので、表によって値が少しずれる（21 から同じ）。

## 判断してほしいこと
- 密なチェックインのようなデータに限って m1_R1.6 を見せる価値があるか。論文の値は airlines で決めるので、論文に入れるなら airlines での見直しが要る（airlines では m1_R1.6 は外へ逃げる）。
