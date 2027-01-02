"""reports/37: 解像度 500 と 1000 で Ink（直線に対するインクの減り）を出す。しきい値は評価と同じ 50。
数え方は ink_check36.py と同じ（範囲は全部の曲線とノードを含む正方形）。表を reports/37_walls_ink.md に書く。
    python experiments/explore_tools/ink37.py synth4_pass1 synth4_pass2 ...
    python experiments/explore_tools/ink37.py --set 38 of_FR_europe ...   # reports/38（表は reports/38_context_ink.md）
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from fermat_grid_eb import load_dataset  # noqa: E402
if "--set" not in sys.argv:
    sys.argv[1:1] = ["--set", "37"]
from strong_full import VARIANTS, SET, path  # noqa: E402  （strong_full が --set 37 を sys.argv から取り除く）
OUT = ROOT / "external" / "datasets" / "out"
RES = (500, 1000)


def ink(L, lo, ext, res):
    fig, ax = plt.subplots(figsize=(res / 100, res / 100), dpi=100)
    fig.patch.set_facecolor("black"); ax.set_xlim(0, res); ax.set_ylim(0, res); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.add_collection(LineCollection((L - lo) * res / ext, colors="cyan", linewidths=1.0, alpha=.7, capstyle="projecting"), autolim=False)
    fig.canvas.draw(); im = np.asarray(fig.canvas.buffer_rgba()); plt.close(fig)
    return int(((im[..., 0] < 10) & (im[..., 1] > 50)).sum())


o = [f"# {SET} の Ink を解像度 500 と 1000 で（experiments/explore_tools/ink37.py が作る）", "",
     "直線に対するインクの減り。大きいほど良い。しきい値 50（評価と同じ）。", "",
     "| データ | 描画 | Ink 500 | Ink 1000 |", "|---|---|--:|--:|"]
for name in sys.argv[1:]:
    _, pos, s, t = load_dataset(path(name))          # built になければ <ROOT>/<name>.json（airlines、eurosis）
    C = {"直線": np.stack([pos[s], pos[t]], 1).astype(float)}
    C |= {v: np.load(OUT / f"{name}.{v}.npy").astype(float) for v, *_ in VARIANTS}
    C["cubu"] = np.load(OUT / f"{name}.cubu.npy").astype(float)
    allp = np.concatenate([pos] + [L.reshape(-1, 2) for L in C.values()])
    lo, hi = allp.min(0), allp.max(0); ext = (hi - lo).max(); lo = lo - .02 * ext; ext *= 1.04
    n = {k: [ink(L, lo, ext, r) for r in RES] for k, L in C.items()}
    for k in C:
        if k != "直線":
            o.append(f"| {name if k == VARIANTS[0][0] else ''} | {k} | " + " | ".join(f"{1 - n[k][i] / n['直線'][i]:.1%}" for i in range(len(RES))) + " |")
    print(name, "done", flush=True)
(ROOT / "reports" / {"37": "37_walls_ink.md", "38": "38_context_ink.md", "42": "42_internet_ink.md", "43": "43_nz300_ink.md", "44": "44_nz_sparse_ink.md", "45": "44_ss_sparse_ink.md", "46": "44_nz_sparse2_ink.md", "eb": "45_eb_bench_ink.md"}[SET]).write_text("\n".join(o) + "\n", encoding="utf-8")
