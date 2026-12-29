"""reports/35 の比べる図（大きく描く）: 上限なし、上限 2・3、CUBu。
    python experiments/explore_tools/compare35.py synth2_s0.08_a0_K30_N20k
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
name = sys.argv[1]
_, pos, s, t = load_dataset(ROOT / "external" / "datasets" / "built" / f"{name}.json")
r34 = json.load(open(LOG / f"{name}.s34.eval.json")); r35 = json.load(open(LOG / f"{name}.s35.eval.json"))
P = [("m=64d R=0.2d 上限なし（論文の値）", "m64_R0.2_rect", r34), ("m=64d R=0.2d 上限 2", "m64_R0.2_cap2", r35),
     ("m=64d R=0.2d 上限 3", "m64_R0.2_cap3", r35), ("m=4d R=0.4d 上限なし", "m4_R0.4_rect", r34),
     ("m=4d R=0.4d 上限 3", "m4_R0.4_cap3", r35), ("CUBu", "cubu", r35)]
alpha = float(np.clip(1500 / len(s), .02, .3))
lo, hi = pos.min(0), pos.max(0); w, h = hi - lo
fig, ax = plt.subplots(2, 3, figsize=(18, 12 * h / w + .8))
for x, (lab, v, r) in zip(ax.ravel(), P):
    e = r[v]
    x.add_collection(LineCollection(np.load(OUT / f"{name}.{v}.npy"), colors="#1f4e8c", linewidths=.3, alpha=alpha))
    x.scatter(*pos.T, s=.3, c="k", linewidths=0, zorder=3)
    x.set_title(f"{lab}\nCUBu比 {e['vcc'] / r['cubu']['vcc']:.3f}  Ink {e['ink_reduction']:.0%}", fontname="Yu Gothic")
    x.set_xlim(lo[0] - .05 * w, hi[0] + .05 * w); x.set_ylim(hi[1] + .05 * h, lo[1] - .05 * h); x.set_aspect("equal"); x.axis("off")
fig.tight_layout(pad=.3); fig.savefig(ROOT / "reports" / "figures" / f"35_{name}_compare.png", dpi=110)
