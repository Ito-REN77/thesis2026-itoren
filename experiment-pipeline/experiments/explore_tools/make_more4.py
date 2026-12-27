"""reports/31 のデータ（30 に続けてさらに約 50 個）。30 の傾向（実際の位置を持ち、ノードが密で、エッジがノードの間隔より十分長い）に合うものを、
external/datasets/ にある元データから作る（新しい入手はなし、再配布しない）。
- Gowalla・Brightkite: 都市（0.01°）、地域（0.05°など）、米国全体・欧州全体（0.1°）
- FlyWire: 横から（y と z）、神経の代表点を上から（pos_x と pos_z）、しきい値を下げたもの
    python experiments/explore_tools/make_more4.py              # すべて
    python experiments/explore_tools/make_more4.py flywire
"""
import sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
which = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
import make_more as mm          # noqa: E402
D = m.D

# 地域（緯度の範囲、経度の範囲、投影の基準緯度、マスの大きさ（度））
CITY = {"nyc": ((40.4, 41.2), (-74.5, -73.4)), "bay_area": ((37.1, 38.2), (-122.7, -121.6)), "la": ((33.6, 34.4), (-118.8, -117.6)),
        "chicago": ((41.5, 42.3), (-88.3, -87.4)), "boston": ((42.1, 42.7), (-71.5, -70.8)), "dc": ((38.6, 39.2), (-77.5, -76.8)),
        "stockholm": ((59.1, 59.6), (17.6, 18.5)), "london": ((51.2, 51.8), (-0.6, 0.4)), "austin": ((30.0, 30.6), (-98.1, -97.5)),
        "dallas": ((32.5, 33.2), (-97.5, -96.5)), "houston": ((29.5, 30.2), (-95.8, -95.0)), "seattle": ((47.3, 47.9), (-122.5, -122.0)),
        "denver": ((39.5, 40.1), (-105.3, -104.6))}
REGION = {"new_england": ((41, 47.5), (-73.8, -69.5), 44), "mid_atlantic": ((37, 42.5), (-80.5, -73.5), 40),
          "upper_midwest": ((40, 49), (-97.5, -86), 44), "pacific_nw": ((42, 49), (-124.8, -116.5), 45.5),
          "colorado": ((36.9, 41.1), (-109.1, -102), 39), "arizona": ((31.3, 37), (-114.8, -109), 34),
          "carolinas": ((32, 36.6), (-84.4, -75.4), 35), "georgia": ((30.3, 35), (-85.7, -80.8), 33),
          "ohio_valley": ((36.5, 42), (-89, -80.5), 39), "denmark": ((54.5, 57.8), (8, 13), 56),
          "nordics": ((55, 66), (4.5, 31.5), 61), "austria_swiss": ((45.8, 49), (5.9, 17.2), 47.5),
          "poland": ((49, 55), (14, 24.2), 52), "netherlands": ((50.7, 53.6), (3.3, 7.3), 52)}
GEO = {f"{k}_city": (*v, sum(v[0]) / 2, .01) for k, v in CITY.items()}
GEO.update({k: (*v, .025 if k == "netherlands" else .05) for k, v in REGION.items()})
GEO.update({"us_all": ((24, 50), (-125, -66), 38, .1), "europe_all": ((35, 71), (-11, 32), 52, .1),
            "japan_fine": ((33, 37), (134, 141), 35.5, .05)})
GOWALLA = [f"{c}_city" for c in CITY if c != "denver"] + list(REGION) + ["us_all", "europe_all"]
BRIGHTKITE = [f"{c}_city" for c in ("nyc", "bay_area", "la", "chicago", "boston", "dc", "denver", "seattle")] + \
             ["colorado", "new_england", "mid_atlantic", "pacific_nw", "japan_fine", "us_all"]


def checkins():
    mm.GEO.update(GEO)
    mm.checkins(("gowalla/loc-gowalla_totalCheckins.txt.gz", "gowalla/loc-gowalla_edges.txt.gz"), GOWALLA, "gowalla")
    mm.checkins(("snap3/loc-brightkite_totalCheckins.txt.gz", "snap3/loc-brightkite_edges.txt.gz"), BRIGHTKITE, "brightkite")


def flywire():
    """make_more3.flywire と同じ作り方。z は 10 倍する（x, y は 4 nm、z は 40 nm の単位）。"""
    a = pd.read_csv(D / "flywire" / "neuron_annotations.tsv", sep="\t", low_memory=False,
                    usecols=["root_id", "soma_x", "soma_y", "soma_z", "pos_x", "pos_y", "pos_z"])
    c = pd.read_feather(D / "flywire" / "proofread_connections_783.feather")
    g = c.groupby(["pre_pt_root_id", "post_pt_root_id"])["syn_count"].sum()
    for tag, (cx, cy), ks in (("_side", ("soma_z", "soma_y"), (50, 100, 200)), ("_pos_top", ("pos_x", "pos_z"), (50, 100, 200)),
                              ("_top", ("soma_x", "soma_z"), (30,)), ("_pos", ("pos_x", "pos_y"), (30,))):
        b = a[["root_id", cx, cy]].dropna()
        sx = 10.0 if cx.endswith("_z") else 1.0
        sy = 10.0 if cy.endswith("_z") else 1.0
        xy = {int(k): (float(x) * sx, float(y) * sy) for k, x, y in b.itertuples(index=False)}
        for k in ks:
            h = g[g >= k]
            m.write(f"flywire{tag}_{k}", xy, ((int(p), int(q)) for p, q in h.index))


jobs = {"checkins": checkins, "flywire": flywire}
if __name__ == "__main__":
    for k in which or jobs:
        try: jobs[k]()
        except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
