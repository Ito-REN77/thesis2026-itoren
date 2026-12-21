# 21 大規模データで提案手法の GPU 版と CUBu を比べた

2026-12-22、伊藤の指示（「こころあたりのあるデータをとことん試したい」「gpu が必要になるくらい大規模なやつでたのむ」）。
論文、`fermat_grid_eb.py`、`results/runs`、`results/eval` は変えていない。パラメータはどちらの手法も airlines で決めた論文の値のまま。

## 結果
**数値はすべて [21_large_tables.md](21_large_tables.md)**（スクリプトが作る）。試したデータは、負けたものも含めて全部載せた。

1. **VCC**: 長いエッジが多いデータ（S-EPB 論文の引っ越し、航空、Gowalla、Amazon、Facebook、パナマ文書）では、提案手法が直線と CUBu の両方より低い。
   郡間の引っ越し（10 人以上と全件）、Wikipedia の投票、共著では、直線より高いが CUBu より低い。自転車シェアでは、直線より高く、CUBu にも負ける。
2. **分かれ目は、直線が通る領域の数**（`logs/21/why_large.log`）。直線が多くの領域を通るエッジでは、どのデータでも提案手法で VCC が減る。
   少ししか通らないエッジでは、ほとんどのデータで増える。避けるものが少ないのに回り道をするからと考えられる。CUBu にはこの傾向がない。
3. **Ink Reduction** はすべてのデータで CUBu のほうがよい。提案手法では、直線よりインクが増えるデータが多い。
4. **時間**: 提案手法の GPU 版は、エッジが約 27 万本のデータまで 1 分以内、約 112 万本のパナマ文書は約 13 分で終わる。CUBu はどのデータでも 1 秒かからない。
5. S-EPB 論文の引っ越しのデータでは、同じ長さだけ外へ膨らませた線のほうが VCC が低い。郡間の引っ越しも同じで、曲線の 1 割以上が凸包の外に出ている。

![米国の引っ越し](figures/21_migration.png)
![Gowalla 米国 0.25 度](figures/21_gowalla_us_0.25.png)
![Amazon の共同購入](figures/21_amazon200k.png)

ほかの図: [世界の航空](figures/21_airtraffic.png)、[郡間の引っ越し](figures/21_census_migration_100.png)、[Citi Bike](figures/21_citibike_30.png)、[Facebook](figures/21_facebook_combined.png)

## データ
作り方は `experiments/explore_tools/make_large.py`。元データと出力は git に入れていない（`external/datasets/`）。向きは捨て、重複したエッジは 1 本にした。

| データ | 入手元 | 位置 |
|---|---|---|
| 引っ越し、世界の航空、Amazon、パナマ文書 | S-EPB の著者の補足資料 https://osf.io/t4h6j | 元データの座標 |
| 郡間の引っ越し（2016–2020 年） | 米国国勢調査局 County-to-County Migration Flows | 郡の内部の点（同局 Gazetteer 2020）。米国本土だけ |
| Citi Bike（2024 年 1 月） | https://s3.amazonaws.com/tripdata/ | 駅の位置 |
| Capital Bikeshare（2024 年 10 月） | https://s3.amazonaws.com/capitalbikeshare-data/ | 駅の位置 |
| Gowalla | https://snap.stanford.edu/data/loc-Gowalla.html | 最も多くチェックインした地点。0.5 度か 0.25 度のマスごとに 1 ノード |
| Facebook、Wikipedia の投票、共著 | https://snap.stanford.edu/data/ | 位置がないので ForceAtlas2（networkx、500 反復）で配置 |

引っ越しと世界の航空は、ノード数とエッジ数が先行研究の値と一致した。

## GPU 版の変更
- 大きいグリッド（4096 を超える）では、場をノードの近くのブロックだけ持つ。離れた所は n = 1 とみなす。小さいデータで、元の方法と経路が一致することを確かめた。
- 作業用のメモリを 1 回だけ確保して使い回し、結果はバッチごとに CPU に移す。変更の前後で、d 以上離れた経路になったエッジはなかった（3 データで確認）。

## 確かめたこと
- `eval_large.py` は `evaluate.py` の関数を使い、並列に数える。eurosis で論文の評価とほぼ同じ値になった（`logs/21/eval_check.log`）。

## 問題
- パナマ文書では、CUBu の出力の大半が直線のままだった（`logs/21/cubu_panama.log`）。画像 1024 px では、多くのエッジが CUBu の点の間隔（15 px）より短いためと考えられる。
  画像を大きくすれば変わりうるが、試していない。この行を「CUBu に勝った」と読まないほうがよい。Amazon でも CUBu の変化は小さい。
- パナマ文書では、CUBu の出力のうち 2 本が空だったので、直線とみなした（`experiments/explore_tools/cubu_panama.py`）。時間は両手法とも 1 回だけの値。
- 曖昧さ（EPB の指標）は、この規模では計算が重いので測っていない。
- EPB と S-EPB は走らせていない。
- 自転車シェアと引っ越しは、残すエッジの下限（回数や人数）を変えた版が並んでいる。Gowalla も同じ元データから 4 つ作った。独立した 18 個のデータではない。
- 下限とマスの大きさは、結果を見る前に決めた。ただし、ここで結果を見たので、これから論文のテスト用データを選ぶなら「結果を見てから選んだ」ことになる。

## 判断してほしいこと
- 論文にデータを足すか。足すなら、S-EPB の論文と同じ引っ越しと世界の航空の 2 つを勧める。先行研究と同じデータなので、都合のよいものを選んだと言われにくい。
- 直線がほとんど領域を通らないエッジは束ねない、という変更を手法に加えるか（試していない）。
