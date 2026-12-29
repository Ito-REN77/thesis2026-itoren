"""
fermat_grid_eb.py（重力レンズ型エッジバンドリング）の GPU 版（CUDA、CuPy）。

式・グリッド・長方形・離散化（2 次の風上差分）・∇T の下り方・取り直し・平滑化は CPU 版と同じ。違うのは次の 3 点。
  1. 到着時間 T を、1 セルずつ確定する Fast Marching ではなく、8×8 セルのタイルを並列に
     反復して解く（fast iterative method）。全エッジのタイルを 1 つのリストにまとめて同時に解く。
  2. 経路に関係しないタイルは解かない。n_st >= 1 なので、T(p) + ‖p − q_t‖ が q_t の到着時間の
     上限（直線に沿った光路長、または今の T(q_t)）を超える点を最短経路は通らない。
  3. 単精度で計算する。
そのため CPU 版と点列は完全には一致しない（差は experiments/explore_tools/compare_gpu.py で測る）。
論文の結果は CPU 版で出している。

    （CuPy を入れた環境で）python fermat_grid_gpu.py --dataset eurosis.json --out out.json
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np

if os.name == "nt":     # pip で入れた CUDA の DLL を見つけられるようにする
    for _p in sys.path:
        for _d in Path(_p).glob("nvidia/*/bin"):
            os.add_dll_directory(str(_d))
warnings.filterwarnings("ignore", message="CUDA path could not be detected")
import cupy as cp  # noqa: E402

from fermat_grid_eb import (GRID_PAD, INIT_RADIUS, STEP, WINDOW_SIZE,  # noqa: E402
                            cic_deposit, layout_scale, load_dataset, save_result)

# 論文の設定（experiments/configs/*/fermat.yaml と同じ値）
PAPER = dict(rg_rel=64.0, eps_rel=0.3, screen_rel=0.2, grid_rel=0.25, margin_rel=1.0,
             n_samples=100, smooth_iters=8, smooth_lambda=0.25)

SRC = r"""
#define B 8
#define H 2
#define S (B + 2 * H)
#define INF 1e30f
#define INF_BITS 0x7f7fffff
#define REACHED(x) ((x) < 1e29f)

struct Edge {            // 長さの単位はすべてセル
    int r0, c0, hh, ww;  // 長方形（全体のグリッドの中の位置と大きさ）
    int th, tw, tile0;   // タイルの数と、このエッジの最初のタイルの番号
    int sr, sc, gr, gc;  // 始点・終点のセル（長方形の中の番号）
    float sy, sx, gy, gx;    // 始点・終点の位置（全体のグリッドの連続座標）
    float bound;         // q_t の到着時間の上限
};
struct Par {
    float m, eps2, R; int N;
    const int* tab;      // 0 なら n は N×N の配列。0 でなければ、ノードの近くの 16×16 セルのブロックだけを持つ
};                       // （tab[ブロック] = ブロックの番号、-1 は n = 1）
#define NB 16
// セル (R, C) の n の位置。持っていないブロックなら -1
__device__ __forceinline__ long long nat(int R, int C, const Par& P) {
    if (!P.tab) return (long long)R * P.N + C;
    int b = P.tab[(R / NB) * ((P.N + NB - 1) / NB) + C / NB];
    return b < 0 ? -1 : (long long)b * NB * NB + (R % NB) * NB + C % NB;
}

__device__ __forceinline__ float K(float dy, float dx, const Par& P) {
    float r2 = dy * dy + dx * dx;
    if (r2 > 400.f * P.R * P.R) return 0.f;      // e^{-20} 以下は単精度では効かない
    return P.m * expf(-sqrtf(r2) / P.R) / sqrtf(r2 + P.eps2);
}
__device__ __forceinline__ float nst(const Edge& e, int r, int c, const float* n, const Par& P) {
    int R = e.r0 + r, C = e.c0 + c;
    long long q = nat(R, C, P);
    float v = (q < 0 ? 1.f : n[q]) - K(R - e.sy, C - e.sx, P) - K(R - e.gy, C - e.gx, P);
    return v < 1.f ? 1.f : v;
}
__device__ __forceinline__ size_t at(const Edge& e, int r, int c) {
    return ((size_t)(e.tile0 + (r / B) * e.tw + c / B)) * (B * B) + (r % B) * B + c % B;
}
__device__ __forceinline__ float getT(const Edge& e, const float* T, int r, int c) {
    if (r < 0 || c < 0 || r >= e.hh || c >= e.ww) return INF;
    return fabsf(T[at(e, r, c)]);
}

// 場を、ノードごとに周り W セルへ K を足して作る（FFT のメモリが足りない大きいグリッド用）。
// M の 0 でないセル（位置 yx、質量 v）を 1 つずつ配る
extern "C" __global__ void splat(const int* yx, const float* v, int k, int W, float* n, const Par* PP) {
    const Par P = *PP;
    int w = 2 * W + 1, i = blockIdx.x;
    if (i >= k) return;
    for (int q = threadIdx.x; q < w * w; q += blockDim.x) {
        int dy = q / w - W, dx = q % w - W, r = yx[2 * i] + dy, c = yx[2 * i + 1] + dx;
        if (r < 0 || c < 0 || r >= P.N || c >= P.N) continue;
        float r2 = (float)(dy * dy + dx * dx);
        atomicAdd(&n[nat(r, c, P)], v[i] * expf(-sqrtf(r2) / P.R) / sqrtf(r2 + P.eps2));
    }
}

// 直線に沿った光路長（q_t の到着時間の上限の初期値）
extern "C" __global__ void line_bound(Edge* E, int ne, const float* n, const Par* PP) {
    const Par P = *PP;
    int j = blockIdx.x * blockDim.x + threadIdx.x;
    if (j >= ne) return;
    Edge e = E[j];
    float dy = e.gy - e.sy, dx = e.gx - e.sx, L = sqrtf(dy * dy + dx * dx);
    int k = (int)ceilf(L * 2.f) + 1;
    float s = 0;
    for (int i = 0; i < k; ++i) {
        float u = (i + .5f) / k;
        int r = min(max((int)rintf(e.sy + u * dy) - e.r0, 0), e.hh - 1);
        int c = min(max((int)rintf(e.sx + u * dx) - e.c0, 0), e.ww - 1);
        s += nst(e, r, c, n, P);
    }
    E[j].bound = 1.1f * s * L / k + 8.f;
}

// 出発点の円のまわり 5×5 セルに、skfmm と同じ初期値（円までの距離 × n）を置く。円の内側は負で持つ
extern "C" __global__ void init_start(const Edge* E, int ne, float* T, const float* n, const float* d0,
                           int* list, int* stamp, int* key, const Par* PP) {
    const Par P = *PP;
    int j = blockIdx.x * blockDim.x + threadIdx.x;
    if (j >= ne) return;
    Edge e = E[j];
    for (int a = -2; a <= 2; ++a) for (int b = -2; b <= 2; ++b) {
        int r = e.sr + a, c = e.sc + b;
        float d = d0[(a + 2) * 5 + b + 2];
        if (r < 0 || c < 0 || r >= e.hh || c >= e.ww || d > 1e9f) continue;
        T[at(e, r, c)] = d * nst(e, r, c, n, P);
    }
    // 円がかかるタイル（最大 4 つ）を最初のリストに入れる。空きは -1
    for (int q = 0; q < 4; ++q) {
        int r = e.sr + ((q & 1) ? 3 : -3), c = e.sc + ((q & 2) ? 3 : -3);
        r = min(max(r, 0), e.hh - 1); c = min(max(c, 0), e.ww - 1);
        int t = e.tile0 + (r / B) * e.tw + c / B;
        list[4 * j + q] = atomicExch(&stamp[t], 1) == 1 ? -1 : t;
        key[t] = 0;
    }
}

struct Side { float a, t, v; };       // a (T - t)^2 の形にした片方向の差分。v は隣の値
__device__ __forceinline__ Side side(float m1, float m2, float p1, float p2) {
    Side s; float v2;
    if (fabsf(p1) < fabsf(m1)) { s.v = p1; v2 = p2; } else { s.v = m1; v2 = m2; }
    if (REACHED(s.v) && v2 <= s.v) { s.a = 2.25f; s.t = s.v + (s.v - v2) / 3.f; }
    else { s.a = 1.f; s.t = s.v; }
    return s;
}
__device__ __forceinline__ float update(Side x, Side y, float n) {
    bool hx = REACHED(x.v), hy = REACHED(y.v);
    if (!hx && !hy) return INF;
    float ux = hx ? x.t + n / sqrtf(x.a) : INF, uy = hy ? y.t + n / sqrtf(y.a) : INF;
    if (hx && hy) {
        float d = y.t - x.t, a = x.a + y.a;         // x.t を原点にして桁落ちを防ぐ
        float det = a * n * n - x.a * y.a * d * d;
        if (det >= 0.f) {
            float t = x.t + (y.a * d + sqrtf(det)) / a;
            if (t >= x.v && t >= y.v) return t;
        }
    }
    return fminf(ux, uy);
}

// 終点とその上下左右の T（終点での勾配に要る）が決まっていれば、それを使って上限を下げる
__device__ __forceinline__ float upper(const Edge& e, const float* T) {
    float g = getT(e, T, e.gr, e.gc);
    if (e.gr > 0) g = fmaxf(g, getT(e, T, e.gr - 1, e.gc));
    if (e.gc > 0) g = fmaxf(g, getT(e, T, e.gr, e.gc - 1));
    if (e.gr < e.hh - 1) g = fmaxf(g, getT(e, T, e.gr + 1, e.gc));
    if (e.gc < e.ww - 1) g = fmaxf(g, getT(e, T, e.gr, e.gc + 1));
    return fminf(e.bound, REACHED(g) ? 1.01f * g + 8.f : INF);
}

// タイルを 1 回解く。key[t] は、タイル t を呼び起こした変化の T(p) + ‖p − q_t‖ の最小値（通る経路の光路長の下界）。
// エッジごとに、key が最小のタイルから delta 以内のものだけを解き、残りは次の回に回す（A* と同じ順）
extern "C" __global__ void relax(const Edge* E, const int* tile_edge, float* T, const float* n, const float* d0,
                      const int* list, int* next, int* n_next, int* stamp, int* key,
                      const int* emin, int* emin_next, float delta, int it, int inner, const Par* PP) {
    const Par P = *PP;
    __shared__ float w[S][S];
    __shared__ int skip;
    __shared__ int low[5];       // 変化したセルの最小の T（上・下・左・右・自分）をビット表現で
    int y = threadIdx.x / B, x = threadIdx.x % B;
    int t = list[blockIdx.x];
    if (t < 0) return;
    int ei = tile_edge[t];
    const Edge e = E[ei];
    if (threadIdx.x == 0) {
        int k = key[t];
        skip = __int_as_float(k) > __int_as_float(emin[ei]) + delta;
        if (!skip) { atomicExch(&key[t], INF_BITS); __threadfence(); }
        else if (__int_as_float(k) <= upper(e, T)) {
            atomicMin(&emin_next[ei], k);
            if (atomicExch(&stamp[t], it + 1) != it + 1) next[atomicAdd(n_next, 1)] = t;
        }
    }
    __syncthreads();
    if (skip) return;
    int ty = (t - e.tile0) / e.tw, tx = (t - e.tile0) % e.tw;
    int r = ty * B + y, c = tx * B + x;
    if (threadIdx.x < 5) low[threadIdx.x] = INF_BITS;
    // 周り 2 セルを含めて読む
    for (int k = threadIdx.x; k < S * S; k += B * B) {
        int a = k / S, b = k % S, rr = ty * B + a - H, cc = tx * B + b - H;
        w[a][b] = (rr < 0 || cc < 0 || rr >= e.hh || cc >= e.ww) ? INF : T[at(e, rr, cc)];
    }
    bool in = r < e.hh && c < e.ww;
    int a = r - e.sr + 2, b = c - e.sc + 2;
    bool fixed = !in || (a >= 0 && a < 5 && b >= 0 && b < 5 && d0[a * 5 + b] < 1e9f);
    float nn = in ? nst(e, r, c, n, P) : 1.f;
    __syncthreads();
    int i = y + H, j = x + H;
    float old = w[i][j], cur = old, prev = old;
    for (int q = 0; q < inner; ++q) {
        prev = cur;
        if (!fixed) cur = update(side(w[i][j-1], w[i][j-2], w[i][j+1], w[i][j+2]),
                                 side(w[i-1][j], w[i-2][j], w[i+1][j], w[i+2][j]), nn);
        __syncthreads();
        w[i][j] = cur;
        __syncthreads();
    }
    if (in && !fixed) T[(size_t)t * (B * B) + y * B + x] = cur;
    float tol = 3e-4f + 2e-6f * (REACHED(cur) ? fabsf(cur) : 0.f);
    if (!fixed && REACHED(cur)) {
        // その変化が最短経路に関わりうるときだけ伝える
        float dy = r - e.gr, dx = c - e.gc;
        int v = __float_as_int(cur + sqrtf(dy * dy + dx * dx));
        if (fabsf(cur - old) > tol) {
            if (y < H) atomicMin(&low[0], v);
            if (y >= B - H) atomicMin(&low[1], v);
            if (x < H) atomicMin(&low[2], v);
            if (x >= B - H) atomicMin(&low[3], v);
        }
        if (fabsf(cur - prev) > tol) atomicMin(&low[4], v);
    }
    __threadfence();
    __syncthreads();
    if (threadIdx.x < 5) {
        int k = threadIdx.x;
        if (low[k] == INF_BITS) return;
        if (__int_as_float(low[k]) > upper(e, T)) return;
        int nt = t;
        if (k == 0) { if (ty == 0) return; nt = t - e.tw; }
        if (k == 1) { if (ty == e.th - 1) return; nt = t + e.tw; }
        if (k == 2) { if (tx == 0) return; nt = t - 1; }
        if (k == 3) { if (tx == e.tw - 1) return; nt = t + 1; }
        atomicMin(&key[nt], low[k]);
        atomicMin(&emin_next[ei], low[k]);
        if (atomicExch(&stamp[nt], it + 1) != it + 1) next[atomicAdd(n_next, 1)] = nt;
    }
}

__device__ __forceinline__ void gradT(const Edge& e, const float* T, int r, int c, float& gy, float& gx) {
    float m = getT(e, T, r, c);
    float u = getT(e, T, r - 1, c), d = getT(e, T, r + 1, c), l = getT(e, T, r, c - 1), q = getT(e, T, r, c + 1);
    gy = gx = 0.f;
    if (!REACHED(m)) return;
    if (REACHED(u) && REACHED(d)) gy = .5f * (d - u); else if (REACHED(d)) gy = d - m; else if (REACHED(u)) gy = m - u;
    if (REACHED(l) && REACHED(q)) gx = .5f * (q - l); else if (REACHED(q)) gx = q - m; else if (REACHED(l)) gx = m - l;
}

// ∇T を下って経路を求め、弧長で等間隔の ns 点に取り直す。1 回目で長さを測り、2 回目で点を書く。
// 出力はセルの座標（全体のグリッド）で、q_s から q_t の順
extern "C" __global__ void trace(const Edge* E, int ne, const float* T, float* out, int* status, int ns, float step, float tol) {
    int j = blockIdx.x * blockDim.x + threadIdx.x;
    if (j >= ne) return;
    const Edge e = E[j];
    float* o = out + (size_t)2 * ns * j;
    float Tg = getT(e, T, e.gr, e.gc);
    status[j] = REACHED(Tg) && Tg <= e.bound;
    if (!status[j]) return;
    float total = 0.f, tmin = INF;
    for (int a = -1; a <= 1; ++a) for (int b = -1; b <= 1; ++b) tmin = fminf(tmin, getT(e, T, e.sr + a, e.sc + b));
    for (int pass = 0; pass < 2; ++pass) {
        float py = e.gr, px = e.gc, ly = e.gy, lx = e.gx, len = 0.f, best = INF;
        int k = 1, stall = 0;
        for (int i = 0; i <= 20000; ++i) {
            float dy = py - e.sr, dx = px - e.sc, d = sqrtf(dy * dy + dx * dx);
            bool stop = d <= tol || i == 20000;
            float ny = 0.f, nx = 0.f;
            if (!stop) {
                int r = min((int)py, e.hh - 2), c = min((int)px, e.ww - 2);
                r = max(r, 0); c = max(c, 0);
                float fy = py - r, fx = px - c, gy = 0.f, gx = 0.f, v = 0.f;
                for (int q = 0; q < 4; ++q) {
                    int a = q >> 1, b = q & 1;
                    float wt = (a ? fy : 1.f - fy) * (b ? fx : 1.f - fx), ay, ax;
                    if (wt <= 0.f || r + a >= e.hh || c + b >= e.ww) continue;
                    gradT(e, T, r + a, c + b, ay, ax);
                    gy += wt * ay; gx += wt * ax; v += wt * getT(e, T, r + a, c + b);
                }
                float g = sqrtf(gy * gy + gx * gx);
                if (v <= tmin || g < 1e-12f) stop = true;
                else {
                    ny = fminf(fmaxf(py - step * gy / g, 0.f), e.hh - 1.f);
                    nx = fminf(fmaxf(px - step * gx / g, 0.f), e.ww - 1.f);
                    if (d < best - 1e-6f) { best = d; stall = 0; } else if (++stall > 200) stop = true;
                }
            }
            float qy = stop ? e.sy : ny + e.r0, qx = stop ? e.sx : nx + e.c0;   // 最後は q_s に結ぶ
            float seg = sqrtf((qy - ly) * (qy - ly) + (qx - lx) * (qx - lx));
            if (pass) while (k < ns - 1 && total * k / (ns - 1) <= len + seg) {
                float u = seg > 0.f ? (total * k / (ns - 1) - len) / seg : 0.f;
                o[2 * (ns - 1 - k)] = lx + u * (qx - lx);
                o[2 * (ns - 1 - k) + 1] = ly + u * (qy - ly);
                ++k;
            }
            len += seg; ly = qy; lx = qx;
            if (stop) break;
            py = ny; px = nx;
        }
        if (pass) for (; k < ns - 1; ++k) { o[2 * (ns - 1 - k)] = e.sx; o[2 * (ns - 1 - k) + 1] = e.sy; }
        total = len;
    }
    o[0] = e.sx; o[1] = e.sy; o[2 * ns - 2] = e.gx; o[2 * ns - 1] = e.gy;
}

// 端点を固定したラプラシアン平滑化
extern "C" __global__ void smooth(const float* in, float* out, int n, int ns, float lam) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    int k = (i / 2) % ns;
    out[i] = (k == 0 || k == ns - 1) ? in[i] : in[i] + lam * (in[i - 2] - 2.f * in[i] + in[i + 2]);
}
"""

EDGE = np.dtype([(k, np.int32) for k in "r0 c0 hh ww th tw tile0 sr sc gr gc".split()]
                + [(k, np.float32) for k in "sy sx gy gx bound".split()])
PAR = np.dtype([("m", np.float32), ("eps2", np.float32), ("R", np.float32), ("N", np.int32), ("tab", np.uint64)])
TILE = 8
MAX_EDGES = 200_000       # 1 バッチのエッジ数の上限
INF_BITS = 0x7f7fffff      # 単精度の最大値のビット列（key の初期値）
_mod = None


def module():
    global _mod
    if _mod is None:
        _mod = cp.RawModule(code=SRC, options=("-std=c++14",))
        for f in ("splat", "line_bound", "init_start", "relax", "trace", "smooth"):
            _mod.get_function(f)
    return _mod


def start_table():
    """出発点の円のまわり 5×5 セルの、円までの符号つき距離（skfmm の初期化と同じ式）。決めないセルは 1e10。"""
    r = np.arange(-3, 4)
    phi = np.hypot(r[:, None], r[None, :]) - INIT_RADIUS
    D = np.full((5, 5), 1e10)
    for a in range(1, 6):
        for b in range(1, 6):
            inv = 0.0
            for da, db in ((1, 0), (0, 1)):
                c = [phi[a, b] / (phi[a, b] - phi[a + s * da, b + s * db]) for s in (-1, 1)
                     if phi[a, b] * phi[a + s * da, b + s * db] < 0]
                if c:
                    inv += 1.0 / min(c) ** 2
            if inv:
                D[a - 1, b - 1] = math.copysign(inv ** -0.5, phi[a, b])
    D[2, 2] = -INIT_RADIUS      # 中心
    return D.astype(np.float32)


def to_device(a):
    return cp.asarray(np.frombuffer(a.tobytes(), np.uint8))


def build_n_grid(pos_c, m, eps, R, N, par, fft_max=4096):
    """手順 1（長さの単位はセル）。CIC で配った質量と K の畳み込みを FFT で計算する。
    N が fft_max を超えるときは、K が e^{-20} 以下になる範囲を切り捨てて直接足し、足した範囲のブロックだけを持つ。
    n と、ブロックの表（使わないときは None）を返す。"""
    if N > fft_max:
        i0 = np.floor(pos_c).astype(np.int64)
        f = pos_c - i0
        yx, v = [], []
        for a in (0, 1):
            for b in (0, 1):
                yx.append(np.c_[i0[:, 1] + a, i0[:, 0] + b])
                v.append(m * np.abs(1 - a - f[:, 1]) * np.abs(1 - b - f[:, 0]))
        yx, v = np.concatenate(yx).astype(np.int32), np.concatenate(v).astype(np.float32)
        W, nb = math.ceil(20 * R), -(-N // 16)
        use = np.zeros((nb, nb), bool)
        lo, hi = np.clip((yx - W) // 16, 0, nb - 1), np.clip((yx + W) // 16, 0, nb - 1)
        for a in range(int((hi - lo).max()) + 1):
            for b in range(int((hi - lo).max()) + 1):
                use[np.minimum(lo[:, 0] + a, hi[:, 0]), np.minimum(lo[:, 1] + b, hi[:, 1])] = True
        tab = np.full(nb * nb, -1, np.int32)
        k = np.flatnonzero(use)
        tab[k] = np.arange(len(k))
        tab = cp.asarray(tab)
        n = cp.ones(len(k) * 256, dtype=cp.float32)
        par["tab"] = tab.data.ptr
        module().get_function("splat")((len(v),), (256,), (cp.asarray(yx), cp.asarray(v), np.int32(len(v)),
                                                          np.int32(W), n, to_device(par)))
        return n, tab
    M = cp.asarray(cic_deposit(pos_c + 0.5, np.full(len(pos_c), m), 0.0, 1.0, N), dtype=cp.float32)
    import cupyx.scipy.fft as cfft
    P = cfft.next_fast_len(2 * N)
    off = cp.minimum(cp.arange(P), P - cp.arange(P)).astype(cp.float32)
    r2 = off[None, :] ** 2 + off[:, None] ** 2
    ker = cp.exp(-cp.sqrt(r2) / R) / cp.sqrt(r2 + eps * eps)
    out = cp.fft.irfft2(cp.fft.rfft2(M, s=(P, P)) * cp.fft.rfft2(ker), s=(P, P))
    return cp.ascontiguousarray(1.0 + out[:N, :N]).astype(cp.float32), None


def make_edges(ps, pt, N, margin_rel):
    """手順 2: エッジごとの長方形・端点のセル・タイルの数（CPU 版の solve_edge と同じ丸め）。列は x, y。"""
    margin = margin_rel * np.hypot(*(pt - ps).T)[:, None]
    lo = np.clip(np.floor(np.minimum(ps, pt) - margin), 0, N - 1).astype(np.int64)
    hi = np.clip(np.ceil(np.maximum(ps, pt) + margin), 0, N - 1).astype(np.int64)
    size = hi - lo + 1
    s = np.clip(np.rint(ps).astype(np.int64) - lo, 0, size - 1)
    g = np.clip(np.rint(pt).astype(np.int64) - lo, 0, size - 1)
    E = np.zeros(len(ps), EDGE)
    E["c0"], E["r0"] = lo.T
    E["ww"], E["hh"] = size.T
    E["tw"], E["th"] = (-(-size // TILE)).T
    E["sc"], E["sr"] = s.T
    E["gc"], E["gr"] = g.T
    E["sx"], E["sy"] = ps.T
    E["gx"], E["gy"] = pt.T
    return E, np.hypot(*(g - s).T) > INIT_RADIUS + STEP


def solve_batch(E, n, par, d0, ns, bounded, inner, delta, stats, buf):
    """1 バッチのエッジを同時に解き、(ne, ns, 2) の点列（セル座標）と、解けたかどうかを返す。
    buf は使い回す作業用の配列（バッチごとに確保すると、大きいデータで GPU のメモリがあふれる）。"""
    M = module()
    ne = len(E)
    nt = E["tw"].astype(np.int64) * E["th"]
    E["tile0"] = np.concatenate([[0], np.cumsum(nt)[:-1]])
    E["bound"] = 1e30
    total = int(nt.sum())
    gE = to_device(E)
    blk = ((ne + 63) // 64,)               # CuPy の第 1 引数はスレッド数ではなくブロック数
    if bounded:
        M.get_function("line_bound")(blk, (64,), (gE, np.int32(ne), n, par))
    T, tile_edge, stamp, key, a, b = (x[:total * (TILE * TILE if i == 0 else 1)] if i < 4 else x for i, x in enumerate(buf))
    marks = a[:total]
    marks.fill(0)
    marks[cp.asarray(E["tile0"][1:])] = 1
    cp.cumsum(marks, out=tile_edge)
    T.fill(1e30)
    stamp.fill(0)
    key.fill(INF_BITS)
    emin = cp.full(ne, INF_BITS, dtype=cp.int32)
    emin_next = cp.empty(ne, dtype=cp.int32)
    M.get_function("init_start")(blk, (64,), (gE, np.int32(ne), T, n, d0, a, stamp, key, par))
    relax = M.get_function("relax")
    count, it, cnt = 4 * ne, 1, cp.zeros(1, dtype=cp.int32)
    while count and it < 200000:
        cnt.fill(0)
        emin_next.fill(INF_BITS)
        relax((count,), (TILE * TILE,),
              (gE, tile_edge, T, n, d0, a, b, cnt, stamp, key, emin, emin_next, np.float32(delta), np.int32(it), np.int32(inner), par))
        stats["tiles"] += count
        count = int(cnt[0])
        a, b = b, a
        emin, emin_next = emin_next, emin
        it += 1
    stats["rounds"] += it
    stats["unconverged"] += count
    out = cp.empty((ne, ns, 2), dtype=cp.float32)
    status = cp.empty(ne, dtype=cp.int32)
    M.get_function("trace")(blk, (64,), (gE, np.int32(ne), T, out, status, np.int32(ns),
                                         np.float32(STEP), np.float32(INIT_RADIUS + STEP)))
    return out, status


def smooth(P, iters, lam):
    Q, f = cp.empty_like(P), module().get_function("smooth")
    for _ in range(iters if P.size else 0):
        f(((P.size + 255) // 256,), (256,), (P, Q, np.int32(P.size), np.int32(P.shape[1]), np.float32(lam)))
        P, Q = Q, P
    return P


def run_bundling(pos, src, tgt, *, rg_rel, eps_rel, screen_rel, grid_rel, margin_rel,
                 n_samples, smooth_iters, smooth_lambda, limit=None, workers=None, verbose=True,
                 max_tiles=6_000_000, inner=16, delta=64.0, fft_max=4096, info=None, n_cap=None):
    """CPU 版の run_bundling と同じ引数・同じ形の結果。workers は使わない。
    max_tiles は 1 バッチのタイル数の上限（1 タイル約 280 バイト）。info に辞書を渡すと内訳を書く。
    n_cap（reports/35 の試し、論文では使わない）: n をこの値で頭打ちにする（1 以上。None なら頭打ちにしない）。"""
    module()                                   # カーネルのコンパイルは時間に含めない（初回だけ）
    stats = {"tiles": 0, "rounds": 0, "unconverged": 0, "retry": 0, "batches": 0}
    t0 = time.perf_counter()
    d = layout_scale(pos)
    grid = grid_rel * d
    origin = -GRID_PAD * WINDOW_SIZE
    N = int(math.ceil((WINDOW_SIZE - 2 * origin) / grid))
    m, eps, R = rg_rel / grid_rel, eps_rel / grid_rel, screen_rel / grid_rel     # セル単位
    par = np.array([(m, eps * eps, R, N, 0)], PAR)
    pos_c = (pos - origin) / grid - 0.5
    n, tab = build_n_grid(pos_c, m, eps, R, N, par, fft_max)      # tab は par から参照するので残しておく
    if n_cap is not None:
        assert n_cap >= 1                          # n >= 1 を使って探索を打ち切っているので、1 より下げない
        cp.minimum(n, cp.float32(n_cap), out=n)
    par = to_device(par)
    cp.cuda.get_current_stream().synchronize()
    t1 = time.perf_counter()

    ne = len(src) if limit is None else min(limit, len(src))
    ps, pt = pos_c[src[:ne]], pos_c[tgt[:ne]]
    E, solve = make_edges(ps, pt, N, margin_rel)
    d0 = cp.asarray(start_table().ravel())
    u = np.linspace(0, 1, n_samples)[None, :, None]
    straight = np.flatnonzero(~solve)
    P = np.empty((ne, n_samples, 2), dtype=np.float32)       # 結果は、バッチごとに平滑化して CPU に移す
    P[straight] = cp.asnumpy(smooth(cp.asarray(ps[straight, None] * (1 - u) + pt[straight, None] * u, dtype=cp.float32),
                                    smooth_iters, smooth_lambda))
    all_nt = E["tw"].astype(np.int64) * E["th"]
    cap = int(max(min(max_tiles, all_nt[solve].sum()), all_nt.max(), 4 * MAX_EDGES if ne > MAX_EDGES else 4 * ne))
    buf = [cp.empty(cap * TILE * TILE, dtype=cp.float32)] + [cp.empty(cap, dtype=cp.int32) for _ in range(5)]

    todo, bounded, shown = np.flatnonzero(solve), True, t1
    while len(todo):
        nt = E["tw"][todo].astype(np.int64) * E["th"][todo]
        failed, i = [], 0
        cum = np.cumsum(nt)
        while i < len(todo):
            base = cum[i - 1] if i else 0
            k = min(max(int(np.searchsorted(cum, base + max_tiles, side="right")), i + 1), i + MAX_EDGES)
            idx = todo[i:k]
            out, status = solve_batch(E[idx], n, par, d0, n_samples, bounded, inner, delta, stats, buf)
            P[idx] = cp.asnumpy(smooth(out, smooth_iters, smooth_lambda))
            bad = cp.asnumpy(status) == 0
            if bad.any():
                failed.append(idx[bad])
            stats["batches"] += 1
            if verbose and time.perf_counter() - shown > 30:
                shown = time.perf_counter()
                print(f"   {k}/{len(todo)} エッジ、{shown - t1:.0f} 秒", flush=True)
            i = k
        if not failed:
            break
        todo = np.concatenate(failed)
        if not bounded:
            raise RuntimeError(f"終点に届かないエッジが {len(todo)} 本ある")
        stats["retry"] += len(todo)
        bounded = False                        # 上限が小さすぎたエッジは、上限なしで解き直す
    cp.cuda.get_current_stream().synchronize()
    t2 = time.perf_counter()

    res = (P.astype(np.float64) + 0.5) * grid + origin
    res[:, 0], res[:, -1] = pos[src[:ne]], pos[tgt[:ne]]
    t3 = time.perf_counter()
    stats.update(field_ms=1e3 * (t1 - t0), solve_ms=1e3 * (t2 - t1), post_ms=1e3 * (t3 - t2),
                 total_ms=1e3 * (t3 - t0), grid=N, d=d)
    if info is not None:
        info.update(stats)
    if verbose:
        print(f"   d = {d:.1f}px, h = {grid:.1f}px ({N}×{N}), {ne} edges in {stats['total_ms']:.0f} ms "
              f"（場 {stats['field_ms']:.0f}、経路 {stats['solve_ms']:.0f}、後処理 {stats['post_ms']:.0f}）"
              f" 反復 {stats['rounds']}、タイル {stats['tiles']}、解き直し {stats['retry']}")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    _, pos, src, tgt = load_dataset(a.dataset)
    save_result(run_bundling(pos, src, tgt, **PAPER), a.out)


if __name__ == "__main__":
    main()
