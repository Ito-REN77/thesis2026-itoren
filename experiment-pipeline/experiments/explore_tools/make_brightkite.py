"""Brightkite（https://snap.stanford.edu/data/loc-Brightkite.html）から、GPU の速度比較用のデータセットを作る（reports/20）。
external/brightkite/ に loc-brightkite_edges.txt.gz と loc-brightkite_totalCheckins.txt.gz を置いて実行する。
    python -I experiments/explore_tools/make_brightkite.py 0.5

利用者の位置は最も多くチェックインした地点とする。米国本土（北緯 24〜50 度、西経 66〜125 度）だけを使い、
同じ緯度経度のマス（引数の大きさ、度）にいる利用者を 1 ノード（位置は平均）にまとめる。
エッジは、そのマスの間に友人関係が 1 組でもあれば 1 本。同じマスの中の友人関係は除く。
投影は x = 経度 × cos 38°、y = −緯度（下向きが南）。"""
import gzip, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
D = Path(__file__).resolve().parents[2] / "external" / "brightkite"
size = float(sys.argv[1])
cnt = defaultdict(Counter)
with gzip.open(D / "loc-brightkite_totalCheckins.txt.gz", "rt") as f:
    for line in f:
        p = line.rstrip("\n").split("\t")
        try:
            u, la, lo = int(p[0]), float(p[2]), float(p[3])
        except (ValueError, IndexError):
            continue
        if la or lo:          # (0, 0) は位置の記録がないもの
            cnt[u][la, lo] += 1
home = {u: min(c.items(), key=lambda kv: (-kv[1], kv[0]))[0] for u, c in cnt.items()}
home = {u: q for u, q in home.items() if 24 <= q[0] <= 50 and -125 <= q[1] <= -66}
members = defaultdict(list)
for u, (la, lo) in home.items():
    members[math.floor(la / size), math.floor(lo / size)].append(u)
cell = {u: k for k, us in members.items() for u in us}
E = set()
with gzip.open(D / "loc-brightkite_edges.txt.gz", "rt") as f:
    for line in f:
        a, b = map(int, line.split())
        if a in cell and b in cell and cell[a] != cell[b]:
            E.add(tuple(sorted((cell[a], cell[b]))))
used = sorted({k for e in E for k in e})
idx = {k: i for i, k in enumerate(used)}
nodes = []
for k in used:
    la, lo = np.mean([home[u] for u in members[k]], axis=0)
    nodes.append({"id": idx[k], "x": round(lo * math.cos(math.radians(38)), 6), "y": round(-la, 6)})
edges = [{"source": idx[a], "target": idx[b]} for a, b in sorted(E)]
out = D / f"brightkite_us_{size:g}.json"
out.write_text(json.dumps({"nodes": nodes, "edges": edges}), encoding="utf-8")
print(f"{out.name}: ノード {len(nodes)}, エッジ {len(edges)}")
