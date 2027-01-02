"""reports/43: Netzschleuder の 300 個（論文の値 m64_R0.2_rect）で、CUBu・直線・膨らみとの勝ち負けを数える。
strong_full.py eval --set 43 と ink37.py --set 43 の後に走らせる。表を reports/43_nz300_count_tables.md に書く。
1 段目だけ（1 つの集まりから 1 個）の数と、置き方（緯度経度か FR か）と、集まりの分野（Netzschleuder の最初のタグ、SuiteSparse は kind）ごとの数も出す。
    python experiments/explore_tools/tally43.py
    python experiments/explore_tools/tally43.py 44     # reports/44（表は reports/44_nz_sparse_count_tables.md）
    python experiments/explore_tools/tally43.py wins   # 43〜46 で VCC が直線と CUBu の両方より低いものの一覧（reports/44_wins.md）
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
EV = ROOT / "results" / "explore_eval"
V = "m64_R0.2_rect"
SET = sys.argv[1] if len(sys.argv) > 1 else "43"
if SET == "wins":
    o = ["# 43〜46 で VCC が直線と CUBu の両方より低かったもの（experiments/explore_tools/tally43.py wins が作る）", "",
         "論文の値（m64_R0.2_rect、GPU 版）。", "", "| 回 | データ | ノード | エッジ | VCC 直線 | VCC 提案 | VCC CUBu | Ink 提案（1000） | Ink CUBu（1000） |", "|---|---|--:|--:|--:|--:|--:|--:|--:|"]
    k = 0
    for b in ("43", "44", "45", "46"):
        for n in EV.joinpath(f"nz{b}_names.txt").read_text().split():
            r = json.load(open(EV / "strong" / f"{n}.s{b}.eval.json"))
            if r[V]["vcc"] < r["straight"]["vcc"] and r[V]["vcc"] < r["cubu"]["vcc"]:
                g = json.load(open(ROOT / "external" / "datasets" / "built" / f"{n}.json")); k += 1
                o.append(f"| {b} | {n} | {len(g['nodes'])} | {len(g['edges'])} | {r['straight']['vcc']:.3f} | {r[V]['vcc']:.3f} | {r['cubu']['vcc']:.3f} | "
                         f"{r[V]['ink_reduction']:.1%} | {r['cubu']['ink_reduction']:.1%} |")
    o.insert(3, f"合計 {k} 個。")
    (ROOT / "reports" / "44_wins.md").write_text("\n".join(o) + "\n", encoding="utf-8"); print(k); sys.exit()
STEM = {"43": "43_nz300", "44": "44_nz_sparse", "45": "44_ss_sparse", "46": "44_nz_sparse2"}[SET]
names = EV.joinpath(f"nz{SET}_names.txt").read_text().split()
order = json.load(open(EV / f"nz{SET}_order.json"))
meta = json.load(open(ROOT / "external" / "datasets" / "nz_meta" / "nets.json", encoding="utf-8"))


def nm(o):
    if "kind" in o:                                    # 45（SuiteSparse、make_ss45.py の名前）
        return "ss_" + (o["coll"] + "_" + o["net"]).lower().replace("-", "_").replace(".", "_")
    s = o["coll"] if o["net"] == o["coll"] else f"{o['coll']}_{o['net']}"
    return "nz_" + re.sub(r"[^a-z0-9_]", "_", s.lower())[:60]


info = {}
first = set()
for o in order:
    for suf in ("_fr", "_geo"):
        if nm(o) + suf in names and nm(o) + suf not in info:
            info[nm(o) + suf] = o
            if o["coll"] not in first:
                first.add(o["coll"]); info[nm(o) + suf]["tier1"] = True
# Ink を 2 つの解像度で（ink37 の表）
ink = {}
cur = None
for l in (ROOT / "reports" / f"{STEM}_ink.md").read_text(encoding="utf-8").splitlines():
    c = [x.strip() for x in l.strip("|").split("|")]
    if len(c) == 4 and c[2].endswith("%") and c[1] in (V, "cubu"):
        cur = c[0] or cur
        ink[cur, c[1]] = (float(c[2][:-1]) / 100, float(c[3][:-1]) / 100)

ROWS = [("VCC が直線より低い", lambda r, n: r[V]["vcc"] < r["straight"]["vcc"]),
        ("VCC が CUBu より低い", lambda r, n: r[V]["vcc"] < r["cubu"]["vcc"]),
        ("VCC が膨らみより低い", lambda r, n: r[V]["vcc"] < r[V]["bulge_vcc"]),
        ("CUBu の VCC が直線より高い", lambda r, n: r["cubu"]["vcc"] > r["straight"]["vcc"]),
        ("Ink が CUBu より良い（解像度 1000、評価の値）", lambda r, n: r[V]["ink_reduction"] > r["cubu"]["ink_reduction"]),
        ("Ink が CUBu より良い（解像度 500）", lambda r, n: ink[n, V][0] > ink[n, "cubu"][0]),
        ("Ink が 0 より大きい（解像度 1000、評価の値）", lambda r, n: r[V]["ink_reduction"] > 0),
        ("長さが CUBu 以下", lambda r, n: r[V]["distortion"] <= r["cubu"]["distortion"]),
        ("凸包の外が CUBu 以下", lambda r, n: r[V]["outside"] <= r["cubu"]["outside"]),
        ("VCC と Ink（1000）の両方で CUBu に勝つ", lambda r, n: r[V]["vcc"] < r["cubu"]["vcc"] and r[V]["ink_reduction"] > r["cubu"]["ink_reduction"]),
        ("5 つの評価すべてで CUBu に負けない（Ink は 1000）", lambda r, n: r[V]["vcc"] < r["cubu"]["vcc"] and r[V]["ink_reduction"] > r["cubu"]["ink_reduction"]
         and r[V]["distortion"] <= r["cubu"]["distortion"] and r[V]["outside"] <= r["cubu"]["outside"] and r[V]["vcc"] < r[V]["bulge_vcc"])]
R = {n: json.load(open(EV / "strong" / f"{n}.s{SET}.eval.json")) for n in names}
groups = {f"{len(names)} 個すべて": names, "1 段目だけ（1 つの集まりから 1 個）": [n for n in names if info[n].get("tier1")],
          "緯度経度で置いたもの": [n for n in names if n.endswith("_geo")], "FR で置いたもの": [n for n in names if n.endswith("_fr")]}
o = [f"# {SET} の数（experiments/explore_tools/tally43.py {SET} が作る）", "",
     f"論文の値（{V}、GPU 版）。膨らみは同じ長さだけ外へ膨らませた線の VCC。Ink の解像度 500 は reports/{STEM}_ink.md の値。", "",
     "| | " + " | ".join(f"{g}（{len(L)}）" for g, L in groups.items()) + " |", "|---|" + "--:|" * len(groups)]
for k, f in ROWS:
    o.append(f"| {k} | " + " | ".join(str(sum(bool(f(R[n], n)) for n in L)) for L in groups.values()) + " |")
# 分野ごと
tag = {n: info[n]["kind"] if "kind" in info[n] else (meta[info[n]["coll"]]["tags"] or ["なし"])[0] for n in names}
by = defaultdict(list)
for n in names:
    by[tag[n]].append(n)
o += ["", "## 分野ごと（Netzschleuder の最初のタグ）", "",
      "| 分野 | 数 | VCC < 直線 | VCC < CUBu | VCC < 膨らみ | Ink > CUBu（1000） | Ink > CUBu（500） |", "|---|--:|--:|--:|--:|--:|--:|"]
for t, L in sorted(by.items(), key=lambda x: -len(x[1])):
    o.append(f"| {t} | {len(L)} | " + " | ".join(str(sum(bool(ROWS[i][1](R[n], n)) for n in L)) for i in (0, 1, 2, 4, 5)) + " |")
# ノード数と、ノード 1 個あたりのエッジ数で 4 つに分ける（データの数が同じになるように）、と順位相関
import numpy as np
from scipy.stats import spearmanr
G = {n: json.load(open(ROOT / "external" / "datasets" / "built" / f"{n}.json")) for n in names}
feat = {"ノード数": {n: len(G[n]["nodes"]) for n in names}, "エッジ数": {n: len(G[n]["edges"]) for n in names},
        "エッジ数 / ノード数": {n: len(G[n]["edges"]) / len(G[n]["nodes"]) for n in names}}
ratio = {"VCC / 直線の VCC": lambda r: r[V]["vcc"] / r["straight"]["vcc"], "VCC / CUBu の VCC": lambda r: r[V]["vcc"] / r["cubu"]["vcc"],
         "Ink − CUBu の Ink（1000）": lambda r: r[V]["ink_reduction"] - r["cubu"]["ink_reduction"]}
o += ["", "## 大きさ・密度との順位相関（Spearman）", "", "| | " + " | ".join(ratio) + " |", "|---|" + "--:|" * len(ratio)]
for k, F in feat.items():
    o.append(f"| {k} | " + " | ".join(f"{spearmanr([F[n] for n in names], [g(R[n]) for n in names])[0]:+.2f}" for g in ratio.values()) + " |")
for k, F in feat.items():
    L = sorted(names, key=F.get); q = np.array_split(np.array(L), 4)
    o += ["", f"## {k}で 4 つに分けたとき", "", f"| {k}の範囲 | 数 | VCC < 直線 | VCC < CUBu | Ink > CUBu（1000） |", "|---|--:|--:|--:|--:|"]
    for part in q:
        o.append(f"| {F[part[0]]:.4g}〜{F[part[-1]]:.4g} | {len(part)} | " + " | ".join(str(sum(bool(ROWS[i][1](R[n], n)) for n in part)) for i in (0, 1, 4)) + " |")
# 1 個ずつ
o += ["", "## 1 個ずつ", "", "| データ | 集まり | 分野 | ノード | エッジ | VCC 直線 | VCC 提案 | VCC CUBu | 膨らみ | Ink 提案 | Ink CUBu | Ink 500 提案 | Ink 500 CUBu | 長さ 提案 | 長さ CUBu |",
      "|---|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
for n in names:
    r = R[n]; g = json.load(open(ROOT / "external" / "datasets" / "built" / f"{n}.json"))
    o.append(f"| {n} | {info[n]['coll']} | {tag[n]} | {len(g['nodes'])} | {len(g['edges'])} | {r['straight']['vcc']:.3f} | {r[V]['vcc']:.3f} | {r['cubu']['vcc']:.3f} | "
             f"{r[V]['bulge_vcc']:.3f} | {r[V]['ink_reduction']:.1%} | {r['cubu']['ink_reduction']:.1%} | {ink[n, V][0]:.1%} | {ink[n, 'cubu'][0]:.1%} | "
             f"{r[V]['distortion']:.3f} | {r['cubu']['distortion']:.3f} |")
(ROOT / "reports" / f"{STEM}_count_tables.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o[:6 + len(ROWS)]))
