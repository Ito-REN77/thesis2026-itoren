"""
グリッド上の大域最小時間経路によるエッジバンドリング（フェルマーの原理）。

fermat_lens_eb.py は折れ線を光路長 L = ∫n ds の勾配で降下させる **局所**解法で、
初期直線の近くの測地線にしか行けない。ここでは fermat_grid_path.py と同じく
屈折率グリッド上の最小時間経路を直接求めるので、各エッジについて

    L = ∫ n ds ,   n(p) = 1 + Σ_i m_i · e^{-|p-q_i|/R} / √(|p - q_i|² + ε²)

の **大域最小**（グリッドの離散化の範囲で）が得られる。初期値の揺らぎも
降下ステップも要らず、クラスタをどちら回りで避けるかも解が選ぶ。

場の定義は CLAUDE.md の確定事項どおり：
  ・場は全ノードの合計（近傍密度で質量を割らない）。ただし長距離の裾は遮蔽 e^{-r/R} で切る。
    切らないと 1/r の裾が足し合わさって n の底が上がり、どれだけ質量を上げても光が曲がらない。
  ・発散対策は星ごとのソフトニング ε（星の半径）。r_g とは連動させない
    （連動させると山の幅と重さが同時に動いて強さを調整できない）。
  ・エッジごとに端点 s,t の寄与を差し引く（除外方式）。1-hop 近傍まで広げるのは
    遮蔽後は不要で、--exclusion-hops 1 で従来どおりにも戻せる。

実装：
  1. 全ノードの n をグローバルなグリッドに 1 回だけ作る（FFT 畳み込み）
  2. エッジごとに、そのエッジを含む小窓を切り出し、除外ノードの寄与を解析式で引く
  3. その小窓で Fast Marching（速度 1/n）→ 終点から勾配降下で経路を復元
  4. 弧長で等間隔に取り直して (E, samples, 2) にまとめ、evaluate.py 形式で保存

使い方：
    python fermat_grid_eb.py --rg-rel 0.12 --limit 200      # 試し
    python fermat_grid_eb.py --rg-rel 0.12 --workers 8      # 全エッジ
"""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from pathlib import Path

import numpy as np
import skfmm

from gravity_lens_eb import (
    WINDOW_SIZE, SCRIPT_DIR, load_dataset, build_exclusion,
    build_potential_field, total_length, save_result, save_png,
)
from schwarzschild_eb import B_CRIT_OVER_RG, node_schwarzschild_radii, layout_scale
from fermat_grid_path import trace_gradient_path


# ---------------------------------------------------------------- 場
def kernel(r2: np.ndarray, eps: float, screen: float | None) -> np.ndarray:
    """1 つの星が屈折率に与える寄与 K(r)（質量 1 あたり）。

    screen=None  : K = 1/√(r²+ε²)              … ニュートン（CLAUDE.md の既定）
    screen=R     : K = e^{-r/R}/√(r²+ε²)       … 遮蔽（湯川型）。近傍はそのままで
                   長距離の裾だけを切る。1285 ノードの裾が足し合わさってできる
                   「大きな滑らかな器」を消し、クラスタ核と背景のコントラストを上げる。
                   器の中では相対的な ∇n/n が小さく、どれだけ質量を上げても
                   光が曲がらない（実測で確認済み）ため、曲げたいならここを変えるしかない。
    """
    r2e = r2 + eps * eps
    k = 1.0 / np.sqrt(r2e)
    if screen is not None and screen > 0:
        k *= np.exp(-np.sqrt(r2) / screen)
    return k


def build_n_grid(pos: np.ndarray, rg_arr: np.ndarray, eps: float,
                 grid_size: float, screen: float | None = None,
                 pad_frac: float = 0.15) -> dict:
    """n = 1 + Σ_i m_i K(|p - q_i|) をグローバルなグリッドに作る。"""
    if screen is None:
        # ニュートンは既存の FFT 実装（キャッシュ付き）をそのまま使う
        field = build_potential_field(pos, rg_arr, eps, grid_size, with_phi=True)
        return {"n": 1.0 - field["phi"], "origin": field["origin"],
                "grid": field["grid"], "size": field["n"]}

    from scipy.signal import fftconvolve
    from gravity_lens_eb import _cic_deposit
    pad = pad_frac * WINDOW_SIZE
    origin = -pad
    ncell = int(math.ceil((WINDOW_SIZE + 2 * pad) / grid_size))
    M = _cic_deposit(pos, rg_arr, origin, grid_size, ncell).astype(np.float32)
    off = ((np.arange(2 * ncell - 1) - (ncell - 1)) * grid_size).astype(np.float32)
    R2 = off[None, :] ** 2 + off[:, None] ** 2
    ker = kernel(R2, eps, screen).astype(np.float32)
    sl = slice(ncell - 1, 2 * ncell - 1)
    n_grid = 1.0 + fftconvolve(M, ker, mode="full")[sl, sl].astype(np.float64)
    return {"n": n_grid, "origin": origin, "grid": grid_size, "size": ncell}


def cell_of(p: np.ndarray, origin: float, grid: float) -> tuple[float, float]:
    """世界座標 (x, y) → グリッドの (row, col)（連続値）。sample_grad と同じ規約。"""
    return ((p[1] - origin) / grid - 0.5, (p[0] - origin) / grid - 0.5)


def world_of(rc: np.ndarray, origin: float, grid: float) -> np.ndarray:
    """グリッドの (row, col) → 世界座標 (x, y)。"""
    out = np.empty_like(rc)
    out[..., 0] = origin + (rc[..., 1] + 0.5) * grid
    out[..., 1] = origin + (rc[..., 0] + 0.5) * grid
    return out


def build_exclusion_hops(src, tgt, hops: int):
    """除外集合。hops=0 は端点 {s,t} だけ（近傍は除外しない）。

    gravity_lens_eb.build_exclusion は hops=0 でも {s,t} ∪ N(s) ∪ N(t) を返すので、
    「近傍除外が本当に要るのか」を測るために端点のみの版をここで作る。
    端点自身は必ず外す。外さないと始点が自分の星の井戸の底に埋まり、
    光が出られない（n が端点で最大になる）。"""
    if hops >= 1:
        return build_exclusion(src, tgt, hops)
    flat = np.empty(2 * len(src), dtype=np.int64)
    flat[0::2] = src
    flat[1::2] = tgt
    counts = np.full(len(src), 2, dtype=np.int64)
    offsets = np.concatenate([[0], np.cumsum(counts)])
    return flat, counts, offsets


# ---------------------------------------------------------------- 1 エッジ
def solve_edge(j: int, pos: np.ndarray, src: np.ndarray, tgt: np.ndarray,
               rg_arr: np.ndarray, eps: float, G: dict,
               excl: tuple | None, margin_rel: float, min_margin: float,
               init_radius: float, step: float,
               screen: float | None = None) -> tuple[np.ndarray, dict]:
    """エッジ j の最小時間経路を求めて世界座標の点列 (M,2) で返す。"""
    origin, grid = G["origin"], G["grid"]
    H, W = G["n"].shape
    ps, pt = pos[src[j]], pos[tgt[j]]
    seg_len = float(np.hypot(*(pt - ps)))

    # --- 小窓を切り出す（経路が迂回する余地を margin で確保する）
    margin = max(margin_rel * seg_len, min_margin)
    lo_x, hi_x = min(ps[0], pt[0]) - margin, max(ps[0], pt[0]) + margin
    lo_y, hi_y = min(ps[1], pt[1]) - margin, max(ps[1], pt[1]) + margin
    c0 = int(np.clip(math.floor((lo_x - origin) / grid - 0.5), 0, W - 1))
    c1 = int(np.clip(math.ceil((hi_x - origin) / grid - 0.5), 0, W - 1))
    r0 = int(np.clip(math.floor((lo_y - origin) / grid - 0.5), 0, H - 1))
    r1 = int(np.clip(math.ceil((hi_y - origin) / grid - 0.5), 0, H - 1))
    n_win = G["n"][r0:r1 + 1, c0:c1 + 1].copy()
    hw, ww = n_win.shape

    # --- 除外：端点 s,t とその 1-hop 近傍の寄与を解析式で引く
    clipped = 0.0
    if excl is not None:
        flat, counts, offsets = excl
        ids = flat[offsets[j]:offsets[j + 1]]
        xs = origin + (np.arange(c0, c1 + 1) + 0.5) * grid
        ys = origin + (np.arange(r0, r1 + 1) + 0.5) * grid
        X = xs[None, :]
        Y = ys[:, None]
        for i in ids:
            dx = X - pos[i, 0]
            dy = Y - pos[i, 1]
            n_win -= rg_arr[i] * kernel(dx * dx + dy * dy, eps, screen)
        # 引き算の後に n < 1（= 超光速）が残ることがある。グリッド（CIC + 畳み込み）
        # と解析式の食い違いによる数値誤差で、場そのものをクリップしているのではない。
        bad = n_win < 1.0
        if bad.any():
            clipped = float(bad.mean())
            n_win[bad] = 1.0

    rs, cs = cell_of(ps, origin, grid)
    rt, ct = cell_of(pt, origin, grid)
    start = (int(round(rs)) - r0, int(round(cs)) - c0)
    goal = (int(round(rt)) - r0, int(round(ct)) - c0)
    start = (int(np.clip(start[0], 0, hw - 1)), int(np.clip(start[1], 0, ww - 1)))
    goal = (int(np.clip(goal[0], 0, hw - 1)), int(np.clip(goal[1], 0, ww - 1)))

    info = {"cells": hw * ww, "clipped": clipped, "border": 0.0}
    if math.hypot(goal[0] - start[0], goal[1] - start[1]) <= init_radius + step:
        return np.stack([ps, pt]), info          # 1〜2 セルしか離れていないエッジ

    # --- Fast Marching（速度 = 1/n）→ 終点から勾配降下で経路を復元
    rr, cc = np.meshgrid(np.arange(hw), np.arange(ww), indexing="ij")
    phi = np.hypot(rr - start[0], cc - start[1]) - init_radius
    T = skfmm.travel_time(phi, speed=1.0 / n_win, dx=grid)
    T = np.ma.filled(np.ma.masked_invalid(T), np.inf)
    path_rc = trace_gradient_path(T, start, goal, h=grid, step=step,
                                  tol=init_radius + step)

    # 窓の縁に張り付いていたら margin 不足（迂回を窓が邪魔した可能性）
    on_border = ((path_rc[:, 0] <= 0.5) | (path_rc[:, 0] >= hw - 1.5) |
                 (path_rc[:, 1] <= 0.5) | (path_rc[:, 1] >= ww - 1.5))
    info["border"] = float(on_border.mean())

    path_rc[:, 0] += r0
    path_rc[:, 1] += c0
    P = world_of(path_rc, origin, grid)
    P[0] = ps
    P[-1] = pt
    return P, info


# ---------------------------------------------------------------- 後処理
def resample_path(P: np.ndarray, n_samples: int) -> np.ndarray:
    """1 本の折れ線を弧長で等間隔に n_samples 点へ取り直す。端点は固定。"""
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    arc = np.concatenate([[0.0], np.cumsum(d)])
    if arc[-1] < 1e-12:
        return np.repeat(P[:1], n_samples, axis=0)
    u = arc / arc[-1]
    t = np.linspace(0.0, 1.0, n_samples)
    out = np.stack([np.interp(t, u, P[:, 0]), np.interp(t, u, P[:, 1])], axis=1)
    out[0] = P[0]
    out[-1] = P[-1]
    return out


def smooth_paths(P: np.ndarray, iters: int, lam: float) -> np.ndarray:
    """ラプラシアン平滑化（端点固定）。グリッド由来の階段状のカクつきを均す。

    メトリケーション誤差（16 近傍でも残る、マス目に沿った折れ）を取るためで、
    経路を短くするためではない。lam·iters を上げすぎると障害物を横切るので、
    既定は弱くしてある。"""
    if iters <= 0 or lam <= 0:
        return P
    Q = P.copy()
    for _ in range(iters):
        Q[:, 1:-1, :] += lam * (Q[:, :-2, :] - 2 * Q[:, 1:-1, :] + Q[:, 2:, :])
    return Q


# ---------------------------------------------------------------- 並列実行
_W: dict = {}


def _init_worker(payload: dict) -> None:
    _W.update(payload)


def _run_edge(j: int) -> tuple[np.ndarray, dict]:
    return solve_edge(j, _W["pos"], _W["src"], _W["tgt"], _W["rg_arr"], _W["eps"],
                      _W["G"], _W["excl"], _W["margin_rel"], _W["min_margin"],
                      _W["init_radius"], _W["step"], _W["screen"])


def run_bundling(pos, src, tgt, rg_rel=0.9, grid_rel=0.25, rg_mode="uniform",
                 eps_rel=None, screen_rel=None,
                 exclusion=True, exclusion_hops=1, margin_rel=0.4,
                 min_margin_rel=6.0, init_radius=1.5, step=0.5,
                 n_samples=100, smooth_iters=8, smooth_lambda=0.25,
                 limit=None, workers=1, verbose=True):
    """全エッジについてグリッド上の最小時間経路を求め、(E, n_samples, 2) を返す。"""
    d_nn = layout_scale(pos)
    rg = rg_rel * d_nn
    # ソフトニング ε（= 星の半径）。既定はシュバルツシルトの臨界衝突径 √(27/4)·r_g に
    # 合わせるが、eps_rel を与えれば r_g から切り離して独立に指定できる
    # （CLAUDE.md のソフトニング形 -m/√(r²+ε²) そのもの）。
    eps = (eps_rel * d_nn) if eps_rel is not None else B_CRIT_OVER_RG * rg
    # screen_rel <= 0 または None を渡すと遮蔽なし（純ニュートン）に戻る
    screen = (screen_rel * d_nn) if (screen_rel is not None and screen_rel > 0) else None
    grid_size = grid_rel * d_nn
    rg_arr = node_schwarzschild_radii(len(pos), src, tgt, rg, rg_mode)

    G = build_n_grid(pos, rg_arr, eps, grid_size, screen)
    excl = build_exclusion_hops(src, tgt, exclusion_hops) if exclusion else None
    E = len(src) if limit is None else min(limit, len(src))
    if verbose:
        scr = "なし(ニュートン)" if screen is None else f"{screen:.0f}px"
        print(f"   d_nn = {d_nn:.1f}px → r_g = {rg:.2f}px, ε = {eps:.1f}px, "
              f"遮蔽長 = {scr}, grid = {grid_size:.1f}px ({G['size']}×{G['size']})")
        print(f"   n: min={G['n'].min():.3f} median={np.median(G['n']):.3f} "
              f"max={G['n'].max():.1f}")
        if excl is not None:
            print(f"   除外集合の平均サイズ: {excl[1].mean():.1f} ノード/エッジ")

    payload = dict(pos=pos, src=src, tgt=tgt, rg_arr=rg_arr, eps=eps, screen=screen, G=G,
                   excl=excl, margin_rel=margin_rel,
                   min_margin=min_margin_rel * d_nn,
                   init_radius=init_radius, step=step)

    t0 = time.perf_counter()
    paths: list[np.ndarray] = [None] * E          # type: ignore[list-item]
    infos: list[dict] = [None] * E                # type: ignore[list-item]
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker,
                                 initargs=(payload,)) as ex:
            for j, (P, info) in enumerate(ex.map(_run_edge, range(E), chunksize=32)):
                paths[j], infos[j] = P, info
                if verbose and (j + 1) % 1000 == 0:
                    print(f"   {j+1}/{E} edges  ({time.perf_counter()-t0:.0f}s)")
    else:
        _init_worker(payload)
        for j in range(E):
            paths[j], infos[j] = _run_edge(j)
            if verbose and (j + 1) % 500 == 0:
                print(f"   {j+1}/{E} edges  ({time.perf_counter()-t0:.0f}s)")

    P = np.stack([resample_path(p, n_samples) for p in paths])
    P = smooth_paths(P, smooth_iters, smooth_lambda)
    P[:, 0, :] = pos[src[:E]]
    P[:, -1, :] = pos[tgt[:E]]

    if verbose:
        border = np.array([i["border"] for i in infos])
        clip = np.array([i["clipped"] for i in infos])
        cells = np.array([i["cells"] for i in infos])
        print(f"   {E} edges in {time.perf_counter()-t0:.1f}s  "
              f"(窓の中央値 {np.median(cells):.0f} セル)")
        print(f"   窓の縁に触れた経路: {100*np.mean(border > 0.02):.1f}%  "
              f"（margin 不足の目安）")
        print(f"   除外後に n<1 を 1.0 に戻したセル: 平均 {100*clip.mean():.3f}%")
    return P


def main() -> None:
    p = argparse.ArgumentParser(
        description="グリッド上の大域最小時間経路によるエッジバンドリング")
    p.add_argument("--dataset", default=str(SCRIPT_DIR / "eurosis.json"))
    p.add_argument("--out", default=None)
    p.add_argument("--png", default=None)
    p.add_argument("--rg-rel", type=float, default=2.0, help="r_g / d_nn")
    p.add_argument("--eps-rel", type=float, default=0.3,
                   help="ソフトニング ε / d_nn（星の半径）。r_g とは連動させない")
    p.add_argument("--screen-rel", type=float, default=1.5,
                   help="遮蔽長 R / d_nn。K = e^{-r/R}/√(r²+ε²)。0 でニュートンに戻る")
    p.add_argument("--grid-rel", type=float, default=0.25, help="セル幅 / d_nn")
    p.add_argument("--rg-mode", default="uniform", choices=["uniform", "degree"])
    p.add_argument("--no-exclusion", action="store_true")
    p.add_argument("--exclusion-hops", type=int, default=0,
                   help="0 = 端点 {s,t} のみ除外（既定）。1 以上で 1-hop 近傍まで")
    p.add_argument("--margin-rel", type=float, default=1.0,
                   help="小窓の余白 / エッジ長。遮蔽ありで曲げると迂回が大きいので広めが既定")
    p.add_argument("--min-margin-rel", type=float, default=8.0,
                   help="小窓の余白の下限 / d_nn")
    p.add_argument("--samples", type=int, default=100)
    p.add_argument("--smooth-iters", type=int, default=8)
    p.add_argument("--smooth-lambda", type=float, default=0.25)
    p.add_argument("--limit", type=int, default=None, help="先頭 N エッジだけ解く")
    p.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = p.parse_args()

    ids, pos, src, tgt = load_dataset(a.dataset)
    print(f"{Path(a.dataset).name}: {len(pos)} nodes, {len(src)} edges")
    P = run_bundling(pos, src, tgt, rg_rel=a.rg_rel, grid_rel=a.grid_rel,
                     eps_rel=a.eps_rel, screen_rel=a.screen_rel, rg_mode=a.rg_mode, exclusion=not a.no_exclusion,
                     exclusion_hops=a.exclusion_hops, margin_rel=a.margin_rel,
                     min_margin_rel=a.min_margin_rel, n_samples=a.samples,
                     smooth_iters=a.smooth_iters, smooth_lambda=a.smooth_lambda,
                     limit=a.limit, workers=a.workers)
    E = P.shape[0]
    L0 = float(np.linalg.norm(pos[tgt[:E]] - pos[src[:E]], axis=1).sum())
    print(f"Total edge length: {total_length(P):.2f}  (直線の {total_length(P)/L0:.4f} 倍)")

    tag = f"rg{a.rg_rel:g}_g{a.grid_rel:g}"
    if a.eps_rel is not None:
        tag += f"_e{a.eps_rel:g}"
    if a.screen_rel is not None:
        tag += f"_s{a.screen_rel:g}"
    if a.limit:
        tag += f"_lim{a.limit}"
    out = a.out or str(SCRIPT_DIR / "results" /
                       f"{Path(a.dataset).stem}_fermatgrid_{tag}_result.json")
    save_result(P, out)
    print(f"{out} に保存しました。")
    png = a.png or str(SCRIPT_DIR / "results" /
                       f"{Path(a.dataset).stem}_fermatgrid_{tag}.png")
    save_png(P, pos, png, title=f"Fermat grid (global min)  {tag}")
    print(f"{png} に保存しました。")


if __name__ == "__main__":
    main()
