# 27 大きめのデータ 53 個の一覧

## 何をしたか
26 で伊藤が選んだデータに近い種類を、大きめのものまで 53 個用意した。提案手法（GPU 版、論文の設定）と CUBu で束ね、名前を伏せた番号つきの一覧を作った。

- 図: [figures/27_gallery_1.png](figures/27_gallery_1.png) 〜 [figures/27_gallery_7.png](figures/27_gallery_7.png)（各タイルは左から直線、提案手法、CUBu）
- 番号とデータの対応: [27_gallery_key.md](27_gallery_key.md)
- データを作るコード: `experiments/explore_tools/make_more.py`
- 束ねる: `run_large.py cubu …`、`run_large.py ours …`（結果は `results/explore_eval/large/`）
- 一覧: `python experiments/explore_tools/gallery.py 27 <データ名…>`（gallery.py は、タグとデータ名を引数で受け取れるようにした）

## なぜ
伊藤が「いい感じだからあと 50 個大規模データみつけて試してみて」と指示した。選ばれたデータの傾向（26）は、点がほどよく散らばり、直線のエッジの中点がノードから遠くないことだった。これに合いそうな次の 2 種類を集めた。

- 実際の位置を持つデータ
- 位置のないグラフを力学モデルで置いたもの

## データ
元データは `external/datasets/` に置いた。再配布はしない。

| 種類 | データ | 位置 | 出どころ |
|---|---|---|---|
| チェックイン（Gowalla） | 7 地域（uk, germany, france, scandinavia, us_west, us_northeast, texas）、細かいマス 3 つ（germany_fine, us_west_fine, texas_fine） | 利用者が最も多くチェックインした地点。マス（0.1°、scandinavia は 0.25°、fine は 0.05°）ごとに 1 ノード | SNAP loc-Gowalla |
| チェックイン（Brightkite） | japan, uk, germany, us_west, us_northeast | 同上 | SNAP loc-Brightkite |
| 自転車シェア（2024 年 9 月） | divvy（30, 10, 3）、baywheels（10, 3）、bluebikes（30, 10, 3） | 駅の位置。数字は残した組の最低の利用回数 | 各社の公開トリップデータ |
| 郡の間の通勤 | commute_100, 20, 5（米国本土、両方向の合計が k 人以上の組） | 郡の内部の点（2020 Gazetteer） | ACS 2016–2020 County-to-County Commuting Flows |
| SNAP のグラフ | ca_condmat, ca_hepth, ca_astroph, ca_grqc, email_enron, cit_hepth, p2p_gnutella04/08/24/30, oregon1_010331, as20000102, collegemsg, soc_epinions1, soc_slashdot0811, bitcoinotc, bitcoinalpha | Fruchterman–Reingold（igraph、seed 0、500 反復、最大の連結成分） | SNAP |
| GEMSEC | Facebook 7 種（politician, government, tvshow, company, athletes, public_figure, new_sites）、Deezer 3 か国（HR, HU, RO） | 同上 | SNAP gemsec-Facebook, gemsec-Deezer |

外したもの:
- Gowalla の japan, australia, brazil, iberia, italy と Brightkite の texas。ノードかエッジが少なすぎた。
- 日本の自転車シェア。使える形の公開データが見つからなかった。

## 確かめたこと
- 53 個すべてで、提案手法と CUBu の出力ができた。
- CUBu は email_enron_fr と soc_epinions1_fr で失敗した。公式のバイナリが空の行を書いたためで、22 の coauthor_physics と同じ現象である。この 2 つは `cubu_panama.py` で作り直した（空の行のエッジは直線のまま）。soc_epinions1_fr では、CUBu の曲線の多くが 2 点以下のまま残った。
- 一覧の 1 枚目を開き、3 つの描き方がすべて表示されることを確かめた。

## 問題
- 提案手法の実行時間がふだんの数十倍になったデータがあった（p2p_gnutella30, oregon1_010331, as20000102, collegemsg, soc_epinions1）。同じ時間帯に GPU を使う別のプログラムが動いていたためと思われるが、確かめていない。結果には影響しない。
- 指標（VCC など）はまだ計算していない。伊藤が選んだ後に、選ばれたデータについて計算する。

## 判断してほしいこと
- 一覧から気に入ったデータの番号を選んでほしい。
