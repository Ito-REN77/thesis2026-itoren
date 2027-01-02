"""reports/43: Netzschleuder（https://networks.skewed.de/）から新しいデータを 300 個取って試す。
選び方は結果を見る前に決めた（下の select）。1 つの集まり（コレクション）から取るのは多くても 6 個。
集まりごとに条件に合うものをエッジ数で並べ、次の順に取る（QUANT: (分位点, その集まりの候補の数の下限)）。
  1 段目: エッジが最も多いもの、2 段目: 候補が 5 個以上なら中央値、3・4 段目: 10 個以上なら 4 分の 1 と 4 分の 3、
  5・6 段目: 20 個以上なら 10% と 90%
  条件: 制限のないもの、二部グラフでないもの、ノード 300〜30000、エッジ 500〜80000（カタログの値）。
  これまでに使ったデータと同じもの（EXCLUDE）は外す。
置き方: ノードに緯度・経度（latitude/longitude、lat/lon）があればその位置（経度に基準緯度の cos をかける）、
なければ最大の連結成分を Fruchterman–Reingold で置く（make_more.fr と同じ）。
グリッドが 8000² を超えるもの、作った後のエッジが 300 本未満のもの、CUBu が失敗したもの
（results/explore_eval/strong/cubu_failed.txt、strong_full.py run が書く）は外し、次の順位のものを使う。順に作り、300 個で止める。
元データは external/datasets/nz/ に置く（再配布しない。各データのライセンスは Netzschleuder の各ページ）。
    python experiments/explore_tools/make_nz.py select     # external/datasets/nz_meta/nets.json から順位つきの一覧
    python experiments/explore_tools/make_nz.py download   # 一覧の CSV を落とす
    python experiments/explore_tools/make_nz.py build      # 作る。results/explore_eval/nz43_names.txt に名前
2 回目からは --batch 44 などを付ける（reports/44。BATCH に条件。前の回までに順位に入れたものは除く）。
"""
import csv, io, json, math, re, subprocess, sys, zipfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
CMD = sys.argv[1]
B = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else "43"
sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
import make_more as mm          # noqa: E402
D = m.D
META = D / "nz_meta"; RAW = D / "nz"
ROOT = HERE.parents[1]
NAMES = ROOT / "results" / "explore_eval" / f"nz{B}_names.txt"
LIST = ROOT / "results" / "explore_eval" / f"nz{B}_order.json"
# 回ごとの条件: (ノードの範囲, エッジの範囲, エッジ数 / ノード数の範囲, 作る数の上限)。
# 44: 43 で VCC が良かった向き（ノードが多く、まばら）に限る。43 の結果を見て決め、44 の結果を見る前に固定した
BATCH = {"43": ((300, 30000), (500, 80000), (0, 1e9), 300),
         "44": ((4000, 60000), (4000, 120000), (1, 4), 10 ** 6),
         # 46: 44 と同じ条件。44・45（SuiteSparse）で 100 個に届かなかったので、候補が 20 個以上ある集まりから、別の分位点でもう 6 個まで取る
         #（Network Repository も見たが、条件に合うものはほとんどが使ったデータの写しだった）
         "46": ((4000, 60000), (4000, 120000), (1, 4), 10 ** 6)}
QUANT_B = {"46": ((0.05, 20), (0.95, 20), (0.35, 20), (0.65, 20), (0.15, 20), (0.85, 20))}
csv.field_size_limit(1 << 30)
# これまでに使ったものと同じデータ
EXCLUDE = {"amazon_coauthor_shchur", "bitcoin_alpha", "bitcoin_trust", "citeseer_linqs", "cora", "cora_linqs", "deezer_friends",
           "facebook_pages", "gnutella", "heterophilous_graphs", "internet_as", "lastfm_asia", "oregon_as", "pgp_2004", "polblogs",
           "power", "pubmed_linqs", "twitch_social", "wiki_cs_links", "openflights", "caida_as", "caida_as_relationships", "route_views",
           "email_eu_core_temporal", "arxiv_collab", "us_county_flows", "foursquare_global"}
QUANT = ((1.0, 1), (0.5, 5), (0.25, 10), (0.75, 10), (0.1, 20), (0.9, 20))
GEO = (("latitude", "longitude"), ("lat", "lon"), ("lat", "lng"), ("lat", "long"))


def select():
    d = json.load(open(META / "nets.json", encoding="utf-8"))
    (n0, n1), (e0, e1), (r0, r1), _ = BATCH[B]
    used = set()
    for b in BATCH:                              # 前の回までに順位に入れたもの
        if int(b) < int(B) and (ROOT / "results" / "explore_eval" / f"nz{b}_order.json").exists() and b != "45":
            used |= {(o["coll"], o["net"]) for o in json.load(open(ROOT / "results" / "explore_eval" / f"nz{b}_order.json"))}
    coll = {}
    for k, v in sorted(d.items()):
        if v["restricted"] or k in EXCLUDE:
            continue
        an = v["analyses"]
        items = [(k, k, an)] if len(v["nets"]) == 1 and "num_vertices" in an else [(k, n, an[n]) for n in v["nets"] if n in an]
        for c, n, a in items:
            N, E = a.get("num_vertices") or 0, a.get("num_edges") or 0
            if (c, n) not in used and n0 <= N <= n1 and e0 <= E <= e1 and r0 <= E / max(N, 1) <= r1 and not a.get("is_bipartite"):
                props = [p[0] for p in a.get("vertex_properties", [])]
                coll.setdefault(c, []).append((E, n, N, props))
    Q = QUANT_B.get(B, QUANT)
    tiers = [[] for _ in Q]
    for c, L in sorted(coll.items()):
        L.sort()
        for T, (q, k) in zip(tiers, Q):
            if len(L) >= k:
                T.append((c, L[min(len(L) - 1, int(q * len(L)))]))
    order, seen = [], set()
    for T in tiers:
        for c, (E, n, N, props) in T:
            if (c, n) not in seen:
                seen.add((c, n)); order.append({"coll": c, "net": n, "N": N, "E": E, "props": props})
    json.dump(order, open(LIST, "w"), indent=0)
    print(f"集まり {len(coll)}, 順位つきの候補 {len(order)}（1 段目 {len(tiers[0])}）")


def zpath(o):
    return RAW / f"{o['coll']}__{o['net']}.csv.zip"


def download(limit=10 ** 6):
    RAW.mkdir(exist_ok=True)
    for o in json.load(open(LIST))[:limit]:
        f = zpath(o)
        if f.exists() and f.stat().st_size > 0:
            continue
        url = f"https://networks.skewed.de/net/{o['coll']}/files/{o['net']}.csv.zip"
        r = subprocess.run(["curl", "-sS", "-f", "-m", "300", "-o", str(f), url])
        print(o["coll"], o["net"], "ok" if r.returncode == 0 else "失敗", flush=True)


def rows(z, name):
    with z.open(name) as f:
        t = io.TextIOWrapper(f, encoding="utf-8", errors="replace")
        head = t.readline().lstrip("#").strip()
        cols = [c.strip() for c in next(csv.reader([head]))]
        for r in csv.reader(t):
            yield cols, r


def name(o):
    s = o["coll"] if o["net"] == o["coll"] else f"{o['coll']}_{o['net']}"
    return "nz_" + re.sub(r"[^a-z0-9_]", "_", s.lower())[:60]


def build_one(o):
    z = zipfile.ZipFile(zpath(o))
    pairs = []
    for cols, r in rows(z, "edges.csv"):
        pairs.append((int(r[0]), int(r[1])))
    geo = next((g for g in GEO if g[0] in o["props"] and g[1] in o["props"]), None)
    nm = name(o)
    if geo is None:
        mm.fr(nm + "_fr", pairs); return nm + "_fr"
    ll = {}
    for cols, r in rows(z, "nodes.csv"):
        try:
            la, lo = float(r[cols.index(geo[0])]), float(r[cols.index(geo[1])])
        except (ValueError, IndexError):
            continue
        if math.isfinite(la) and math.isfinite(lo) and abs(la) <= 90 and abs(lo) <= 180 and (la, lo) != (0.0, 0.0):
            ll[int(r[0])] = (la, lo)
    lat0 = float(np.median([q[0] for q in ll.values()]))
    m.write(nm + "_geo", {k: m.geo(lo, la, lat0) for k, (la, lo) in ll.items()}, pairs)
    return nm + "_geo"


def check(n):
    """作ったデータの大きさ（make_large.write の見積もりと同じ式）。"""
    from scipy.spatial import cKDTree
    g = json.load(open(m.OUT / f"{n}.json"))
    P = np.array([(v["x"], v["y"]) for v in g["nodes"]], float)
    if len(g["edges"]) < 300 or len(P) < 3:
        return False, len(g["edges"]), 0
    P = (P - P.min(0)) * 10000 / max(np.ptp(P, axis=0).max(), 1e-12)
    nn = cKDTree(P).query(P, k=2)[0][:, 1]
    d = np.median(nn[nn > 0]) if (nn > 0).any() else 0
    grid = 13000 / (d / 4) if d > 0 else 1e9
    return grid <= 8000, len(g["edges"]), grid


def build():
    target = BATCH[B][3]
    ok, log = [], []
    fail = ROOT / "results" / "explore_eval" / "strong" / "cubu_failed.txt"
    fail = {l.split("\t")[0] for l in fail.read_text(encoding="utf-8").splitlines()} if fail.exists() else set()
    for o in json.load(open(LIST)):
        if len(ok) >= target:
            break
        if name(o) + "_fr" in fail or name(o) + "_geo" in fail:
            log.append((o["coll"], o["net"], "CUBu が失敗した")); continue
        if not zpath(o).exists() or zpath(o).stat().st_size == 0:
            log.append((o["coll"], o["net"], "落とせなかった")); continue
        try:
            n = build_one(o)
        except Exception as e:                       # noqa: BLE001
            log.append((o["coll"], o["net"], f"作れなかった: {type(e).__name__}")); continue
        good, E, grid = check(n)
        if good:
            ok.append(n)
        else:
            log.append((o["coll"], o["net"], f"外した（エッジ {E}、グリッド {grid:.0f}²）"))
        NAMES.write_text("\n".join(ok) + "\n", newline="\n")
    json.dump(log, open(ROOT / "results" / "explore_eval" / f"nz{B}_skipped.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"作った {len(ok)} 個、外した {len(log)} 個")


if __name__ == "__main__":
    {"select": select, "download": download, "build": build}[CMD]()
