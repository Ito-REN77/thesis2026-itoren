"""reports/37 の図: 直線、提案手法（選んだ組）、CUBu を並べ、各評価を書く。エッジのないノード（壁）は灰色、端点は黒。
    python experiments/explore_tools/compare37.py synth4_pass2 m64_R0.2_rect
    python experiments/explore_tools/compare37.py of_FR_europe m64_R0.2_rect 38     # reports/38（3 番目は組の番号）
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT)]
from fermat_grid_eb import load_dataset  # noqa: E402
OUT = ROOT / "external" / "datasets" / "out"
LOG = ROOT / "results" / "explore_eval" / "strong"
name, v = sys.argv[1], sys.argv[2]
SET = sys.argv[3] if len(sys.argv) > 3 else "37"
_, pos, s, t = load_dataset(ROOT / "external" / "datasets" / "built" / f"{name}.json")
r = json.load(open(LOG / f"{name}.s{SET}.eval.json"))
deg = np.bincount(np.r_[s, t], minlength=len(pos))
P = [("直線", np.stack([pos[s], pos[t]], 1), None), (f"提案手法 {v}", np.load(OUT / f"{name}.{v}.npy"), r[v]), ("CUBu", np.load(OUT / f"{name}.cubu.npy"), r["cubu"])]
alpha = float(np.clip(1500 / len(s), .02, .3))
lo, hi = pos.min(0), pos.max(0); w, h = hi - lo
fig, ax = plt.subplots(1, 3, figsize=(21, 7 * h / w + 1.2))
for x, (lab, L, e) in zip(ax, P):
    x.scatter(*pos[deg == 0].T, s=.3 if len(pos) > 5000 else 2, c="#bbbbbb", linewidths=0, zorder=1)
    x.add_collection(LineCollection(L, colors="#1f4e8c", linewidths=.3 if len(s) > 3000 else .8, alpha=alpha, zorder=2))
    x.scatter(*pos[deg > 0].T, s=.8, c="k", linewidths=0, zorder=3)
    sub = "" if e is None else (f"\nVCC {e['vcc']:.2f}  Ink {e['ink_reduction']:.1%}  長さ {e['distortion']:.3f}  "
                                f"凸包の外 {e['outside']:.1e}  膨らみVCC {e['bulge_vcc']:.2f}")
    x.set_title(lab + sub, fontname="Yu Gothic")
    x.set_xlim(lo[0] - .03 * w, hi[0] + .03 * w); x.set_ylim(hi[1] + .03 * h, lo[1] - .03 * h); x.set_aspect("equal"); x.axis("off")
fig.tight_layout(pad=.3); fig.savefig(ROOT / "reports" / "figures" / f"{SET}_{name}_{v}.png", dpi=110)
