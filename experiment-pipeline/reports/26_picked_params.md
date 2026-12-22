# 26 データの候補の一覧と、伊藤が選んだデータでのパラメータの見直し

2026-12-23、伊藤の指示（「もっとほかのデータ探そう」「候補をちりばめて俺が選んだものから傾向を把握して」「データ量は多い方がいい」「これらに関してもうちょいパラメータも見直したい」）。
試しであり、論文、`fermat_grid_eb.py`、`fermat_grid_gpu.py`、config は変えていない。

## 1. 候補の一覧（`experiments/explore_tools/gallery.py`、図 `reports/figures/25_gallery_*.png`）
- 21・22 のデータに、新しい候補を足した（作り方は `experiments/explore_tools/make_cand.py`）。
  - 特徴量の UMAP: Cora 全体（gnn-benchmark）、amazon_ratings と questions（Platonov ら、https://github.com/yandex-research/heterophilous-graphs ）、film（Geom-GCN、https://github.com/graphdml-uiuc-jlu/geom-gcn ）、Twitch ブラジル・ロシア（SNAP MUSAE）、ogbn-arxiv 全体
  - 実際の位置: OpenFlights の路線（https://github.com/jpatokal/openflights 、経度・緯度）、FlyWire の神経細胞（Dorkenwald ら、Zenodo 10676866。細胞体の x, y、シナプス 20 個以上と 50 個以上）
  - ForceAtlas2: polblogs（Newman の配布）、email-Eu-core（SNAP）。Cora と amazon_photo も ForceAtlas2 で置き、UMAP と比べられるようにした
- roman_empire、minesweeper、tolokers は外した。同じ特徴量のノードが多く UMAP で重なり、d が小さすぎてグリッドが組めない。
- 図ではデータ名を伏せ、番号と辺の数だけを出した。並びは乱数で混ぜた。濃さは、曲線の長さで重みづけた密度（対数）。
- 番号とデータの対応は [25_gallery_key.md](25_gallery_key.md)。

## 2. 伊藤が選んだデータと傾向
選ばれたのは polblogs（ForceAtlas2）、Wikipedia の投票、CiteSeer、Gowalla 欧州（0.25 度、0.5 度）、Capital Bikeshare（月 10 回以上、3 回以上）、Cora。

- 直線の中点から最も近いノードまでの距離が、どれも d の 1.2 倍以下だった。空いた所を長く横切るエッジがない。選ばれなかった Twitch、Wikipedia ワニなどは 2〜100 倍。
- 大きさは中くらい（ノード 700〜7,000、エッジ 5,000〜10 万）。20 万エッジを超えるものは選ばれていない。
- ノードが 1 つか 2 つの大きな塊にまとまり、提案手法ではノードの群れを囲む輪の模様がはっきり出る。
- ただし、中点の距離が小さく大きさも中くらいなのに選ばれなかったもの（米国の引っ越し、Citi Bike、世界の航空など）もあり、この 2 つだけでは説明しきれない。

## 3. 選んだデータでのパラメータの見直し
- 長方形はそのまま、m ∈ {16, 32, 64, 128}d × R ∈ {0.1, 0.2, 0.4}d の 12 組（ε = 0.3d、h = 0.25d は論文の値）。`strong_full.py --set 26`。
- **数値は [26_picked_params_tables.md](26_picked_params_tables.md)**、図は `reports/figures/26_*.png`。

結果:
1. **R は輪（セル）の大きさを決める。** R を大きくすると、輪が大きくなり、輪の線が太くまとまる。R を小さくすると、ノードの周りの細かい網になる。
2. **m は R ほど見た目を変えない。** R が大きいときに m も大きいと、曲線が長くなり、指標が悪くなる。
3. CiteSeer、Cora、Gowalla 欧州（2 つ）では、VCC が最も低いのは m = 16d・R = 0.4d（m を小さく、R を大きく）。論文の設定（m = 64d・R = 0.2d）より低い。
4. polblogs と Capital Bikeshare（2 つ）では、どの組でも VCC が直線より高い。最も低いのは m = 16d で R が小さい組。Ink Reduction は Capital Bikeshare ではどの組でも負。
5. Wikipedia の投票は、どの組でも直線より高い。R = 0.4d で m が大きいと悪くなるが、ほかの組の差は小さい。

## 問題
- これらのデータを見てパラメータを選ぶと、CLAUDE.md の決まり（パラメータは airlines だけで決める）から外れる。論文に使うなら、airlines で選び直すか、決まりを変えるかを決める必要がある。
- 選んだ 8 個のうち 2 組は、同じ元データから作ったもの（Gowalla 欧州、Capital Bikeshare）。
- 時間は、ほかの GPU の処理（arXiv 全体など）と重なっていたので載せていない。

## 判断してほしいこと
- 見た目で好ましいのはどの組か（図 `26_*.png`）。好みが R の大きい側（輪が大きい）なら、m ∈ {4, 8, 16}d × R ∈ {0.4, 0.8}d に広げて試す。
- 論文のパラメータをこの方向に変えるなら、airlines で選び直すか。
