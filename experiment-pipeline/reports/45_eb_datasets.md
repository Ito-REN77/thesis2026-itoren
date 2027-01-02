# 45 これまでのエッジバンドリングの論文で使われたデータ（一覧）

[45_eb_bench.md](45_eb_bench.md) で試したデータの出どころ。論文の本文（PDF から取り出した文字、または arXiv の HTML）で確かめたものだけを書く。
論文の PDF は `external/eb_papers/` に置いた（再配布しない）。

## 論文ごとに使われたデータ

| 論文 | 確かめた所 | 使われたデータ |
|---|---|---|
| FDEB（Holten, van Wijk 2009） | 本文は読めなかった（PDF が 403）。EPB と MINGLE の引用から | US airlines、US migrations |
| MINGLE（Gansner ほか 2011） | 表 1・表 2 | airlines、yeast、migration、wiki-Vote、ixpas（AT&T）、net50、amazon0302、net100、amazon0302 b、net150、Stanford、pattern1 |
| KDEEB（Hurter ほか 2012） | 図 4・5、表 | US airlines、US migrations、Radial、Poker、France airlines、ソフトウェアの依存グラフ、乱数のグラフ |
| CUBu（van der Zwan ほか 2016） | 表 2、本文 | US airlines、US migrations、Radial、France airlines、Poker、Amazon、米国の航空機の航跡（2013 年 6 月 1 日）、segmentation の射影の誤差、視線の軌跡 |
| 3DHEB（2015、arXiv:1504.02687） | 表 1 | airlines、yeast、migration、random、net50、net100、net150、pattern1 |
| MLSEB（2017、arXiv:1709.01221） | 表 1 | US airlines、US migrations、France airlines、Large US migrations |
| EPB（Wallinger ほか 2022、arXiv:2108.05467） | 5 節 | Cubes 1R–4R、Noise、US Airlines、Migrations、Air Traffic、Amazon Subset |
| S-EPB（Wallinger ほか） | OSF の配布物（`external/datasets/sepb_osf/`） | Airlines、Migration、Airtraffic、amazon200k、panama |
| スペクトル疎化（2026、arXiv:2604.26994） | 表 V | airline、migration、airtraffic、yeastppi、facebook、lastfm、6_GION、7_GION、G443、Cycle896、Cycle907 |
| R の edgebundle パッケージ | パッケージのデータ | us_flights、us_migration、metro_berlin |
| CUBu の公式コード | `DATA/` | segmentation_lamp、us_counties_lamp、us_counties_lsp |

- GBEB、SBEB、DEB、FFTEB、Winding Roads などは本文を読めていない。総説（Lhuillier, Hurter, Telea 2017）の図では、US airlines と US migrations が主に使われている。
- 総説には「束ねの手法を比べる決まったデータの集まりはまだない」と書かれている。

## 手に入ったか

| データ | 試したか | 名前（`external/datasets/built/` など） | 備考 |
|---|---|---|---|
| US airlines | 試した | airlines | 論文の開発データ |
| US migrations | 試した | migration | S-EPB の配布物 |
| Large US migrations | 代わりを試した | census_migration_1 | 元のデータ（エッジ 545881 本）は見つからない。2016–2020 年の郡の間の引っ越しで代えた |
| Air Traffic | 試した | airtraffic | S-EPB の配布物 |
| Amazon Subset（amazon200k） | 試した | amazon200k | S-EPB の配布物 |
| Panama Papers | 試した | panama | S-EPB の配布物 |
| wiki-Vote | 試した | wiki-Vote | FR で置いた |
| facebook、lastfm | 試した | facebook_combined_fr、lastfm_asia_fr | FR で置いた（元の論文は Backbone の配置） |
| yeast / yeastppi | 試した | eb_yeast_fr | SuiteSparse の Pajek/yeast。最大の連結成分（ノード 2224、エッジ 6609）はスペクトル疎化の yeastppi と同じ大きさ |
| net50、net100 | 試した | eb_net50_fr、eb_net100_fr | SuiteSparse の Andrianov。元の論文は sfdp の配置、ここでは FR |
| amazon0302 | 試せなかった | eb_amazon0302_fr | 提案手法は回ったが、CUBu が失敗した（点が 0 個の線が出る。43 の go_2009 と同じ） |
| us_flights、metro_berlin | 試した | eb_us_flights、eb_metro_berlin | 緯度経度 |
| us_migration | 試した | eb_us_migration | 2010 年の州の間の全組。州の位置は郡の位置の陸の面積で重みづけた平均 |
| segmentation、US counties（LAMP、LSP） | 試した | eb_cubu_* | 線の両端を点にした |
| Noise | 作り直して試した | eb_noise | 説明どおり（ノード 1000 個、完全マッチング）。乱数は seed 0 で、元と同じではない |
| net150、Stanford、pattern1 | 試していない | | エッジ 150 万〜465 万本。これまでに回した最大（panama、112 万本）より大きい |
| France airlines、Poker、Radial、ixpas、Cubes、random | 試していない | | 公開先が見つからない、または作り方の説明が足りない |
| 航跡、視線の軌跡、ソフトウェアの依存グラフ | 試していない | | 公開されていない、またはグラフの配置ではない |
| GION、black-hole のグラフ | 試していない | | 公開先が見つからない |
