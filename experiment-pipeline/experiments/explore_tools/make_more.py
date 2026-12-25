"""reports/27 のデータ（26 で伊藤が選んだものに近い種類を、大きめのものまで約 50 個）。元データは external/datasets/（再配布しない）。
位置: 実際の位置（Gowalla・Brightkite の地域、自転車シェア、郡の通勤）か、Fruchterman–Reingold（igraph、seed 0、最大の連結成分）。
    python experiments/explore_tools/make_more.py               # すべて
    python experiments/explore_tools/make_more.py bikes commute
"""
import csv, gzip, io, math, random, sys, tarfile, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
which = sys.argv[1:]; sys.argv = sys.argv[:1]          # make_large は引数を実行するので、空にしてから読む
sys.path.insert(0, str(HERE))
import make_large as m  # noqa: E402
D = m.D

# 地域（緯度の範囲、経度の範囲、投影の基準緯度、マスの大きさ（度））
GEO = {"japan": ((30, 46), (128, 146), 36, .1), "uk": ((49.5, 59), (-11, 2), 54, .1), "germany": ((47, 55.5), (2.5, 15.5), 51, .1),
       "france": ((42, 51.5), (-5, 8.5), 47, .1), "iberia": ((36, 44), (-10, 4), 40, .1), "italy": ((36, 47.5), (6, 19), 42, .1),
       "scandinavia": ((54, 71), (4, 32), 62, .25), "us_west": ((32, 49), (-125, -114), 40, .1), "us_northeast": ((37, 45.5), (-81, -69), 41, .1),
       "texas": ((25.5, 37), (-107, -93), 31, .1), "australia": ((-44, -10), (112, 154), -28, .25), "brazil": ((-34, -2), (-74, -34), -15, .25),
       "germany_fine": ((47, 55.5), (2.5, 15.5), 51, .05), "us_west_fine": ((32, 49), (-125, -114), 40, .05), "texas_fine": ((25.5, 37), (-107, -93), 31, .05)}


def checkins(prefix, regions, tag):
    """make_large.gowalla と同じ作り方（位置は最も多くチェックインした地点、マスごとに 1 ノード）。"""
    cnt = defaultdict(Counter)
    for line in gzip.open(D / prefix[0], "rt"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4:
            try: cnt[int(p[0])][float(p[2]), float(p[3])] += 1
            except ValueError: pass
    home = {u: min(c.items(), key=lambda kv: (-kv[1], kv[0]))[0] for u, c in cnt.items()}
    E = [tuple(map(int, l.split())) for l in gzip.open(D / prefix[1], "rt") if l.strip()]
    for name in regions:
        (la0, la1), (lo0, lo1), lat0, s = GEO[name]
        H = {u: q for u, q in home.items() if la0 <= q[0] <= la1 and lo0 <= q[1] <= lo1 and q != (0.0, 0.0)}
        mem = defaultdict(list)
        for u, (la, lo) in H.items():
            mem[math.floor(la / s), math.floor(lo / s)].append((lo, la))
        cell = {u: (math.floor(la / s), math.floor(lo / s)) for u, (la, lo) in H.items()}
        m.write(f"{tag}_{name}", {k: m.geo(*np.mean(v, 0), lat0) for k, v in mem.items()},
                ((cell[a], cell[b]) for a, b in E if a in cell and b in cell))


def gowalla():
    checkins(("gowalla/loc-gowalla_totalCheckins.txt.gz", "gowalla/loc-gowalla_edges.txt.gz"),
             [k for k in GEO if k not in ("japan", "australia", "brazil", "iberia", "italy")], "gowalla")     # 外した地域はノードが少なすぎた


def brightkite():
    checkins(("snap3/loc-brightkite_totalCheckins.txt.gz", "snap3/loc-brightkite_edges.txt.gz"),
             ("japan", "uk", "germany", "us_west", "us_northeast"), "brightkite")     # texas はエッジが少なすぎた


def bikes():
    for n, f, lat0, ks in (("divvy", "divvy_202409.zip", 41.9, (30, 10, 3)), ("baywheels", "baywheels_202409.zip", 37.8, (10, 3)),
                           ("bluebikes", "bluebikes_202409.zip", 42.4, (30, 10, 3)), ):
        m.bike(n, D / "bikes" / f, lat0, ks)


def commute(ks=(100, 20, 5)):
    """米国本土の郡の間の通勤（ACS 2016–2020）。両方向の合計で k 人以上の組。位置は郡の内部の点（make_large.census と同じ）。"""
    import openpyxl
    with zipfile.ZipFile(D / "census" / "2020_Gaz_counties_national.zip") as z:
        c = pd.read_csv(z.open("2020_Gaz_counties_national.txt"), sep="\t", dtype={"GEOID": str})
    c.columns = c.columns.str.strip()
    c = c[~c.USPS.isin(["AK", "HI", "PR"])]
    xy = {g: m.geo(x, y, 38) for g, x, y in zip(c.GEOID, c.INTPTLONG, c.INTPTLAT)}
    w = Counter()
    for r in openpyxl.load_workbook(D / "commute" / "table1.xlsx", read_only=True).worksheets[0].iter_rows(min_row=9, values_only=True):
        if r[0] is None or r[4] is None or not isinstance(r[8], (int, float)):
            continue
        a, b = f"{r[0]}{r[1]}", f"{str(r[4])[-2:]}{r[5]}"
        if a != b and a in xy and b in xy:
            w[min(a, b), max(a, b)] += int(r[8])
    for k in ks:
        m.write(f"commute_{k}", xy, [e for e, v in w.items() if v >= k])


def fr(name, pairs):
    """位置のないグラフ。最大の連結成分を Fruchterman–Reingold（igraph、seed 0、500 反復）で置く。"""
    import igraph as ig
    random.seed(0)
    E = {(a, b) if a < b else (b, a) for a, b in pairs if a != b}
    ids = sorted({k for e in E for k in e}); idx = {k: i for i, k in enumerate(ids)}
    g = ig.Graph(n=len(ids), edges=[(idx[a], idx[b]) for a, b in E])
    g = g.connected_components().giant()
    P = np.array(g.layout_fruchterman_reingold(niter=500).coords)
    m.write(name, {i: tuple(p) for i, p in enumerate(P)}, g.get_edgelist())


def txt(f, sep=None, skip="#"):
    op = gzip.open if f.endswith(".gz") else open
    for l in op(D / f, "rt"):
        if l.strip() and not l.startswith(skip):
            p = l.replace(",", " ").split() if sep is None else l.strip().split(sep)
            yield int(p[0]), int(p[1])


def snap():
    for n in ("ca-CondMat", "ca-HepTh", "ca-AstroPh", "ca-GrQc", "email-Enron", "cit-HepTh", "p2p-Gnutella04", "p2p-Gnutella08",
              "p2p-Gnutella24", "p2p-Gnutella30", "oregon1_010331", "as20000102", "CollegeMsg", "soc-Epinions1", "soc-Slashdot0811"):
        f = f"snap3/{n}.txt.gz" if (D / f"snap3/{n}.txt.gz").exists() else f"snap/{n}.txt.gz"
        try: fr(f"{n.lower().replace('-', '_')}_fr", txt(f))
        except Exception as e: print(f"  {n}: 失敗 {type(e).__name__} {e}", flush=True)
    for n in ("soc-sign-bitcoinotc", "soc-sign-bitcoinalpha"):
        fr(f"{n[9:]}_fr", txt(f"snap3/{n}.csv.gz"))


def gemsec():
    for arc, sub, names in (("gemsec_facebook_dataset.tar.gz", "facebook_clean_data", ("politician", "government", "tvshow", "company", "athletes", "public_figure", "new_sites")),
                            ("gemsec_deezer_dataset.tar.gz", "deezer_clean_data", ("HR", "HU", "RO"))):
        with tarfile.open(D / "snap3" / arc) as t:
            for n in names:
                rows = list(csv.reader(io.TextIOWrapper(t.extractfile(f"{sub}/{n}_edges.csv"), "utf-8")))[1:]
                fr(f"{'fb' if 'face' in sub else 'deezer'}_{n.lower()}_fr", ((int(a), int(b)) for a, b in rows))


jobs = {"gowalla": gowalla, "brightkite": brightkite, "bikes": bikes, "commute": commute, "snap": snap, "gemsec": gemsec}
if __name__ == "__main__":
    for k in which or jobs:
        try: jobs[k]()
        except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
