"""大規模データの評価（reports/21）。指標の計算は evaluate.py の関数を使い、エッジを分けて並列に数える。
VCC（正確に数える）、Ink Reduction、曲線の長さの比、凸包の外の曲線長の割合、同じ長さだけ外へ膨らませた線の VCC。
    python experiments/explore_tools/eval_large.py migration airtraffic
    python experiments/explore_tools/eval_large.py --check     # eurosis で論文の評価の値と比べる"""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import evaluate as ev  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from fermat_grid_eb import load_dataset  # noqa: E402
WORKERS, CHUNK = 6, 1000
G = {}


def init(P, src, tgt, h):
    G.update(P=P, src=src, tgt=tgt, tri=ev.Delaunay(P), h=h)


def job(a):
    i, L = a
    s, t = G["src"][i:i + len(L)], G["tgt"][i:i + len(L)]
    c = ev.voronoi_crossing_counts_exact(G["P"], s, t, L, G["tri"])
    S, _, w = ev.densify_by_arclength(L, G["h"])
    return c, w[G["tri"].find_simplex(S) < 0].sum(), w.sum()


def voronoi(pool, L):
    r = list(pool.map(job, [(i, L[i:i + CHUNK]) for i in range(0, len(L), CHUNK)]))
    return np.concatenate([a for a, _, _ in r]), sum(b for _, b, _ in r) / sum(c for _, _, c in r)


def ink(L, lo, ext, res=ev.CANVAS_RES):
    """evaluate.count_ink_pixels と同じ描き方。1 本ずつの plot の代わりに LineCollection を使う。"""
    fig, ax = plt.subplots(figsize=(res / 100, res / 100), dpi=100)
    fig.patch.set_facecolor("black"); ax.set_xlim(0, res); ax.set_ylim(0, res); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.add_collection(LineCollection((L - lo) * res / ext, colors="cyan", linewidths=1.0, alpha=.7, capstyle="projecting"), autolim=False)
    fig.canvas.draw()
    im = np.asarray(fig.canvas.buffer_rgba()); plt.close(fig)
    return int(((im[..., 0] < 10) & (im[..., 1] > 50) & (im[..., 2] > 50)).sum())


def evaluate(pos, src, tgt, curves, bulge=True):
    # 位置が同じノードは 1 つの領域として数える（同じ点にはボロノイ領域を分けられない）
    U, inv = np.unique(pos, axis=0, return_inverse=True)
    inv = inv.ravel()
    straight = pos[src][:, None] + np.linspace(0, 1, ev.N_SAMPLES)[None, :, None] * (pos[tgt] - pos[src])[:, None]
    base = np.linalg.norm(pos[tgt] - pos[src], axis=1)
    ok = base > 1e-9
    length = lambda L: np.linalg.norm(np.diff(L, axis=1), axis=2).sum(1)
    allp = [pos] + [c.reshape(-1, 2) for c in curves.values()]
    lo, hi = np.min([p.min(0) for p in allp], 0), np.max([p.max(0) for p in allp], 0)
    ext = (hi - lo).max(); lo = lo - .02 * ext; ext *= 1.04
    nn = ev.cKDTree(U).query(U, k=2)[0][:, 1]
    out, per = {}, {}
    with ProcessPoolExecutor(WORKERS, initializer=init, initargs=(U, inv[src], inv[tgt], np.median(nn) / ev.VCC_SAMPLE_DIV)) as pool:
        per["straight"], _ = voronoi(pool, straight)
        out["straight"] = {"vcc": per["straight"].mean(), "vcc_total": per["straight"].sum()}
        i0 = ink(straight, lo, ext)
        for k, L in curves.items():
            v, o = voronoi(pool, L)
            per[k] = v
            dis = float((length(L)[ok] / base[ok]).mean())
            out[k] = {"vcc": v.mean(), "vcc_total": v.sum(), "ratio": v.sum() / per["straight"].sum(),
                      "fewer": (v < per["straight"]).mean(), "more": (v > per["straight"]).mean(),
                      "ink_reduction": 1 - ink(L, lo, ext) / i0, "distortion": dis, "outside": o}
            if bulge:
                # 膨らみ量はエッジ長に比例するので、長さの比はどのエッジでも同じ。膨らみ量は 1 本だけで決められる
                amp = ev.match_bulge_distortion([straight[np.argmax(ok)]], pos.mean(0), dis)[0]
                D = pos[tgt] - pos[src]
                nv = np.stack([-D[:, 1], D[:, 0]], 1)        # 長さ L の法線（外向き）
                nv[((nv * ((pos[src] + pos[tgt]) / 2 - pos.mean(0))).sum(1)) < 0] *= -1
                B2 = straight + amp * np.sin(np.pi * np.linspace(0, 1, ev.N_SAMPLES))[None, :, None] * nv[:, None]
                out[k]["bulge_vcc"] = voronoi(pool, B2)[0].mean()
    return {k: {a: float(b) for a, b in v.items()} for k, v in out.items()}, per


def show(name, r, E, V):
    for k, v in r.items():
        print(f"{name:<22} {V:>6} {E:>7} {k:<9} VCC {v['vcc']:8.3f} " + (
            f"直線比 {v['ratio']:.3f}  減/増 {v['fewer']:.0%}/{v['more']:.0%}  Ink {v['ink_reduction']:6.1%}  長さ {v['distortion']:.3f}  "
            f"外 {v['outside']:.1%}  膨らみVCC {v.get('bulge_vcc', float('nan')):.3f}" if k != "straight" else ""), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "--check":
        _, pos, src, tgt = load_dataset(ROOT / "eurosis.json")
        L = np.array(json.load(open(ROOT / "results/runs/eurosis-fermat-2792d74cd5/edges.json")))
        r, _ = evaluate(pos, src, tgt, {"ours": L})
        show("eurosis", r, len(src), len(pos)); sys.exit()
    LOG = ROOT / "results" / "explore_eval" / "large"
    for name in sys.argv[1:]:
        t = time.time()
        _, pos, src, tgt = load_dataset(ROOT / f"external/datasets/built/{name}.json")
        cur = {m: np.load(ROOT / f"external/datasets/out/{name}.{m}.npy").astype(float) for m in ("ours", "cubu")}
        r, per = evaluate(pos, src, tgt, cur)
        show(name, r, len(src), len(pos))
        json.dump(r, open(LOG / f"{name}.eval.json", "w"), indent=1)
        np.savez_compressed(LOG / f"{name}.vcc.npz", **{k: v.astype(np.int32) for k, v in per.items()})
        print(f"  ({time.time() - t:.0f} 秒)", flush=True)
