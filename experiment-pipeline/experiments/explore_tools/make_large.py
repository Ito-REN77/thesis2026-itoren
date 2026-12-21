"""大規模データを evaluate.py と同じ形式の JSON にする（reports/21）。元データも出力も external/datasets/（git には入れない）。
    python experiments/explore_tools/make_large.py osf census citibike capitalbike gowalla
    python experiments/explore_tools/make_large.py snap:facebook_combined   # 1 つずつ
入手元は reports/21 の表。向きは捨て、重複した辺は 1 本にし、自己ループは除く。
辺を 1 本も持たないノードは、osf では残し（元のレイアウトのまま）、ほかでは除く。"""
import gzip, json, math, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
sys.stdout.reconfigure(encoding="utf-8")
D = Path(__file__).resolve().parents[2] / "external" / "datasets"
OUT = D / "built"
OUT.mkdir(exist_ok=True)


def write(name, xy, pairs, keep_all=False):
    """xy: {id: (x, y)}（y は下向き）、pairs: (id, id) の列。"""
    E = {(a, b) if a < b else (b, a) for a, b in pairs if a != b and a in xy and b in xy}
    used = sorted(xy if keep_all else {k for e in E for k in e})
    idx = {k: i for i, k in enumerate(used)}
    P = np.array([xy[k] for k in used], float)
    e = sorted((idx[a], idx[b]) for a, b in E)
    json.dump({"nodes": [{"id": i, "x": round(float(x), 6), "y": round(float(y), 6)} for i, (x, y) in enumerate(P)],
               "edges": [{"source": a, "target": b} for a, b in e]}, open(OUT / f"{name}.json", "w"))
    # 計算の大きさの見積もり（提案手法のグリッド h = 0.25 d と、エッジごとの長方形）
    P = (P - P.min(0)) * 10000 / np.ptp(P, axis=0).max()
    nn = cKDTree(P).query(P, k=2)[0][:, 1]
    d = np.median(nn[nn > 0]); h = d / 4
    s, t = P[[a for a, _ in e]], P[[b for _, b in e]]
    r = np.hypot(*(s - t).T)[:, None]
    A = np.prod((np.clip(np.maximum(s, t) + r, -1500, 11500) - np.clip(np.minimum(s, t) - r, -1500, 11500)) / h, axis=1)
    print(f"{name}: ノード {len(P)}（重なり {(nn == 0).mean():.1%}）, エッジ {len(e)}, d {d:.1f}, グリッド {13000 / h:.0f}², "
          f"探索セル合計 {A.sum():.2e}, 最大 {A.max():.2e}", flush=True)


def geo(lon, lat, lat0):
    return lon * math.cos(math.radians(lat0)), -lat


def osf():
    for n in ("migration", "airtraffic", "amazon200k", "panama"):
        g = json.load(open(D / "sepb_osf" / f"{n}.json", encoding="utf-8"))
        write(n, {str(v["id"]): (v["x"], v["y"]) for v in g["nodes"]},
              ((str(e["source"]), str(e["target"])) for e in g.get("links", g.get("edges"))), keep_all=True)


def census():
    """米国本土の郡の間の引っ越し（2016–2020 年の推定）。5 年推定の年あたりの人数が両方向の合計で k 人以上の組。"""
    with zipfile.ZipFile(D / "census" / "2020_Gaz_counties_national.zip") as z:
        c = pd.read_csv(z.open("2020_Gaz_counties_national.txt"), sep="\t", dtype={"GEOID": str})
    c.columns = c.columns.str.strip()
    c = c[~c.USPS.isin(["AK", "HI", "PR"])]
    xy = {g: geo(x, y, 38) for g, x, y in zip(c.GEOID, c.INTPTLONG, c.INTPTLAT)}
    w = Counter()
    for line in open(D / "census" / "CtyxCty_US.txt", encoding="latin-1"):
        a, b, f = line[1:6], line[7:12], line.split()[-2]
        if a in xy and b in xy and f.isdigit():
            w[min(a, b), max(a, b)] += int(f)
    for k in (100, 10, 1):
        write(f"census_migration_{k}", xy, [e for e, v in w.items() if v >= k])


def bike(name, path, lat0, ks):
    xy, w = defaultdict(list), Counter()
    with zipfile.ZipFile(path) as z:
        for m in z.namelist():
            if not m.endswith(".csv") or m.startswith("__"):
                continue
            t = pd.read_csv(z.open(m), dtype=str, usecols=["start_station_id", "end_station_id", "start_lat", "start_lng"]).dropna()
            for s, g in t.astype({"start_lat": float, "start_lng": float}).groupby("start_station_id"):
                xy[s].append((g.start_lng.median(), g.start_lat.median()))
            for (a, b), v in t.groupby(["start_station_id", "end_station_id"]).size().items():
                w[min(a, b), max(a, b)] += v
    # 同じ駅に ID が 2 つ付いていることがある（6140.05 と 6140.050 など）。位置が同じ ID は 1 つの駅にまとめる
    at = {s: tuple(np.round(np.mean(v, 0), 5)) for s, v in xy.items()}
    w2 = Counter()
    for (a, b), v in w.items():
        if a in at and b in at:
            w2[min(at[a], at[b]), max(at[a], at[b])] += v
    w, xy = w2, {q: geo(*q, lat0) for q in at.values()}
    for k in ks:                      # 両方向の合計で 1 か月に k 回以上使われた駅の組
        write(f"{name}_{k}", xy, [e for e, v in w.items() if v >= k])


def citibike():
    bike("citibike", D / "citibike" / "202401-citibike-tripdata.zip", 40.7, (30, 10, 3))


def capitalbike():
    bike("capitalbike", D / "capitalbike" / "202410-capitalbikeshare-tripdata.zip", 38.9, (10, 3))


def gowalla():
    """make_brightkite.py と同じ作り方（位置は最も多くチェックインした地点、マスごとに 1 ノード）。"""
    cnt = defaultdict(Counter)
    for line in gzip.open(D / "gowalla" / "loc-gowalla_totalCheckins.txt.gz", "rt"):
        p = line.rstrip("\n").split("\t")
        cnt[int(p[0])][float(p[2]), float(p[3])] += 1
    home = {u: min(c.items(), key=lambda kv: (-kv[1], kv[0]))[0] for u, c in cnt.items()}
    E = [tuple(map(int, l.split())) for l in gzip.open(D / "gowalla" / "loc-gowalla_edges.txt.gz", "rt")]
    for name, (la0, la1, lo0, lo1), lat0, sizes in (("us", (24, 50, -125, -66), 38, (.5, .25)), ("europe", (35, 71, -11, 32), 52, (.5, .25))):
        H = {u: q for u, q in home.items() if la0 <= q[0] <= la1 and lo0 <= q[1] <= lo1}
        for s in sizes:
            mem = defaultdict(list)
            for u, (la, lo) in H.items():
                mem[math.floor(la / s), math.floor(lo / s)].append((lo, la))
            cell = {u: (math.floor(la / s), math.floor(lo / s)) for u, (la, lo) in H.items()}
            write(f"gowalla_{name}_{s:g}", {k: geo(*np.mean(v, 0), lat0) for k, v in mem.items()},
                  ((cell[a], cell[b]) for a, b in E if a in cell and b in cell))


def snap(names=("facebook_combined", "wiki-Vote", "ca-HepPh")):
    """位置のないグラフ。最大の連結成分を ForceAtlas2（networkx、seed=0、500 反復、LinLog なし）で配置する。"""
    import networkx as nx
    for n in names:
        g = nx.Graph()
        for line in gzip.open(D / "snap" / f"{n}.txt.gz", "rt"):
            if not line.startswith("#"):
                a, b = map(int, line.split()[:2])
                if a != b:
                    g.add_edge(a, b)
        g = g.subgraph(max(nx.connected_components(g), key=len)).copy()
        P = nx.forceatlas2_layout(g, max_iter=500, seed=0)
        write(n, {k: tuple(v) for k, v in P.items()}, g.edges())


for a in sys.argv[1:]:
    f, _, x = a.partition(":")
    globals()[f](*([(x,)] if x else []))
