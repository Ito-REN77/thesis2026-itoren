"""reports/33 の合成データ。29〜32 で提案手法が CUBu より良かったデータ（チェックインの友人関係）の特徴を、乱数で作る。
- ノードはいくつかの「町」に集まり、町の間には何もない（町の大きさは Zipf、町の広がりは sigma）。
- エッジは重力モデルで引く: 始点は一様、終点の町 j は（大きさ_j）×（町の中心の間の距離 + sigma）^(-alpha) に比例する確率。
  alpha が小さいほど遠くの町への長いエッジが増える。
- 点（利用者）とエッジ（友人関係）を作った後、実データと同じく、大きさ cell のマスごとに 1 ノードにまとめる（位置はマスの中の点の平均）。
基準の値から 1 つずつ変えて、どの性質が効くかを見る。乱数の種は固定（0）。
    python experiments/explore_tools/make_synth.py        # 1 回目（基準から 1 つずつ変える）
    python experiments/explore_tools/make_synth.py 2      # 2 回目（1 回目で効いた向きを組み合わせる）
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

if __name__ == "__main__":
    jobs, out = (JOBS, "synth33_names.txt") if ROUND == "1" else (JOBS2, "synth33b_names.txt")
    for n, kw in jobs.items():
        make(n, **kw)
    (HERE.parents[1] / "results" / "explore_eval" / out).write_text("\n".join(jobs) + "\n", encoding="utf-8")
