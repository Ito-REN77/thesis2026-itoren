"""reports/32 のデータ。29〜31 で評価の高かったデータ（チェックインの友人関係を、利用者の住む場所に置いたもの）に似たものを、
新しく入手した 2 つのデータから作る。元データは external/datasets/<名前>/ に置く（再配布しない）。
- Weeplaces（Zenodo 6369319、CC BY 4.0）: weeplaces/weeplace_checkins.csv, weeplace_friends.csv
- Foursquare（LBSN2Vec++、Yang ら、4TU doi:10.4121/15112308、CC BY 4.0）: figshare からは落とせなかった（504 と 202）ので、
  同じデータを Netzschleuder（networks.skewed.de/net/foursquare_global）の CSV で入手した: foursquare/checkins.csv.zip,
  friendship_old.csv.zip, friendship_new.csv.zip
作り方は make_more.checkins と同じ（利用者の位置は最も多くチェックインした地点、マスごとに 1 ノード、友人関係をマスの間のエッジにする）。
    python experiments/explore_tools/make_more5.py weeplaces foursquare
"""
import math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
which = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
D = m.D

# 地域（緯度の範囲、経度の範囲、投影の基準緯度、マスの大きさ（度））
REG = {"us_northeast": ((37, 45.5), (-81, -69), 41), "us_east": ((25, 45.5), (-91, -69), 36), "us_all": ((24, 50), (-125, -66), 38),
       "us_west": ((32, 49), (-125, -114), 40), "california": ((32, 42.1), (-124.5, -114), 37), "great_lakes": ((38, 47), (-93, -78), 42),
       "texas": ((25.5, 37), (-107, -93), 31), "europe": ((35, 71), (-11, 32), 52), "uk": ((49.5, 59), (-11, 2), 54),
       "germany": ((47, 55.5), (2.5, 15.5), 51), "japan": ((30, 46), (128, 146), 36), "kanto_kansai": ((33, 37), (134, 141), 35.5),
       "turkey": ((35.8, 42.2), (25.6, 45), 39), "brazil_se": ((-26, -18), (-52, -39), -22), "indonesia_java": ((-9, -5.8), (105, 115), -7.4),
       "malaysia_sg": ((1, 7), (99.5, 104.5), 4), "mexico": ((14.5, 32.8), (-117.5, -86.5), 23), "thailand": ((5.5, 20.5), (97.3, 105.7), 13),
       "korea": ((33, 38.7), (124.5, 130), 36), "philippines": ((5, 19), (117, 127), 12), "russia_w": ((50, 61), (28, 50), 56),
       "middle_east": ((22, 33), (34, 57), 27)}


def place(tag, home, E, regions):
    """home: {利用者: (緯度, 経度)}、E: (利用者, 利用者) の列。regions: [(地域, マスの大きさ)]。"""
    E = list(E)
    for name, s in regions:
        (la0, la1), (lo0, lo1), lat0 = REG[name]
        H = {u: q for u, q in home.items() if la0 <= q[0] <= la1 and lo0 <= q[1] <= lo1 and q != (0.0, 0.0)}
        mem = defaultdict(list)
        for u, (la, lo) in H.items():
            mem[math.floor(la / s), math.floor(lo / s)].append((lo, la))
        cell = {u: (math.floor(la / s), math.floor(lo / s)) for u, (la, lo) in H.items()}
        m.write(f"{tag}_{name}_{s:g}", {k: m.geo(*np.mean(v, 0), lat0) for k, v in mem.items()},
                ((cell[a], cell[b]) for a, b in E if a in cell and b in cell))


def homes(rows):
    """(利用者, 緯度, 経度) の列から、最も多くチェックインした地点（同数なら小さい座標）。"""
    cnt = defaultdict(Counter)
    for u, la, lo in rows:
        cnt[u][la, lo] += 1
    return {u: min(c.items(), key=lambda kv: (-kv[1], kv[0]))[0] for u, c in cnt.items()}


def weeplaces():
    import csv
    def rows():
        with open(D / "weeplaces" / "weeplace_checkins.csv", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                try: yield r["userid"], float(r["lat"]), float(r["lon"])
                except (ValueError, TypeError): pass
    home = homes(rows())
    with open(D / "weeplaces" / "weeplace_friends.csv", encoding="utf-8", newline="") as f:
        E = [(r["userid1"], r["userid2"]) for r in csv.DictReader(f)]
    place("weeplaces", home, E, [("us_northeast", .05), ("us_northeast", .025), ("us_east", .1), ("us_east", .05), ("us_all", .1),
                                 ("us_all", .25), ("us_west", .05), ("california", .05), ("great_lakes", .05), ("texas", .05),
                                 ("europe", .1), ("europe", .25)])


def foursquare():
    """checkins は利用者と店の二部グラフ（店に緯度・経度がある）。利用者の位置は最も多くチェックインした店。
    友人関係は 2 つ（old: 集める前の 2012 年 3 月、new: 集めた後の 2014 年 5 月）。"""
    import zipfile
    import pandas as pd
    F = D / "foursquare"
    with zipfile.ZipFile(F / "checkins.csv.zip") as z:
        nd = pd.read_csv(z.open("nodes.csv"), usecols=[0, 1, 2, 3, 4], names=["i", "name", "is_user", "lat", "lon"], skiprows=1,
                         dtype={"name": str})
        ed = pd.read_csv(z.open("edges.csv"), usecols=[0, 1], names=["u", "v"], skiprows=1)
    user = nd[nd.is_user == 1]; venue = nd[nd.is_user == 0].set_index("i")
    ed = ed[ed.v.isin(venue.index)]
    c = ed.groupby(["u", "v"]).size().reset_index(name="n").sort_values(["u", "n", "v"], ascending=[True, False, True])
    top = c.drop_duplicates("u")                                   # 最も多い店（同数なら番号の小さい店）
    uid = dict(zip(user.i, user.name.astype(int)))
    home = {uid[u]: (float(venue.lat[v]), float(venue.lon[v])) for u, v in zip(top.u, top.v)}
    for snap, regions in (("new", [("us_northeast", .05), ("us_northeast", .025), ("us_east", .1), ("us_east", .05), ("us_all", .1),
                                   ("us_all", .25), ("california", .05), ("great_lakes", .05), ("europe", .1), ("europe", .25),
                                   ("uk", .05), ("germany", .05), ("japan", .1), ("japan", .05), ("kanto_kansai", .025),
                                   ("turkey", .1), ("turkey", .05), ("brazil_se", .05), ("brazil_se", .025), ("indonesia_java", .05),
                                   ("indonesia_java", .025), ("malaysia_sg", .05), ("malaysia_sg", .025), ("mexico", .1),
                                   ("thailand", .1), ("korea", .05), ("philippines", .1), ("russia_w", .1), ("middle_east", .1),
                                   ("us_west", .05)]),
                          ("old", [("us_east", .05), ("us_all", .1), ("europe", .1), ("japan", .05), ("kanto_kansai", .025),
                                   ("turkey", .05), ("brazil_se", .05), ("indonesia_java", .05), ("malaysia_sg", .05)])):
        with zipfile.ZipFile(F / f"friendship_{snap}.csv.zip") as z:
            fn = pd.read_csv(z.open("nodes.csv"), usecols=[0, 1], names=["i", "name"], skiprows=1)
            fe = pd.read_csv(z.open("edges.csv"), names=["a", "b"], skiprows=1)
        nm = dict(zip(fn.i, fn.name))
        place(f"foursquare_{snap}", home, ((nm[a], nm[b]) for a, b in zip(fe.a, fe.b)), regions)


jobs = {"weeplaces": weeplaces, "foursquare": foursquare}
if __name__ == "__main__":
    for k in which or jobs:
        try: jobs[k]()
        except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
