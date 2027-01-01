"""reports/40: 論文の値で Ink が CUBu より良かった実データを、直線・提案手法・CUBu で並べて描き、解像度 500 と 1000 の Ink を数える。
    python experiments/explore_tools/ink_good40.py cora_fr citeseer_fr ...
図は reports/figures/40_ink_good.png、表は reports/40_ink_good.md。Ink の数え方は ink37.py と同じ（関数を写した）。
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


def ink(L, lo, ext, res):
    """ink37.py と同じ数え方（ink37.py は読み込むと本体が動くので写した）。"""
    fig, ax = plt.subplots(figsize=(res / 100, res / 100), dpi=100)
    fig.patch.set_facecolor("black"); ax.set_xlim(0, res); ax.set_ylim(0, res); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.add_collection(LineCollection((L - lo) * res / ext, colors="cyan", linewidths=1.0, alpha=.7, capstyle="projecting"), autolim=False)
    fig.canvas.draw(); im = np.asarray(fig.canvas.buffer_rgba()); plt.close(fig)
    return int(((im[..., 0] < 10) & (im[..., 1] > 50)).sum())

OUT = ROOT / "external" / "datasets" / "out"
names = sys.argv[1:]
fig, ax = plt.subplots(len(names), 3, figsize=(15, 5 * len(names)))
o = ["# 40 Ink が CUBu より良かったデータの、解像度 500 と 1000 の Ink（experiments/explore_tools/ink_good40.py が作る）", "",
     "| データ | 提案手法 500 | CUBu 500 | 提案手法 1000 | CUBu 1000 |", "|---|--:|--:|--:|--:|"]
for row, name in zip(ax, names):
    _, pos, s, t = load_dataset(ROOT / "external" / "datasets" / "built" / f"{name}.json")
    r = json.load(open(ROOT / "results" / "explore_eval" / "large" / f"{name}.eval.json"))
    C = {"直線": np.stack([pos[s], pos[t]], 1).astype(float), "提案手法": np.load(OUT / f"{name}.ours.npy").astype(float),
         "CUBu": np.load(OUT / f"{name}.cubu.npy").astype(float)}
    allp = np.concatenate([pos] + [L.reshape(-1, 2) for L in C.values()])
    lo, hi = allp.min(0), allp.max(0); ext = (hi - lo).max(); lo2 = lo - .02 * ext; ext2 = ext * 1.04
    n = {k: [ink(L, lo2, ext2, res) for res in (500, 1000)] for k, L in C.items()}
    red = {k: [1 - n[k][i] / n["直線"][i] for i in range(2)] for k in C}
    o.append(f"| {name} | {red['提案手法'][0]:.1%} | {red['CUBu'][0]:.1%} | {red['提案手法'][1]:.1%} | {red['CUBu'][1]:.1%} |")
    alpha = float(np.clip(1500 / len(s), .02, .3))
    for x, (k, L) in zip(row, C.items()):
        x.add_collection(LineCollection(L, colors="#1f4e8c", linewidths=.3, alpha=alpha))
        x.scatter(*pos.T, s=.5, c="k", linewidths=0, zorder=3)
        e = r["straight" if k == "直線" else "ours" if k == "提案手法" else "cubu"]
        sub = "" if k == "直線" else f"\nVCC {e['vcc']:.2f}  Ink(1000) {red[k][1]:.1%}  Ink(500) {red[k][0]:.1%}  長さ {e['distortion']:.2f}"
        x.set_title(f"{name}  {k}" + sub, fontname="Yu Gothic", fontsize=10)
        x.set_xlim(lo[0], hi[0]); x.set_ylim(hi[1], lo[1]); x.set_aspect("equal"); x.axis("off")
    print(name, flush=True)
fig.tight_layout(pad=.4); fig.savefig(ROOT / "reports" / "figures" / "40_ink_good.png", dpi=90)
(ROOT / "reports" / "40_ink_good.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o))
