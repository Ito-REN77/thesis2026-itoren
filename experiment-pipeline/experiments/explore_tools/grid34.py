"""reports/34 の図。1 つのデータで m（行）と R（列）を振った結果を並べる。各マスの上に、VCC の CUBu に対する比と Ink を書く。
    python experiments/explore_tools/grid34.py synth2_s0.08_a0_K30_N20k
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from fermat_grid_eb import load_dataset  # noqa: E402
OUT = ROOT / "external" / "datasets" / "out"
LOG = ROOT / "results" / "explore_eval" / "strong"
MS, RS = (1, 4, 16, 64, 256), (0.1, 0.2, 0.4, 0.8, 1.6)

name = sys.argv[1]
f = ROOT / "external" / "datasets" / "built" / f"{name}.json"
_, pos, s, t = load_dataset(f)
r = json.load(open(LOG / f"{name}.s34.eval.json"))
alpha = float(np.clip(1500 / len(s), .02, .3))
lo, hi = pos.min(0), pos.max(0); w, h = hi - lo
fig, ax = plt.subplots(len(MS), len(RS), figsize=(3.2 * len(RS), 3.2 * len(MS) * h / w + .8))
for i, m in enumerate(MS):
    for j, R in enumerate(RS):
        v = f"m{m:g}_R{R:g}_rect"; x = ax[i, j]; e = r[v]
        x.add_collection(LineCollection(np.load(OUT / f"{name}.{v}.npy"), colors="#1f4e8c", linewidths=.25, alpha=alpha))
        x.set_title(f"m={m:g}d R={R:g}d\nCUBu比 {e['vcc'] / r['cubu']['vcc']:.3f}  Ink {e['ink_reduction']:.0%}", fontsize=9,
                    fontname="Yu Gothic")
        x.set_xlim(lo[0] - .05 * w, hi[0] + .05 * w); x.set_ylim(hi[1] + .05 * h, lo[1] - .05 * h)
        x.set_aspect("equal"); x.axis("off")
fig.tight_layout(pad=.3)
fig.savefig(ROOT / "reports" / "figures" / f"34_{name}_grid.png", dpi=110); plt.close(fig)
