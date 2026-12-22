# 22 特徴量で置いたグラフ 20 個で提案手法の GPU 版と CUBu を比べた

2026-12-22、伊藤の指示（amazon_photo.json を受け取って「もうちょい良いのなかった？ amazonphoto みたいなの」「20 個くらい試してそのままコミットして」）。
論文、`fermat_grid_eb.py`、`baselines/cubu_official.py`、`results/runs`、`results/eval` は変えていない。パラメータはどちらの手法も airlines で決めた論文の値のまま。

amazon_photo と同じく、ノードの位置を特徴量（単語、購入履歴など）から決め、エッジはあとから描くグラフを集めた。位置はエッジを見ずに決まるので、つながったノードが遠くに置かれることがあり、長いエッジが多い。

## 結果
**数値はすべて [22_feature_layout_tables.md](22_feature_layout_tables.md)**（`experiments/explore_tools/table_feat.py` が作る）。試したデータは全部載せた。

1. **VCC**: 20 個すべてで、提案手法が直線と CUBu の両方より低い。CUBu はすべてで直線より高い。21 の地理のデータや自転車シェアとは違い、負けたデータがない。
2. **膨らみとの比較**: 同じ長さだけ外へ膨らませた線より低いのは 20 個中 19 個。Wikipedia ワニだけは膨らみのほうがわずかに低い。
3. **Ink Reduction** はすべてで CUBu のほうがよい。提案手法では、約半数のデータで直線よりインクが増えた。
4. **見た目**: 提案手法は、クラスタの中に網の目を作り、クラスタの間のエッジは細い筋にまとまる。CUBu は、クラスタの間を太い幹でつなぎ、円弧状の大きな曲がりが出る。
   クラスタのはっきりしないレイアウト（Cora）では、提案手法の曲線はノードを避けて大きくくねる。
5. **時間**: CUBu はどれも 1 秒かからない。提案手法は、グリッドが大きいデータ（Deezer、Twitch ドイツ、Wikipedia ワニ、GitHub）で約 20 分から 40 分かかった。
   UMAP はノードを狭い範囲に密に置くので、最近傍の距離 d が小さくなり、グリッドが大きくなるためと考えられる。エッジの本数よりグリッドの大きさで時間が決まる。

![Amazon 写真（受け取った座標）](figures/22_amazon_photo.png)
![共著（計算機科学）](figures/22_coauthor_cs.png)
![Twitch 英国](figures/22_twitch_ENGB.png)
![Cora](figures/22_cora.png)

ほかの図: `reports/figures/22_*.png`（20 個すべて）。

## データ
作り方は `experiments/explore_tools/make_feat.py`。元データと出力は git に入れていない（`external/datasets/`）。向きは捨て、重複したエッジと自己ループは除いた。

位置の作り方（amazon_photo 以外）: 特徴量を TruncatedSVD で 64 次元にし（128 次元以下の密な特徴量はそのまま）、UMAP（n_neighbors 15、min_dist 0.1、cosine、random_state 1）で 2 次元にした。y は反転した。設定は結果を見る前に決め、変えていない。

| データ | 入手元 | 特徴量 |
|---|---|---|
| Amazon 写真（受け取った座標） | 伊藤から受け取った amazon_photo.json（UMAP の座標つき） | — |
| Amazon 写真（全体）、Amazon コンピュータ、共著（計算機科学、物理） | Shchur ら の gnn-benchmark https://github.com/shchur/gnn-benchmark | 商品レビューの単語、論文のキーワード |
| Cora、CiteSeer、PubMed | LINQS https://linqs-data.soe.ucsc.edu/public/ | 単語の有無、TF-IDF |
| Wiki-CS | https://github.com/pmernyei/wiki-cs-dataset | 記事の単語ベクトル（300 次元） |
| arXiv 引用（2018 年以降） | OGB ogbn-arxiv http://snap.stanford.edu/ogb/data/nodeproppred/arxiv.zip | 題名と要旨の単語ベクトル（128 次元） |
| GitHub、LastFM アジア、Deezer 欧州、Twitch 4 か国、Wikipedia 3 種 | SNAP の MUSAE https://snap.stanford.edu/data/ | 利用者や記事の属性の有無 |

arXiv は全体（117 万エッジ）では大きすぎるので、発表年が 2018 年以降の論文だけにした（エッジが 30 万本以下になる最初の年）。SNAP の Facebook（facebook_large）はリンク先が 404 だったので、代わりに Twitch スペインを入れた。

## 確かめたこと
- CUBu の出力の長さ比（曲線の長さ ÷ 直線の長さ）を全エッジで調べ、壊れた曲線（点が別のエッジにずれたもの）がないことを確かめた（共著（物理）以外の 19 個）。
- 評価は 21 と同じ `eval_large.py`、図は `fig_large.py`。

## 問題
- **共著（物理）では、CUBu の公式の実装の出力のうち 1 本が空になり**、次の行の最初の点もずれていた。21 のパナマ文書と同じく、空のエッジを直線とみなした（`cubu_panama.py` をデータ名を引数に取るようにした）。
  このデータでは CUBu の出力の 23% が 2 点以下（直線のまま）だった。パナマ文書と同じく、画像 1024 px では短いエッジが CUBu の点の間隔より短いためと考えられる。この行の CUBu は割り引いて読んだほうがよい。
- 同じ元データから作ったものが含まれる（Amazon 写真の 2 つ、Twitch の 4 つ、Wikipedia の 3 つ）。独立した 20 個のデータではない。
- amazon_photo の結果を見てから、似たデータを選んだ。論文のテスト用データとして使うなら「結果を見てから選んだ」ことになる。
- レイアウトは UMAP の乱数の種 1 つだけ。種を変えた場合は試していない。
- 時間は両手法とも 1 回だけの値。順に走らせ、ほかの重い処理とは重ねていない。
- **UMAP を入れるために `pip install umap-learn` をシステムの Python に入れたところ、NumPy が 1.26.4 から 2.4.6 に上がり、matplotlib が動かなくなった。** NumPy を 1.26.4 に戻した。
  そのため umap-learn 0.6.1 と tifffile は、pip から NumPy の版が合わないと警告される状態にある（umap-learn はレイアウトを作り終えたので、もう使わない）。umap-learn を消すかどうかは伊藤に任せる。
- 21 から保留にしている FlyWire（ダウンロード済み、未処理）と国勢調査の通勤・通学は、今回は手をつけていない。

## 判断してほしいこと
- 論文にこの種のデータを足すか。足すなら、先行研究でも広く使われている gnn-benchmark の共著（計算機科学）か Amazon 写真（全体）を勧める。グラフ機械学習の評価でよく使われるデータで、元の論文（Shchur ら）がある。ただし CUBu の出力が直線のまま残る割合は、共著（物理）以外では数えていない。
- システムの Python に入れた umap-learn（とそれが入れたパッケージ）を消すか。
