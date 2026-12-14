"""CUBu: Universal Real-Time Bundling for Large Graphs（van der Zwan, Codreanu & Telea, IEEE TVCG 2016）の
基本（無向）バンドリングを CPU で実装したもの。

原論文 Sec. 3.1 の 4 段階を pN 回くり返す:
  1. 密度: 全標本点（sites）の個数マップ C を作り、半径 pR の Epanechnikov 核で畳み込む（式 3。
     GPU の gathering と同じ値。ここでは FFT で畳み込む）
  2. 移流: 密度の正規化勾配を、エッジの法線 n_j に射影した向きへ距離 pR だけ動かす（式 5）。
     接線方向のずれを打ち消すため。端点は動かさない
  3. 取り直し: 3 反復に 1 回（原論文「3..4 回に 1 回」）。間隔は δ + rδ/10（r は [-1, 1] の一様乱数）
  4. 平滑化: 3 反復に 1 回。幅 L の 1D ラプラシアン（式 6）、λ = 0.5、L = 10（原論文の値）
  pR は反復ごとに少しずつ縮める（原論文 Sec. 3.1「a small fraction」。率は書かれていないので --decay で与える）
既定値（原論文 Sec. 5.1）: pR = 描画の 5%、pN = 15、画像 pI = 1024²、標本間隔 = 10 ピクセルに 1 点。
バンドルの緩和（relaxation、Sec. 5.4）は対話的に使う後処理なので使わない。
勾配は有限差分（原論文 Sec. 3.1）。乱数の種は固定（--seed）。

    python baselines/cubu.py --dataset airlines.json --out out.json [--pR 0.05 --iterations 15 --decay 0.9]
"""
from __future__ import annotations

import argparse
import time

import numpy as np
from scipy.signal import fftconvolve

from common_io import load_dataset, resample, save
from kdeeb import bilinear, epanechnikov


def resample_jitter(p: np.ndarray, delta: float, rng: np.random.Generator) -> np.ndarray:
    """弧長に沿って、間隔 δ + rδ/10（r ∈ [-1, 1]）で取り直す。端点は保つ"""
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    arc = np.concatenate([[0.0], np.cumsum(seg)])
    L = arc[-1]
    if L < delta:
        return np.stack([p[0], p[-1]])
    n_max = int(L / (0.9 * delta)) + 2
    steps = delta * (1 + rng.uniform(-1, 1, n_max) / 10)
    s = np.cumsum(steps)
    s = s[s < L - 0.5 * delta]
    t = np.concatenate([[0.0], s, [L]])
    return np.stack([np.interp(t, arc, p[:, 0]), np.interp(t, arc, p[:, 1])], axis=1)


def laplacian(p: np.ndarray, lam: float, L: int) -> np.ndarray:
    """式 6: x ← (1-λ)x + λ·mean(x_{i-L..i+L})。端点は固定、端近くは窓を縮める"""
    n = len(p)
    if n <= 2:
        return p
    c = np.vstack([np.zeros((1, 2)), np.cumsum(p, axis=0)])
    i = np.arange(1, n - 1)
    w = np.minimum(np.minimum(i, n - 1 - i), L)
    mean = (c[i + w + 1] - c[i - w]) / (2 * w + 1)[:, None]
    q = p.copy()
    q[1:-1] = (1 - lam) * p[1:-1] + lam * mean
    return q


def normals(p: np.ndarray) -> np.ndarray:
    """各点での単位法線（中心差分の接線を 90 度回したもの）"""
    tng = np.gradient(p, axis=0)
    tng /= np.maximum(np.linalg.norm(tng, axis=1, keepdims=True), 1e-12)
    return np.stack([-tng[:, 1], tng[:, 0]], axis=1)


def cubu(A, B, pR=0.05, iterations=15, decay=0.9, image=1024, delta=None, lam=0.5, L=10,
         every=3, seed=0, verbose=True):
    """A, B: (E,2) 端点（0〜1 の座標）。返り値はエッジごとの折れ線（0〜1 の座標）"""
    rng = np.random.default_rng(seed)
    delta = 10.0 / image if delta is None else delta
    paths = [resample_jitter(np.stack([a, b]), delta, rng) for a, b in zip(A, B)]
    h = pR
    t0 = time.perf_counter()
    for it in range(iterations):
        lens = [len(p) for p in paths]
        pts = np.concatenate(paths)
        cells = pts * (image - 1)
        C, _, _ = np.histogram2d(cells[:, 1], cells[:, 0], bins=image,
                                 range=[[0, image - 1], [0, image - 1]])
        rho = fftconvolve(C, epanechnikov(h * (image - 1)), mode="same")
        gy, gx = np.gradient(rho)
        g = np.stack([bilinear(gx, cells), bilinear(gy, cells)], axis=-1)
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
        new, k = [], 0
        last = it == iterations - 1
        for p, n in zip(paths, lens):
            gi = g[k:k + n]
            k += n
            nj = normals(p)
            q = p + h * np.sum(gi * nj, axis=1, keepdims=True) * nj     # 式 5
            q[0], q[-1] = p[0], p[-1]
            if (it + 1) % every == 0 or last:
                q = resample_jitter(laplacian(q, lam, L), delta, rng)
            new.append(q)
        paths = new
        if verbose:
            print(f"iter {it + 1}/{iterations}: pR={h:.4g}, sites={len(pts)} ({time.perf_counter() - t0:.1f}s)")
        h *= decay
    return paths


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pR", type=float, default=0.05, help="初期の核半径（描画の大きさに対する比。原論文 5%%）")
    ap.add_argument("--iterations", type=int, default=15, help="反復回数 pN（原論文 15）")
    ap.add_argument("--decay", type=float, default=0.9, help="反復ごとの pR の縮小率（原論文に値なし）")
    ap.add_argument("--image", type=int, default=1024, help="画像の解像度 pI（原論文の図は 1024）")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    _, pos, edges = load_dataset(a.dataset)
    lo, ext = pos.min(axis=0), (pos.max(axis=0) - pos.min(axis=0)).max()
    unit = (pos - lo) / ext
    src = np.array([s for s, _ in edges])
    tgt = np.array([t for _, t in edges])
    print(f"nodes={len(pos)}, edges={len(edges)}, pR={a.pR}, iterations={a.iterations}, "
          f"decay={a.decay}, image={a.image}")
    paths = cubu(unit[src], unit[tgt], a.pR, a.iterations, a.decay, a.image, seed=a.seed)
    save([resample(p * ext + lo) for p in paths], a.out)


if __name__ == "__main__":
    main()
