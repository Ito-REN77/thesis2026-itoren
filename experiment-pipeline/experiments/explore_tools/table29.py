"""reports/29 の全データの表: 論文の値（m = 64d, R = 0.2d）と m = 1d, R = 1.6d を、直線・CUBu と比べる。
    python experiments/explore_tools/table29.py <データ名…>
論文の値は results/explore_eval/large/<name>.eval.json の ours（airlines だけは strong/airlines.eval.json の m64_rect）。
m1_R1.6 と直線・CUBu は results/explore_eval/strong/<name>.s29c.eval.json。"""
import json, statistics as st, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "results" / "explore_eval"
rows = []
for n in sys.argv[1:]:
    r = json.load(open(E / "strong" / f"{n}.s29c.eval.json"))
    p = json.load(open(E / "strong" / "airlines.eval.json"))["m64_rect"] if n == "airlines" else json.load(open(E / "large" / f"{n}.eval.json"))["ours"]
    s = r["straight"]["vcc"]
    rows.append((n, p, r["m1_R1.6_rect"], r["cubu"], s))
o = ["# 29 の全データの表（experiments/explore_tools/table29.py が作る）", "",
     "VCC の比は直線に対するもの。論文は m = 64d, R = 0.2d、新は m = 1d, R = 1.6d（どちらも長方形あり）。", "",
     f"- データの数: {len(rows)}",
     f"- 新の VCC が論文の値より低い: {sum(v['vcc'] < p['vcc'] for _, p, v, c, s in rows)}",
     f"- VCC が直線より低い: 論文 {sum(p['vcc'] < s for _, p, v, c, s in rows)}、新 {sum(v['vcc'] < s for _, p, v, c, s in rows)}",
     f"- VCC が CUBu より低い: 論文 {sum(p['vcc'] < c['vcc'] for _, p, v, c, s in rows)}、新 {sum(v['vcc'] < c['vcc'] for _, p, v, c, s in rows)}",
     f"- VCC の比の中央値: 論文 {st.median(p['vcc'] / s for _, p, v, c, s in rows):.3f}、新 {st.median(v['vcc'] / s for _, p, v, c, s in rows):.3f}",
     f"- Ink の中央値: 論文 {st.median(p['ink_reduction'] for _, p, v, c, s in rows):.1%}、新 {st.median(v['ink_reduction'] for _, p, v, c, s in rows):.1%}",
     f"- 長さの比の中央値: 論文 {st.median(p['distortion'] for _, p, v, c, s in rows):.3f}、新 {st.median(v['distortion'] for _, p, v, c, s in rows):.3f}",
     f"- 凸包の外が 3% を超える: 論文 {sum(p['outside'] > .03 for _, p, v, c, s in rows)}、新 {sum(v['outside'] > .03 for _, p, v, c, s in rows)}",
     f"- 新の VCC が膨らみ（同じ長さだけ外へ膨らませた線）より低い: {sum(v['vcc'] < v['bulge_vcc'] for _, p, v, c, s in rows)}", "",
     "| データ | VCC 比 論文 | 新 | CUBu | Ink 論文 | 新 | 長さ 論文 | 新 | 凸包の外 論文 | 新 |", "|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
for n, p, v, c, s in sorted(rows, key=lambda x: x[2]["vcc"] / x[4]):
    o.append(f"| {n} | {p['vcc'] / s:.3f} | {v['vcc'] / s:.3f} | {c['vcc'] / s:.3f} | {p['ink_reduction']:.1%} | {v['ink_reduction']:.1%} | "
             f"{p['distortion']:.3f} | {v['distortion']:.3f} | {p['outside']:.1%} | {v['outside']:.1%} |")
(ROOT / "reports" / "29_best_tuning_all.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o[:15]))
