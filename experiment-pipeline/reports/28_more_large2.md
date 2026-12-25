# 28 さらに 50 個のデータの一覧

## 何をしたか
27 に続けて、さらに 50 個のデータを用意した。提案手法（GPU 版、論文の設定）と CUBu で束ね、名前を伏せた番号つきの一覧を作った。

- 図: [figures/28_gallery_1.png](figures/28_gallery_1.png) 〜 [figures/28_gallery_7.png](figures/28_gallery_7.png)（各タイルは左から直線、提案手法、CUBu）
- 番号とデータの対応: [28_gallery_key.md](28_gallery_key.md)
- データを作るコード: `experiments/explore_tools/make_more2.py`
- 束ねる: `run_large.py cubu …`、`run_large.py ours …`（結果は `results/explore_eval/large/`）
- 一覧: `python experiments/explore_tools/gallery.py 28 <データ名…>`

## なぜ
伊藤が「もう50個たのむ」と指示した。

## データ
新しい入手はしていない。`external/datasets/` にある元データだけを使った（再配布しない）。

| 種類 | 数 | データ | 位置 |
|---|--:|---|---|
| 既に作ったグラフの置き直し | 31 | 22・25 のグラフ（cora, citeseer, pubmed, amazon_photo, amazon_computers, coauthor_cs, coauthor_physics, wikics, film, chameleon, crocodile, squirrel, twitch 6 か国, lastfm_asia, deezer_europe, github, amazon_ratings, questions, roman_empire, tolokers, minesweeper, facebook_combined, wiki-Vote, ca-HepPh）と、polblogs, email-Eu-core | Fruchterman–Reingold（igraph、seed 0、500 反復、最大の連結成分）。エッジは元の JSON のまま |
| まだ使っていない SNAP のグラフ | 5 | cit-HepPh, p2p-Gnutella09/25/31, gemsec-Facebook の artist | 同上 |
| チェックインの細かいマス | 7 | Gowalla（us_northeast, france, uk は 0.05°、scandinavia は 0.1°）、Brightkite（us_west, us_northeast, uk は 0.05°） | 27 と同じ作り方 |
| そのほか | 7 | 郡の間の通勤（k = 50, 10）、FlyWire（シナプス 100 個以上）、自転車シェア（capitalbike 30・1、divvy 1、bluebikes 1） | 実際の位置 |

外したもの:
- flywire_10（93 万エッジ）。探索セルの見積もりが大きく、数時間かかる。
- email-EuAll。グリッドがメモリに入らない大きさになる。

コードの変更:
- `make_cand.py` を、読み込んだだけではデータを作らないようにした（`if __name__ == "__main__":`）。
- `make_more.commute()` で、しきい値を引数で渡せるようにした。

## 確かめたこと
- 50 個すべてで、提案手法と CUBu の出力ができた。
- CUBu は wikics_fr と deezer_europe_fr で失敗した。公式のバイナリが空の行を書いたためで、22・27 と同じ現象である。この 2 つは `cubu_panama.py` で作り直した（空の行のエッジは直線のまま）。
- 一覧の 3 枚目を開き、3 つの描き方がすべて表示されることを確かめた。

## 問題
- 指標（VCC など）はまだ計算していない。伊藤が選んだ後に、選ばれたデータについて計算する。

## 判断してほしいこと
- 一覧から気に入ったデータの番号を選んでほしい。
