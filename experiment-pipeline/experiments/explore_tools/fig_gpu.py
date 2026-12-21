"""Brightkite（米国本土）の 直線 / 提案手法（GPU 版）/ CUBu を並べた図（reports/20）。
    python experiments/explore_tools/fig_gpu.py 0.5 reports/figs/20_brightkite.png"""
import json, sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "baselines"))
from common_io import load_dataset
s, out = sys.argv[1], sys.argv[2]
_, pos, edges = load_dataset(ROOT / f"external/brightkite/brightkite_us_{s}.json")
g = ROOT / "results/explore_eval/gpu" / f"bk{s}"
panels = [("Straight", [pos[[a, b]] for a, b in edges])]
for t, f in (("Ours (GPU)", "fermat"), ("CUBu", "cubu")):
    panels.append((t, [np.asarray(p) for p in json.load(open(g / f"{f}.json"))]))
fig, ax = plt.subplots(1, 3, figsize=(18, 4.6))
for x, (t, p) in zip(ax, panels):
    x.add_collection(LineCollection(p, colors="#1f4e8c", linewidths=.25, alpha=.12))
    x.scatter(*pos.T, s=.6, c="k", linewidths=0)
    x.set_title(t); x.set_xlim(-200, 10200); x.set_ylim(pos[:, 1].max() + 200, -200); x.set_aspect("equal"); x.axis("off")
fig.tight_layout(pad=.3); Path(out).parent.mkdir(parents=True, exist_ok=True); fig.savefig(out, dpi=150)
