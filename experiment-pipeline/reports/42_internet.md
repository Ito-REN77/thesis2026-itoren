# 42 新しく入手した、まばらでハブのあるグラフ

## 何をしたか

40・41 で、CUBu の VCC が悪く、提案手法の Ink が良い釣り合いの所にあったのは、Fruchterman–Reingold（FR）で置いたインターネット系のグラフ（as20000102_fr、p2p_gnutella08_fr、oregon1_010331_fr、bitcoinalpha_fr）だった。
伊藤から、手元のデータだけでは足りないので、同じ種類のデータを新しく持ってくるよう指示があった。

次の 24 個を新しく入手し、最大の連結成分を FR（igraph、seed 0、500 反復。これまでと同じ）で置いた。作り方は `experiments/explore_tools/make_internet.py`。

| 出どころ | データ | 個数 |
|---|---|--:|
| SNAP AS-733（インターネットの AS の接続、日ごと） | 1997〜1999 年の 6 日分 | 6 |
| SNAP CAIDA の AS | 2004 年、2005 年 | 2 |
| SNAP Oregon（AS の接続） | oregon1、oregon2 を 4 日分ずつ | 8 |
| SNAP Gnutella（P2P） | 05、06 | 2 |
| Network Repository | ルータ（routers-rf）、PGP の信頼関係、AS（caida2007、internet-as）、WHOIS、米国の送電網 | 6 |

入手元は https://snap.stanford.edu/data/ と https://nrvis.com/download/data/ で、`external/datasets/snap4/` と `external/datasets/nr_tech/` に置いた（再配布しない）。
すでに試した as20000102 と oregon1_010331 は外した。

提案手法は論文の値（m64_R0.2_rect）と、36 で全評価に勝った上限つきの組（m32_R0.4_cap3）で走らせた（`strong_full.py --set 42`）。CUBu はこれまでと同じ設定。
Ink は評価の値（解像度 1000）に加えて、`ink37.py --set 42` で解像度 500 でも数えた。

## 結果

表は [42_internet_tables.md](42_internet_tables.md)（全評価）と [42_internet_ink.md](42_internet_ink.md)（解像度 500 と 1000 の Ink）。

**上限つきの組（m32_R0.4_cap3）**
- VCC は 24 個すべてで、直線より低く、CUBu より低い。膨らみよりも 24 個すべてで低い。
- Ink は解像度 1000 で 24 個中 20 個が CUBu より良い。負けたのは、ルータ、PGP、AS（caida2007）、送電網。
- 曲線の長さは CUBu より少し長いデータが多い（CUBu 以下は 6 個）。凸包の外はほぼ 0 で、CUBu と同じ。
- 解像度 1000 で、VCC・膨らみ・Ink・長さ・凸包の外のすべてで CUBu に負けなかったのは 5 個（oregon1_010428_fr、p2p_gnutella05_fr、p2p_gnutella06_fr、tech_internet_as_fr、tech_whois_fr）。長さは、そのうち 2 個で CUBu と同じ値（表の桁）だった。

**論文の値（m64_R0.2_rect）**
- VCC は 24 個すべてで CUBu より低く、19 個で直線より低い。膨らみよりも 24 個すべてで低い。
- Ink は解像度 1000 で 18 個が CUBu より良い。
- 曲線は CUBu よりはっきり長い（24 個すべて）。

**解像度 500**
- Ink は、どちらの組でも 24 個すべてで CUBu に負けた。36・40 と同じく、Ink の勝ちは解像度 1000 に頼っている。

**図**
- 提案手法は、ノードの間を細かい網の目で埋める（図 1、図 2）。CUBu は、中心から外へ伸びる太い幹を作る。幹はノードの密な中心を通る。

![図 1](figures/42_p2p_gnutella05_fr_m32_R0.4_cap3.png)

図 1 p2p_gnutella05_fr、上限つきの組。

![図 2](figures/42_as19980311_fr_m64_R0.2_rect.png)

図 2 as19980311_fr、論文の値。

その他の図: [42_as19980311_fr_m32_R0.4_cap3.png](figures/42_as19980311_fr_m32_R0.4_cap3.png)。

## 問題

- 上限つきの組は論文の手法ではない（場の上限は GPU 版にだけ足した試し。35）。m32_R0.4_cap3 は 36 の合成データで選んだ組で、airlines で選んだものではない。
- 実行の順番を組み替えたときに、tech_as_caida2007_fr の名前の末尾を付け忘れ、その 1 個だけが止まった。後から 1 個だけ走らせ、評価した。
- Oregon の日付どうし、AS-733 の日付どうしは、ほとんど同じグラフである。24 個を独立なデータとして数えると、数を多く見せることになる。

## 判断してほしいこと

- この種類のデータ（まばらでハブのある、FR で置いたグラフ）を、論文の多くのデータでの比較に入れるかどうか。入れるなら、同じ元データの日付違いをまとめて数えるかどうか。
- 場の上限を手法に入れるかどうか（39 の「まだ決めていないこと」と同じ）。
