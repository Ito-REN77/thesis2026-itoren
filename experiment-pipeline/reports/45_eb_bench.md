# 45 これまでのエッジバンドリングの論文のデータで試す

## 何をしたか

伊藤から、これまでのエッジバンドリング手法で扱われたデータすべてで試すよう指示があった。
主な論文（FDEB、MINGLE、KDEEB、CUBu、3DHEB、MLSEB、EPB、S-EPB、2026 年のスペクトル疎化）と、R の edgebundle パッケージ、CUBu の公式コードに付いたデータを調べた。
どの論文がどのデータを使い、何が手に入ったかは [45_eb_datasets.md](45_eb_datasets.md) にまとめた。

手に入った 21 個を、提案手法の論文の値（m64_R0.2_rect、GPU 版）と CUBu（これまでと同じ設定）で走らせた（`strong_full.py --set eb`）。
- 新しく作ったものは `experiments/explore_tools/make_ebbench.py` にまとめた。
  - SuiteSparse の yeast、net50、net100、amazon0302
  - edgebundle の 3 個
  - CUBu の DATA の 3 個
  - EPB の Noise
- 位置のないグラフは、これまでと同じく FR で置いた。元の論文は sfdp や Backbone で置いているので、見た目は論文の図と違う。
- amazon0302 は、CUBu が失敗した（43 の go_2009 と同じ、点が 0 個の線が出る）。そのため比べられたのは 20 個。
- 名前は `results/explore_eval/eb45_names_ok.txt`（amazon0302 を含む一覧は `eb45_names.txt`）。
- ほかに変えたこと：
  - `ink37.py`：airlines と eurosis（built の外に置いてある）も読めるようにした。
  - 前の回と同じ条件の出力が残っていたものは、再利用した（strong_full.py の run がそう動く）。提案手法では wiki-Vote。CUBu の出力は、前に回したデータ（lastfm など）で再利用した。

## 結果

表は次の 3 つ。
- [45_eb_bench_count_tables.md](45_eb_bench_count_tables.md)：数と、1 個ずつの値と出どころ（`tally45.py`）
- [45_eb_bench_tables.md](45_eb_bench_tables.md)：全評価
- [45_eb_bench_ink.md](45_eb_bench_ink.md)：解像度 500 と 1000 の Ink

**VCC**
- 提案手法の VCC は、20 個中 19 個で CUBu より低い。負けたのは facebook だけ。
- 直線より低いのは 13 個。
  - 直線より高かった 7 個：eurosis、census_migration_1、wiki-Vote、facebook、lastfm、yeast、us_migration。
  - airlines は、直線よりわずかに低いだけ。
- CUBu の VCC は、20 個すべてで直線より高い。
- 膨らみより低いのは 17 個。負けた 3 個は、どれも引っ越しのデータだった（migration、census_migration_1、us_migration）。

**ほかの評価**
- Ink は、解像度 1000 で CUBu より良いのが 2 個（lastfm、yeast）。解像度 500 では 0 個。
- 長さが CUBu 以下なのは 1 個（CUBu に付いていた segmentation）。
- 凸包の外が CUBu 以下なのは 2 個。
- 引っ越しと航空のデータ（airlines、us_flights、census_migration_1、us_migration）では、曲線の 14〜39% が凸包の外に出た。

**図**

どれも左上が直線、右上が提案手法、左下が CUBu。
- **US migrations：** ![](figures/eb_migration.png)
- **US counties LSP（CUBu に付いていたデータ）：** VCC が直線から最も大きく下がったもの。![](figures/eb_eb_cubu_us_counties_lsp.png)
  - 束ねとしてのまとまりは、CUBu の方がはっきりしている。提案手法は、ノードの多い所を避けて外側を回る線が多い。
- **segmentation（CUBu の論文のデータ）：** 長さで CUBu に勝ったもの。![](figures/eb_eb_cubu_segmentation_lamp.png)
  - 提案手法の線はあまり曲がっておらず、束ねてもいない。長さで勝ったのはそのためで、良い結果とは言いにくい。

## 確かめたこと

- 20 個すべてで、提案手法・CUBu・評価・Ink がそろっている。
- yeast の最大の連結成分の大きさ（ノード 2224、エッジ 6609）は、スペクトル疎化の論文の yeastppi と同じだった。
- us_flights と metro_berlin のノード数・エッジ数は、edgebundle の igraph の値のまま（us_flights 276 / 2682、metro_berlin 175 / 183）。

## 問題

- 論文で使われたデータのうち、France airlines、Poker、Radial など、よく使われるのに公開先が見つからないものがある。
- 「すべて」にはなっていない。手に入らないものと、大きすぎるもの（net150、Stanford、pattern1）は試していない。
- Large US migrations は元のデータが見つからず、別の年の郡の間の引っ越しで代えた。
- 引っ越しのデータでは、VCC が膨らみに負ける。提案手法の VCC の下がり方の一部は、曲線を長くしたことで説明できてしまう。
- GPU 版の値で、論文の CPU 版とは完全には一致しない。airlines と eurosis の論文の値は、`results/eval/SUMMARY.md` の CPU 版の値を使うこと。

## 判断してほしいこと

- 論文で比べるデータとして、これまでの論文のデータ（airlines、migration、airtraffic など）をどこまで足すか。
- 引っ越しのデータで膨らみに負けることを、論文に書くか。
