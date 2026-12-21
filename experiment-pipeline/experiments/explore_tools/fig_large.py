"""大規模データの 直線 / 提案手法（GPU 版）/ CUBu を並べた図（reports/21）。1 本の濃さはエッジ数に合わせて薄くする。
    python experiments/explore_tools/fig_large.py reports/figures/21_migration.png migration"""
import sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from fermat_grid_eb import load_dataset
out, name = sys.argv[1:3]
_, pos, s, t = load_dataset(ROOT / f"external/datasets/built/{name}.json")
O = ROOT / "external/datasets/out"
panels = [("Straight", np.stack([pos[s], pos[t]], 1))]
panels += [(k, np.load(O / f"{name}.{m}.npy")) for k, m in (("Ours (GPU)", "ours"), ("CUBu", "cubu"))]
w, h = np.ptp(pos, axis=0) / 10000 + .06
alpha = float(np.clip(1500 / len(s), .02, .3))
fig, ax = plt.subplots(1, 3, figsize=(21 * w / max(w, .5), 7 * h + .3))
for x, (k, L) in zip(ax, panels):
    x.add_collection(LineCollection(L, colors="#1f4e8c", linewidths=.3, alpha=alpha))
    x.scatter(*pos.T, s=min(1.2, 3000 / len(pos)), c="k", linewidths=0, zorder=3)
    x.set_title(f"{k}"); x.set_xlim(-300, pos[:, 0].max() + 300); x.set_ylim(pos[:, 1].max() + 300, -300)
    if name == "airtraffic":          # 元データの y は上向き
        x.invert_yaxis()
    x.set_aspect("equal"); x.axis("off")
fig.tight_layout(pad=.3); fig.savefig(out, dpi=130)
