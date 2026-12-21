"""GPU 版と CPU 版の経路がずれたエッジで、どちらの光路長が短いかを調べる（reports/20）。平滑化の前の経路で比べる。
    python experiments/explore_tools/check_gpu_cost.py airlines
"""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import fermat_grid_eb as cpu  # noqa: E402


def cost(P, pos, src, tgt, d, chunk=64):
    """∫ n_st ds。n_st はノードの点質量の和から直接計算する（グリッドも、どちらの解法も使わない）。"""
    m, eps, R = 64 * d, .3 * d, .2 * d
    K = lambda r2: m * np.exp(-np.sqrt(r2) / R) / np.sqrt(r2 + eps * eps)
    out = np.empty(len(P))
    for i, p in enumerate(P):
        k = 8
        u = (np.arange(k) + .5) / k
        a, b = p[:-1, None], p[1:, None]
        q = (a + (b - a) * u[None, :, None]).reshape(-1, 2)
        others = np.delete(pos, [src[i], tgt[i]], axis=0)
        n = 1 + K(((q[:, None] - others[None]) ** 2).sum(2)).sum(1)
        out[i] = (n * np.repeat(np.linalg.norm(p[1:] - p[:-1], axis=1) / k, k)).sum()
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import fermat_grid_gpu as gpu
    ds = sys.argv[1]
    _, pos, src, tgt = cpu.load_dataset(ROOT / f"{ds}.json")
    par = {**gpu.PAPER, "smooth_iters": 0}
    info = {}
    G = gpu.run_bundling(pos, src, tgt, info=info, **par)
    C = np.asarray(cpu.run_bundling(pos, src, tgt, workers=4, verbose=False, limit=None, **par))
    d = info["d"]
    dev = np.linalg.norm(G - C, axis=2).max(1) / d
    rng = np.random.default_rng(0)
    for name, idx in (("d 以上ずれた", np.flatnonzero(dev > 1)), ("それ以外", np.flatnonzero(dev <= 1))):
        idx = rng.permutation(idx)[:150]
        r = cost(G[idx], pos, src[idx], tgt[idx], d) / cost(C[idx], pos, src[idx], tgt[idx], d)
        print(f"[{ds}] {name}エッジ（{len(idx)} 本）: 光路長の比 GPU/CPU 中央値 {np.median(r):.4f}, "
              f"5% {np.quantile(r, .05):.4f}, 95% {np.quantile(r, .95):.4f}, 最大 {r.max():.4f}")
