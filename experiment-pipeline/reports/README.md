# 報告書の一覧

作業ごとに 1 つ。`tuning_*.md` と `results_*.md` は記録から自動生成する（手で編集しない）。
数値は自動生成の報告書と `results/eval/SUMMARY.md` にだけ書き、手書きの報告書には書かない。

| # | 報告書 | 内容 | PR |
|---|---|---|---|
| 01 | [01_baselines_pipeline.md](01_baselines_pipeline.md) | ベースラインをパイプラインから実行できるようにした | #2 |
| 02 | [02_baselines_rebuild.md](02_baselines_rebuild.md) | FDEB・KDEEB を原論文どおりに作り直した | #3 |
| 03 | [03_proposed_code.md](03_proposed_code.md) | 提案手法のコード：作り直し版を捨てて元のコードに切り替えた | #3 |
| 04 | [04_tuning.md](04_tuning.md) | パラメータ調整（eurosis のみ）の手順と結果 | #3 |
| 05 | [05_experiments.md](05_experiments.md) | 本番の実験・評価・論文への反映 | #3 |
| 06 | [06_japanese_version.md](06_japanese_version.md) | 確認用の日本語版の論文を作った | #3 |
| 07 | [07_fermat_criterion_change.md](07_fermat_criterion_change.md) | 提案手法の選ぶ基準を VCC_ex から Ink Reduction に変えた | #3 |
| 08 | [08_swap_dev_test.md](08_swap_dev_test.md) | データの役割を入れ替えた（eurosis = テスト、airlines = 開発）、全手法を airlines で調整し直した | （swap-dev-test の PR） |
| 09 | [09_related_lensing.md](09_related_lensing.md) | 関連研究に重力レンズ効果の段落を足した | （related-lensing の PR） |
| 10 | [10_new_baselines.md](10_new_baselines.md) | 比較手法を CUBu・FFTEB・EPB・S-EPB に入れ替え、VCC-tuned・ユーザ評価・計画の話を論文から外した | （new-baselines の PR） |
| 11 | [11_review_fixes.md](11_review_fixes.md) | 論文レビューの指摘（要旨の誤り、Ink をそろえた比較、曖昧さの取り違え、推奨値の行など）をすべて直した | （review-fixes の PR） |
| 12 | [12_epb_ambiguity.md](12_epb_ambiguity.md) | EPB の曖昧さを著者の実装どおりに実装し（著者の値を再現）、EPB・S-EPB の調整基準をそれに替えた。関連研究に評価手法の段落を足した | （review-fixes の PR） |
| 13 | [13_review2_fixes.md](13_review2_fixes.md) | 二回目のレビューの指摘（循環、位置づけと題名、Ink 比較の言いすぎ、下界違反の診断、CUBu の忠実さ、表の見出しなど）を直した | （review2 の PR） |
| 14 | [14_dedup_edges.md](14_dedup_edges.md) | 両方向に重複して載っていたエッジを 1 本にまとめ、調整・本番・評価・トレードオフ・本文をすべてやり直した | （dedup-edges の PR） |
| 16 | [16_exact_vcc.md](16_exact_vcc.md) | 伊藤のコメントに対応し（惑星のたとえ、迂回の条件、変数の説明、ルーティングの段落とパラメータ表の移動）、通過数を標本化せず正確に数え、ドロネー下界をやめた | （review3 の PR） |
| 17 | [17_official_baselines.md](17_official_baselines.md) | 比較手法を著者の公式の実装（EPB・S-EPB は OSF の Python、CUBu は GitHub の CUDA）に替え、FFTEB を外し、検定を符号検定（順序尺度）にして本文を書き直した | （official-baselines の PR） |
| 18 | [18_rectangle_and_figures.md](18_rectangle_and_figures.md) | 長方形の最低値 8d をなくして走らせ直し（調整し直しても同じ組）、R=2d の試し、VCC の図（提案手法の c(v)）、表の VCC を総数に、テスト用データの候補 | （official-baselines の PR） |
| 19 | [19_tidy_fermat_code.md](19_tidy_fermat_code.md) | fermat_grid_eb.py を論文の手法に要る部分だけにして 1 ファイルで完結させ、出力が整理前と同一であることを確かめた | （official-baselines の PR） |
| 20 | [20_gpu.md](20_gpu.md) | 提案手法の GPU 版を作り、CPU 版との差と、CUBu との比較（airlines、eurosis、Brightkite）を調べ、時間を測った | （official-baselines の PR） |
| 21 | [21_large_datasets.md](21_large_datasets.md) | 大規模データ（最大 112 万エッジ）で GPU 版と CUBu を比べ、提案手法が得意なデータと苦手なデータを調べた | （official-baselines の PR） |
| 22 | [22_feature_layout_graphs.md](22_feature_layout_graphs.md) | amazon_photo のように特徴量（UMAP）でノードを置いたグラフ 20 個で GPU 版と CUBu を比べた（VCC は 20 個すべてで提案手法が低い） | （official-baselines の PR） |
| 23 | [23_strong_full.md](23_strong_full.md) | 束ねる力（質量 m）を 64d→128d・256d にし、長方形なし（グリッド全体）で解いた試し。長いエッジは m を上げても束ならない | （official-baselines の PR） |
| 24 | [24_strong_range.md](24_strong_range.md) | 束ねる力をさらに強く（m を 1024d まで、届く範囲 R を 2d まで、グリッド全体）。曲線は外へ逃げ、指標はほぼすべて悪化 | （official-baselines の PR） |
| 26 | [26_picked_params.md](26_picked_params.md) | データの候補を番号つきの一覧（図 25_gallery_*）にし、伊藤が選んだ 8 個の傾向を調べ、そのデータで m と R を振った（R が輪の大きさを決める） | （official-baselines の PR） |
| 27 | [27_more_large.md](27_more_large.md) | 26 で選ばれたものに近い大きめのデータ 53 個（チェックイン、自転車シェア、通勤、SNAP・GEMSEC のグラフ）を束ね、番号つきの一覧（図 27_gallery_*）にした | （official-baselines の PR） |
| 28 | [28_more_large2.md](28_more_large2.md) | さらに 50 個（既に作ったグラフを Fruchterman–Reingold で置き直したもの、SNAP のグラフ、チェックインの細かいマスなど）を束ね、番号つきの一覧（図 28_gallery_*）にした | （official-baselines の PR） |
| 29 | [29_best_tuning.md](29_best_tuning.md) | 27・28 の 103 個で CUBu との差が大きかったデータで m と R を振り、m = 1d, R = 1.6d を全データで比べた（VCC は全部で下がるが、空いた場所のあるデータでは曲線が外へ逃げる） | （official-baselines の PR） |
| 30 | [30_trend_new_data.md](30_trend_new_data.md) | 104 個の特徴量と結果の関係（エッジがノードの間隔より長いほど良い）から、合うデータ 28 個（チェックインの密な地域、FlyWire）を作って試した。論文の値でも 28 個すべてで CUBu より VCC が低い | （official-baselines の PR） |
| 31 | [31_more_checkins.md](31_more_checkins.md) | 30 の傾向に合うデータをさらに 50 個（チェックインの都市・地域・全体、FlyWire の別の向き）。論文の値で 47 個が CUBu より VCC が低い。広い範囲を細かく分けたものが良い | （official-baselines の PR） |
| 32 | [32_lbsn.md](32_lbsn.md) | 182 個の上位（チェックインの友人関係と FlyWire）を分析し、新しく入手した Foursquare と Weeplaces から似たデータ 50 個を作って試した。論文の値で 50 個すべてが CUBu より VCC が低く、米国北東部が最も良い | （official-baselines の PR） |
| 33 | [33_synth.md](33_synth.md) | 提案手法が有利になる合成データ（町と重力モデルのエッジ）を 38 個作り、条件を 1 つずつ変えて比べた。町が広く、エッジが長いほど良い。最も良いものは実データより CUBu との差が大きい。ただし曲線が町のまわりで輪になる | （official-baselines の PR） |
| 34 | [34_synth_param.md](34_synth_param.md) | 33 で最も良かった合成データで m と R を 25 通り振った。m と R の積がある大きさのとき VCC が最も低い。R を大きくするほど町のまわりの輪が増え、m と R だけでは輪は消えない | （official-baselines の PR） |
| 35 | [35_field_cap.md](35_field_cap.md) | 合成データの輪を減らすため、場 n に上限をつけた（GPU 版に n_cap を足した。既定は変えていない）。上限 2〜3 で VCC が下がり、大きい町の輪は減ったが、小さい町の輪は残った | （official-baselines の PR） |
| 36 | [36_win_all.md](36_win_all.md) | すべての評価で CUBu に負けないデータを探した。Fruchterman–Reingold で置いた次数の偏ったグラフ（Barabási–Albert、Watts–Strogatz、gnutella25）で、上限つきの提案手法が VCC・Ink・長さ・膨らみで勝ち、凸包の外で引き分けた | （official-baselines の PR） |
| 37 | [37_walls.md](37_walls.md) | エッジのないノードを密に並べた「壁」と、壁の外にだけある端点の合成データ。街区のデータでは論文の値のままで、解像度 500 でも 1000 でも Ink と VCC で CUBu に勝ち、曲線は道に沿って流れた。長さと凸包の外では負けた | （official-baselines の PR） |
| 38 | [38_context.md](38_context.md) | ノードはすべて置き、エッジは一部だけを描く実データ 12 個（OpenFlights の 1 社の路線、郡間の引っ越し、arXiv、日本の国内線と全駅）。Ink はすべてで解像度 500 でも 1000 でも CUBu に負けた。実データでは端点が密な所の中にあり、37 の壁の条件にならない | （official-baselines の PR） |
| 39 | [39_summary.md](39_summary.md) | 報告書 20〜38 のまとめ。VCC では広く勝ち、Ink では実データのすべてで負ける。向いているデータ、曲線の動き方、パラメータ、Ink の解像度による違い、まだ決めていないことを整理した | （official-baselines の PR） |
| 40 | [40_tally.md](40_tally.md) | 論文の値で評価した実データ 281 個の勝ち負けを、データを選んだ回ごとに数えた。CUBu の VCC はほぼすべてで直線より高く、提案手法の VCC はほとんどで CUBu より低い。Ink で勝ったのは FR で置いたグラフの一部だけ | （official-baselines の PR） |
| 41 | [41_cubu_worst.md](41_cubu_worst.md) | CUBu の VCC が直線より悪くなるデータを、実データ 281 個から探した。Twitch（UMAP で置いた）と米国東部のチェックインが最も悪い。悪化はおよそ 1.2 倍台が上限で、特徴量との相関は弱い | （official-baselines の PR） |
| 42 | [42_internet.md](42_internet.md) | 40・41 で釣り合いの良かった種類（まばらでハブのある、FR で置いたグラフ）を新しく 24 個入手した（SNAP の AS・Oregon・Gnutella、Network Repository）。上限つきの組は VCC が 24 個すべてで直線と CUBu より低く、Ink は解像度 1000 で 20 個が CUBu より良い。解像度 500 では Ink はすべて負け | （official-baselines の PR） |
| 43 | [43_nz300.md](43_nz300.md) | Netzschleuder から、結果を見る前に決めた選び方で新しいデータを 300 個取った（1 つの集まりから多くても 6 個）。VCC が直線より低いのは 300 個中 61 個、CUBu より低いのは 185 個で、40 までより弱い。ノードが多くまばらなほど良く、ノードが少なく密なほど悪い。解像度 500 の Ink と長さはすべて負け | （official-baselines の PR） |
| 44 | [44_sparse_until100.md](44_sparse_until100.md) | 43 の傾向（ノードが多くまばら）に合うデータを、VCC が直線と CUBu の両方より低いものが 100 個になるまで取った（Netzschleuder 2 回、SuiteSparse 1 回）。絞った 91 個中 45 個が勝ち、43 と合わせて 106 個で止めた。解像度 500 の Ink と長さは 43 と同じく負け | （official-baselines の PR） |
| 45 | [45_eb_bench.md](45_eb_bench.md)（データの一覧は [45_eb_datasets.md](45_eb_datasets.md)） | これまでの束ねの論文（FDEB、MINGLE、KDEEB、CUBu、3DHEB、MLSEB、EPB、S-EPB など）で使われたデータのうち手に入る 20 個で試した。VCC は 19 個で CUBu より低く、13 個で直線より低い。引っ越しのデータ 3 個では膨らみに負けた。Ink で勝ったのは 2 個（解像度 500 では 0 個） | （official-baselines の PR） |
