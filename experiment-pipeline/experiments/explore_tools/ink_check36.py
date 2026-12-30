"""reports/36 の Ink が描き方で変わらないかを確かめる。解像度と、インクとみなす明るさのしきい値を変えて、
直線に対するインクの減り（Ink reduction）を出す。評価と同じく、範囲は全部の曲線を含む正方形。
    python experiments/explore_tools/ink_check36.py synth3_ba_n10k_k2 m32_R0.4_cap3
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT)]
from fermat_grid_eb import load_dataset  # noqa: E402
OUT = ROOT / "external" / "datasets" / "out"
name, v = sys.argv[1], sys.argv[2]
_, pos, s, t = load_dataset(ROOT / "external" / "datasets" / "built" / f"{name}.json")
C = {"直線": np.stack([pos[s], pos[t]], 1).astype(float), v: np.load(OUT / f"{name}.{v}.npy").astype(float),
     "CUBu": np.load(OUT / f"{name}.cubu.npy").astype(float)}
allp = np.concatenate([pos] + [L.reshape(-1, 2) for L in C.values()])
lo, hi = allp.min(0), allp.max(0); ext = (hi - lo).max(); lo = lo - .02 * ext; ext *= 1.04


def green(L, res):
    fig, ax = plt.subplots(figsize=(res / 100, res / 100), dpi=100)
    fig.patch.set_facecolor("black"); ax.set_xlim(0, res); ax.set_ylim(0, res); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.add_collection(LineCollection((L - lo) * res / ext, colors="cyan", linewidths=1.0, alpha=.7, capstyle="projecting"), autolim=False)
    fig.canvas.draw(); im = np.asarray(fig.canvas.buffer_rgba()); plt.close(fig)
    return im[..., 1][im[..., 0] < 10]


print(name, v)
for res in (500, 1000, 2000, 4000):
    G = {k: green(L, res) for k, L in C.items()}
    for th in (50, 128, 170):
        n = {k: int((g > th).sum()) for k, g in G.items()}
        print(f"  解像度 {res:4d} しきい値 {th:3d}: 直線が塗る割合 {n['直線'] / res**2:5.1%}  "
              + "  ".join(f"{k} {1 - n[k] / n['直線']:6.1%}" for k in (v, "CUBu")))
