"""reports/45: これまでのエッジバンドリングの論文で使われたデータで、論文の値（m64_R0.2_rect、GPU 版）と CUBu を比べた表を作る。
strong_full.py eval --set eb と ink37.py --set eb の後に走らせる。表を reports/45_eb_bench_count_tables.md に書く。
    python experiments/explore_tools/tally45.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
EV = ROOT / "results" / "explore_eval"
V = "m64_R0.2_rect"
# データ: (論文での名前, 使った論文, 置き方)。論文は reports/45_eb_datasets.md で確かめたもの
SRC = {"airlines": ("US airlines", "FDEB, MINGLE, KDEEB, CUBu, MLSEB, 3DHEB, EPB, S-EPB, スペクトル疎化", "緯度経度"),
       "eurosis": ("eurosis", "本論文の評価用（テスト）", "配布された位置"),
       "migration": ("US migrations", "FDEB, GBEB, MINGLE, KDEEB, CUBu, MLSEB, 3DHEB, EPB, S-EPB, スペクトル疎化", "緯度経度"),
       "census_migration_1": ("Large US migrations（の代わり）", "MLSEB, FFTEB", "郡の位置"),
       "airtraffic": ("Air Traffic", "EPB, S-EPB, スペクトル疎化", "緯度経度"),
       "amazon200k": ("Amazon Subset", "EPB, S-EPB", "配布された位置"),
       "panama": ("Panama Papers", "S-EPB", "配布された位置"),
       "wiki-Vote": ("wiki-Vote", "MINGLE", "FR"),
       "facebook_combined_fr": ("facebook", "スペクトル疎化", "FR"),
       "lastfm_asia_fr": ("lastfm", "スペクトル疎化", "FR"),
       "eb_yeast_fr": ("yeast / yeastppi", "MINGLE, 3DHEB, スペクトル疎化", "FR"),
       "eb_net50_fr": ("net50", "MINGLE, 3DHEB", "FR"),
       "eb_net100_fr": ("net100", "MINGLE, 3DHEB", "FR"),
       "eb_us_flights": ("us_flights", "edgebundle（R）", "緯度経度"),
       "eb_metro_berlin": ("metro_berlin", "edgebundle（R）", "緯度経度"),
       "eb_us_migration": ("us_migration（2010 年）", "edgebundle（R）", "州の位置"),
       "eb_cubu_segmentation_lamp": ("segmentation（射影の誤差）", "CUBu", "配布された位置"),
       "eb_cubu_us_counties_lamp": ("US counties LAMP（射影の誤差）", "CUBu の公式コードの DATA", "配布された位置"),
       "eb_cubu_us_counties_lsp": ("US counties LSP（射影の誤差）", "CUBu の公式コードの DATA", "配布された位置"),
       "eb_noise": ("Noise（作り直したもの）", "EPB", "一様乱数")}
ink = {}
cur = None
for l in (ROOT / "reports" / "45_eb_bench_ink.md").read_text(encoding="utf-8").splitlines():
    c = [x.strip() for x in l.strip("|").split("|")]
    if len(c) == 4 and c[2].endswith("%") and c[1] in (V, "cubu"):
        cur = c[0] or cur
        ink[cur, c[1]] = (float(c[2][:-1]) / 100, float(c[3][:-1]) / 100)
names = [n for n in SRC if (EV / "strong" / f"{n}.seb.eval.json").exists()]
R = {n: json.load(open(EV / "strong" / f"{n}.seb.eval.json")) for n in names}
ROWS = [("VCC が直線より低い", lambda r, n: r[V]["vcc"] < r["straight"]["vcc"]),
        ("VCC が CUBu より低い", lambda r, n: r[V]["vcc"] < r["cubu"]["vcc"]),
        ("VCC が膨らみより低い", lambda r, n: r[V]["vcc"] < r[V]["bulge_vcc"]),
        ("CUBu の VCC が直線より高い", lambda r, n: r["cubu"]["vcc"] > r["straight"]["vcc"]),
        ("Ink が CUBu より良い（解像度 1000、評価の値）", lambda r, n: r[V]["ink_reduction"] > r["cubu"]["ink_reduction"]),
        ("Ink が CUBu より良い（解像度 500）", lambda r, n: ink[n, V][0] > ink[n, "cubu"][0]),
        ("長さが CUBu 以下", lambda r, n: r[V]["distortion"] <= r["cubu"]["distortion"]),
        ("凸包の外が CUBu 以下", lambda r, n: r[V]["outside"] <= r["cubu"]["outside"])]
o = ["# 45 これまでの束ねの論文のデータ（experiments/explore_tools/tally45.py が作る）", "",
     f"論文の値（{V}、GPU 版）と CUBu（これまでと同じ設定）。膨らみは同じ長さだけ外へ膨らませた線の VCC。", "",
     f"| | {len(names)} 個中 |", "|---|--:|"]
for k, f in ROWS:
    o.append(f"| {k} | {sum(bool(f(R[n], n)) for n in names)} |")
o += ["", "## 1 個ずつ", "",
      "| データ | 論文での名前 | 使った論文 | 置き方 | ノード | エッジ | VCC 直線 | VCC 提案 | VCC CUBu | 膨らみ | Ink 提案 | Ink CUBu | Ink 500 提案 | Ink 500 CUBu | 長さ 提案 | 長さ CUBu | 外 提案 | 外 CUBu |",
      "|---|---|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
for n in names:
    r = R[n]; a, b = r[V], r["cubu"]
    f = ROOT / "external" / "datasets" / "built" / f"{n}.json"
    g = json.load(open(f if f.exists() else ROOT / f"{n}.json"))
    E = len(g.get("edges", g.get("links", [])))
    o.append(f"| {n} | {SRC[n][0]} | {SRC[n][1]} | {SRC[n][2]} | {len(g['nodes'])} | {E} | {r['straight']['vcc']:.3f} | {a['vcc']:.3f} | {b['vcc']:.3f} | "
             f"{a['bulge_vcc']:.3f} | {a['ink_reduction']:.1%} | {b['ink_reduction']:.1%} | {ink[n, V][0]:.1%} | {ink[n, 'cubu'][0]:.1%} | "
             f"{a['distortion']:.3f} | {b['distortion']:.3f} | {a['outside']:.1%} | {b['outside']:.1%} |")
(ROOT / "reports" / "45_eb_bench_count_tables.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o[:6 + len(ROWS)]))
