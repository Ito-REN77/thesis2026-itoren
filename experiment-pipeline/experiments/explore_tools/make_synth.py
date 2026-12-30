"""reports/33 の合成データ。29〜32 で提案手法が CUBu より良かったデータ（チェックインの友人関係）の特徴を、乱数で作る。
- ノードはいくつかの「町」に集まり、町の間には何もない（町の大きさは Zipf、町の広がりは sigma）。
- エッジは重力モデルで引く: 始点は一様、終点の町 j は（大きさ_j）×（町の中心の間の距離 + sigma）^(-alpha) に比例する確率。
  alpha が小さいほど遠くの町への長いエッジが増える。
- 点（利用者）とエッジ（友人関係）を作った後、実データと同じく、大きさ cell のマスごとに 1 ノードにまとめる（位置はマスの中の点の平均）。
基準の値から 1 つずつ変えて、どの性質が効くかを見る。乱数の種は固定（0）。
    python experiments/explore_tools/make_synth.py        # 1 回目（基準から 1 つずつ変える）
    python experiments/explore_tools/make_synth.py 2      # 2 回目（1 回目で効いた向きを組み合わせる）
    python experiments/explore_tools/make_synth.py 3      # reports/36: 乱数のグラフを Fruchterman–Reingold で置いたもの
    python experiments/explore_tools/make_synth.py 4      # reports/37: エッジのないノードの「壁」と、その外にだけある端点
"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROUND = sys.argv[1] if len(sys.argv) > 1 else "1"; sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402

BASE = dict(K=30, N=20000, E=30000, sigma=0.02, alpha=1.0, place="random", cell=0.005, seed=0)


def centers(K, place, rng):
    """1 × 1 の正方形の中の町の中心。"""
    if place == "random":                       # 近すぎないように並べる（最小間隔 0.5 / sqrt(K)）
        c = []
        while len(c) < K:
            p = rng.random(2)
            if all(np.hypot(*(p - q)) > .5 / np.sqrt(K) for q in c):
                c.append(p)
        return np.array(c)
    if place == "grid":
        k = int(np.ceil(np.sqrt(K))); g = (np.arange(k) + .5) / k
        return np.array([(x, y) for y in g for x in g][:K])
    if place == "corridor":                     # 1 本の帯（米国北東部の回廊のような並び）
        t = np.sort(rng.random(K))
        return np.stack([t, .5 + .15 * np.sin(3 * t) + .02 * rng.standard_normal(K)], 1)
    raise ValueError(place)


def make(name, K, N, E, sigma, alpha, place, cell, seed):
    rng = np.random.default_rng(seed)
    if K == 0:                                  # 比べるための一様なノード（町がない）
        P = rng.random((N, 2)); town = np.zeros(N, int); C = np.full((1, 2), .5); size = np.ones(1)
    else:
        C = centers(K, place, rng)
        size = 1 / np.arange(1, K + 1); size /= size.sum()
        town = rng.choice(K, N, p=size)
        sd = sigma * np.sqrt(size / size.max())[town]  # 大きい町ほど広い
        P = C[town] + sd[:, None] * rng.standard_normal((N, 2))
    members = [np.flatnonzero(town == k) for k in range(len(C))]
    cnt = np.array([len(x) for x in members], float)
    Dc = np.hypot(*(C[:, None] - C[None]).transpose(2, 0, 1)) + sigma
    W = cnt[None] * Dc ** (-alpha); W[:, cnt == 0] = 0; W /= W.sum(1, keepdims=True)
    pairs = set()
    if K == 0:                                  # 町がないときは距離だけで引く
        from scipy.spatial import cKDTree
        tr = cKDTree(P)
    while len(pairs) < E:
        a = rng.integers(N, size=E)
        if K == 0:
            r = rng.pareto(alpha, size=E) * .01 if alpha > 0 else rng.random(E)
            ang = rng.random(E) * 2 * np.pi
            q = P[a] + r[:, None] * np.stack([np.cos(ang), np.sin(ang)], 1)
            b = tr.query(q)[1]
        else:
            j = (rng.random(E)[:, None] > np.cumsum(W[town[a]], 1)).sum(1).clip(0, len(C) - 1)
            b = np.array([members[k][rng.integers(len(members[k]))] for k in j])
        for x, y in zip(a.tolist(), b.tolist()):
            if x != y:
                pairs.add((min(x, y), max(x, y)))
            if len(pairs) >= E:
                break
    c = [tuple(x) for x in np.floor(P / cell).astype(int).tolist()]
    mem = {}
    for i, k in enumerate(c):
        mem.setdefault(k, []).append(i)
    m.write(name, {k: tuple(P[v].mean(0).tolist()) for k, v in mem.items()}, ((c[a], c[b]) for a, b in pairs))


# 基準と、1 つずつ変えたもの
SWEEP = {"sigma": [0.0025, 0.005, 0.01, 0.04, 0.08], "alpha": [0.0, 0.5, 1.5, 2.0, 3.0], "K": [5, 10, 60, 120],
         "E": [10000, 100000], "place": ["grid", "corridor"]}
JOBS = {"synth_base": BASE}
for k, vs in SWEEP.items():
    for v in vs:
        JOBS[f"synth_{k}_{v:g}" if not isinstance(v, str) else f"synth_{k}_{v}"] = {**BASE, k: v}
JOBS["synth_uniform_short"] = {**BASE, "K": 0, "alpha": 1.5}     # 町がなく、短いエッジが多い（不利と思われるもの）
JOBS["synth_uniform_long"] = {**BASE, "K": 0, "alpha": 0.0}      # 町がなく、エッジの長さは一様
JOBS["synth_best"] = {**BASE, "sigma": 0.01, "alpha": 0.5, "place": "corridor"}  # 有利と思われる組み合わせ

# 2 回目: 1 回目で CUBu との差が大きくなった向き（町が広い、エッジが長い、町が多い、点が多い）を組み合わせる
JOBS2 = {f"synth2_s{sg:g}_a{a:g}_K{K}_N{N // 1000}k": {**BASE, "sigma": sg, "alpha": a, "K": K, "N": N}
         for sg in (0.08, 0.16) for a in (0.0, 0.5) for K in (30, 120) for N in (20000, 60000)}



def fr_random(name, kind, n, k, seed=0):
    """reports/36: 位置のない乱数のグラフを、最大の連結成分だけ Fruchterman–Reingold（igraph、500 反復）で置く。
    kind: er（Erdős–Rényi、平均次数 k）、ba（Barabási–Albert、1 ノードあたり k 本）、ws（Watts–Strogatz、近所 k、張り替え 0.1）、
    reg（次数 k の正則グラフ）。"""
    import random
    import igraph as ig
    random.seed(seed)                       # igraph は Python の random を使う
    if kind == "er":
        g = ig.Graph.Erdos_Renyi(n=n, m=n * k // 2)
    elif kind == "ba":
        g = ig.Graph.Barabasi(n, k)
    elif kind == "ws":
        g = ig.Graph.Watts_Strogatz(1, n, k, 0.1)
    elif kind == "reg":
        g = ig.Graph.K_Regular(n, k)
    g = g.simplify().connected_components().giant()
    P = np.array(g.layout_fruchterman_reingold(niter=500).coords)
    m.write(name, {i: tuple(p) for i, p in enumerate(P)}, g.get_edgelist())


JOBS3 = {"synth3_er_n10k_k5": ("er", 10000, 5), "synth3_er_n5k_k10": ("er", 5000, 10), "synth3_er_n20k_k3": ("er", 20000, 3),
         "synth3_ba_n10k_k2": ("ba", 10000, 2), "synth3_ws_n10k_k2": ("ws", 10000, 2), "synth3_reg_n10k_k4": ("reg", 10000, 4)}

def lattice(inside, s, rng):
    """1 × 1 の中で inside(x, y) が真の所に、間隔 s の格子点を少しずらして置く。"""
    g = np.arange(s / 2, 1, s); X, Y = np.meshgrid(g, g); P = np.stack([X.ravel(), Y.ravel()], 1)
    P = P + (rng.random(P.shape) - .5) * .6 * s
    return P[inside(P[:, 0], P[:, 1])]


def walls(name, kind, n_end=3000, E=5000, s=0.004, local=False, seed=0, **kw):
    """reports/37: エッジのないノードを密に並べた「壁」と、壁の外にだけ置いた端点。エッジは端点どうしだけ。
    kind: pass（縦の壁に gaps 個のすき間、エッジは左右をまたぐ）、blocks（k × k の街区、エッジは長さ 0.3 以上）、
    lakes（半径 0.04〜0.09 の円を k 個、エッジは長さ 0.3 以上）。local=True なら壁のノードも最も近い 1 点と短いエッジで結ぶ。"""
    rng = np.random.default_rng(seed)
    if kind == "pass":
        gaps = kw["gaps"]; gw = kw.get("gw", 0.06); yc = (np.arange(gaps) + .5) / gaps
        wall = lambda x, y: (np.abs(x - .5) < .05) & (np.abs(y[:, None] - yc[None]).min(1) > gw / 2)
        free = lambda x, y: np.abs(x - .5) > .1
    elif kind == "blocks":
        k = kw["k"]; st = kw.get("street", 0.06); b = (1 - st * (k + 1)) / k
        u = lambda z: ((z - st) % (b + st) < b) & (z > st) & (z < 1 - st)
        wall = lambda x, y: u(x) & u(y)
        free = lambda x, y: ~wall(x, y)
    elif kind == "lakes":
        C, r = [], []
        while len(C) < kw["k"]:
            c, q = rng.random(2) * .8 + .1, rng.uniform(.04, .09)
            if all(np.hypot(*(c - c2)) > q + q2 + .05 for c2, q2 in zip(C, r)):
                C.append(c); r.append(q)
        C, r = np.array(C), np.array(r)
        wall = lambda x, y: (np.hypot(x[:, None] - C[None, :, 0], y[:, None] - C[None, :, 1]) < r[None]).any(1)
        free = lambda x, y: (np.hypot(x[:, None] - C[None, :, 0], y[:, None] - C[None, :, 1]) > r[None] + .015).all(1)
    W = lattice(wall, s, rng)
    Q = rng.random((n_end * 20, 2)); Q = Q[free(Q[:, 0], Q[:, 1])][:n_end]
    pairs = set()
    while len(pairs) < E:
        a, b = rng.integers(len(Q), size=2)
        if kind == "pass" and (Q[a, 0] - .5) * (Q[b, 0] - .5) >= 0:
            continue
        if kind != "pass" and np.hypot(*(Q[a] - Q[b])) < .3:
            continue
        if a != b:
            pairs.add((int(a), int(b)))
    xy = {("e", i): tuple(p) for i, p in enumerate(Q.tolist())} | {("w", i): tuple(p) for i, p in enumerate(W.tolist())}
    pr = [(("e", a), ("e", b)) for a, b in pairs]
    if local:
        from scipy.spatial import cKDTree
        j = cKDTree(W).query(W, k=2)[1][:, 1]
        pr += [(("w", i), ("w", int(x))) for i, x in enumerate(j)]
    m.write(name, xy, pr, keep_all=True)


JOBS4 = {"synth4_pass1": dict(kind="pass", gaps=1), "synth4_pass2": dict(kind="pass", gaps=2), "synth4_pass3": dict(kind="pass", gaps=3),
         "synth4_pass2_local": dict(kind="pass", gaps=2, local=True),
         "synth4_blocks3": dict(kind="blocks", k=3), "synth4_blocks4": dict(kind="blocks", k=4),
         "synth4_lakes12": dict(kind="lakes", k=12), "synth4_lakes25": dict(kind="lakes", k=25)}

if __name__ == "__main__":
    if ROUND == "4":
        for n, a in JOBS4.items():
            walls(n, **a)
        (HERE.parents[1] / "results" / "explore_eval" / "synth37_names.txt").write_text("\n".join(JOBS4) + "\n", encoding="utf-8")
        sys.exit()
    if ROUND == "3":
        for n, a in JOBS3.items():
            fr_random(n, *a)
        (HERE.parents[1] / "results" / "explore_eval" / "synth36_names.txt").write_text("\n".join(JOBS3) + "\n", encoding="utf-8")
        sys.exit()
    jobs, out = (JOBS, "synth33_names.txt") if ROUND == "1" else (JOBS2, "synth33b_names.txt")
    for n, kw in jobs.items():
        make(n, **kw)
    (HERE.parents[1] / "results" / "explore_eval" / out).write_text("\n".join(jobs) + "\n", encoding="utf-8")
