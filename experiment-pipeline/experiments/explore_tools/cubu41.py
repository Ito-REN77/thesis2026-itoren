"""reports/41: CUBu の VCC が直線より大きく悪くなるデータを探す。論文の値で評価した実データすべて（tally40.py と同じ範囲）について、
CUBu の VCC / 直線の VCC（cubu_str）を並べ、データの形の特徴量（features30.py と同じ）との順位相関を出す。
    python experiments/explore_tools/cubu41.py        # 表を reports/41_cubu_worst_tables.md に、値を results/explore_eval/cubu41.json に書く
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]
import tally40 as T          # noqa: E402  （読み込むと tally40 の表も書き直される。中身は同じ）
from features30 import features, B  # noqa: E402
cache = ROOT / "results" / "explore_eval" / "cubu41.json"
old = json.loads(cache.read_text()) if cache.exists() else {}
rows = {}
for n, g in T.groups.items():
    if n.startswith("synth") or (x := T.load(n)) is None:
        continue
    st, o, c = x
    f = old.get(n) or features(B / f"{n}.json")
    rows[n] = {**{k: f[k] for k in ("N", "E", "mid_med", "mid_far", "len_med", "len_p90", "deg", "fill")}, "group": g,
               "cubu_str": c["vcc"] / st["vcc"], "ours_str": o["vcc"] / st["vcc"], "ours_cubu": o["vcc"] / c["vcc"],
               "cubu_ink": c["ink_reduction"], "ours_ink": o["ink_reduction"], "cubu_len": c["distortion"]}
cache.write_text(json.dumps(rows, indent=1))
K = ["N", "E", "mid_med", "mid_far", "len_med", "len_p90", "deg", "fill", "cubu_ink", "cubu_len"]
y = np.array([r["cubu_str"] for r in rows.values()])
o = ["# 41 CUBu の VCC が悪くなるデータ（experiments/explore_tools/cubu41.py が作る）", "",
     f"論文の値で評価した実データ {len(rows)} 個。cubu_str = CUBu の VCC / 直線の VCC（大きいほど CUBu が悪い）。ours_str、ours_cubu も同じ向きの比。", "",
     "## 特徴量と cubu_str の順位相関（Spearman）", "", "| 特徴量 | ρ |", "|---|--:|"]
for k in K:
    o.append(f"| {k} | {spearmanr([r[k] for r in rows.values()], y)[0]:+.2f} |")
o += ["", "## cubu_str の大きい順（上位 25）", "", "| データ | 回 | cubu_str | ours_str | ours_cubu | N | E | len_med | mid_med | deg | fill |", "|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
S = sorted(rows.items(), key=lambda kv: -kv[1]["cubu_str"])
for n, r in S[:25]:
    o.append(f"| {n} | {r['group']} | {r['cubu_str']:.3f} | {r['ours_str']:.3f} | {r['ours_cubu']:.3f} | {r['N']} | {r['E']} | {r['len_med']:.1f} | {r['mid_med']:.2f} | {r['deg']:.1f} | {r['fill']:.1f} |")
o += ["", "## cubu_str の小さい順（下位 10）", "", "| データ | 回 | cubu_str | ours_str | ours_cubu | N | E | len_med | mid_med | deg | fill |", "|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
for n, r in S[-10:]:
    o.append(f"| {n} | {r['group']} | {r['cubu_str']:.3f} | {r['ours_str']:.3f} | {r['ours_cubu']:.3f} | {r['N']} | {r['E']} | {r['len_med']:.1f} | {r['mid_med']:.2f} | {r['deg']:.1f} | {r['fill']:.1f} |")
(ROOT / "reports" / "41_cubu_worst_tables.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o))
