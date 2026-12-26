"""reports/30 のデータ。29・30 で分かった傾向（実際の位置を持ち、ノードが密で、エッジがノードの間隔より十分長い）に合うものを、
external/datasets/ にある元データから作る（新しい入手はなし、再配布しない）。
- Gowalla・Brightkite: 人の多い地域を細かいマスで
- FlyWire: シナプス数のしきい値を変える、上から見る（x と z）、細胞体ではなく神経の代表点（pos_x, pos_y）を使う
    python experiments/explore_tools/make_more3.py              # すべて
    python experiments/explore_tools/make_more3.py flywire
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
REG = {"us_northeast_xfine": ((37, 45.5), (-81, -69), 41, .025), "us_east": ((25, 45.5), (-91, -69), 36, .1),
       "us_east_fine": ((25, 45.5), (-91, -69), 36, .05), "california": ((32, 42.1), (-124.5, -114), 37, .05),
       "florida": ((24.5, 31), (-87.7, -80), 28, .05), "great_lakes": ((38, 47), (-93, -78), 42, .05),
       "us_southeast": ((29, 37), (-92, -75), 33, .05), "sweden": ((55, 61), (11, 19.5), 58, .05),
       "benelux": ((49.4, 53.6), (2.5, 7.3), 51.5, .05), "germany_xfine": ((47, 55.5), (2.5, 15.5), 51, .025),
       "uk_xfine": ((49.5, 59), (-11, 2), 54, .025), "texas_xfine": ((25.5, 37), (-107, -93), 31, .025)}
GOWALLA = ("us_northeast_xfine", "us_east", "us_east_fine", "california", "florida", "great_lakes", "us_southeast",
           "sweden", "benelux", "germany_xfine", "uk_xfine", "texas_xfine")
BRIGHTKITE = ("us_northeast_xfine", "us_east", "us_east_fine", "california", "florida", "great_lakes")


def checkins():
    mm.GEO.update(REG)
    mm.checkins(("gowalla/loc-gowalla_totalCheckins.txt.gz", "gowalla/loc-gowalla_edges.txt.gz"), GOWALLA, "gowalla")
    mm.checkins(("snap3/loc-brightkite_totalCheckins.txt.gz", "snap3/loc-brightkite_edges.txt.gz"), BRIGHTKITE, "brightkite")


def flywire():
    """make_cand.flywire と同じ作り方で、位置の列としきい値を変える。"""
    a = pd.read_csv(D / "flywire" / "neuron_annotations.tsv", sep="\t", low_memory=False,
                    usecols=["root_id", "soma_x", "soma_y", "soma_z", "pos_x", "pos_y"])
    c = pd.read_feather(D / "flywire" / "proofread_connections_783.feather")
    g = c.groupby(["pre_pt_root_id", "post_pt_root_id"])["syn_count"].sum()
    for tag, (cx, cy), ks in (("", ("soma_x", "soma_y"), (70, 150, 200, 300)), ("_top", ("soma_x", "soma_z"), (50, 100, 200)),
                              ("_pos", ("pos_x", "pos_y"), (50, 100, 200))):
        b = a[["root_id", cx, cy]].dropna()
        sy = 10.0 if cy.endswith("_z") else 1.0           # 座標の単位は x, y が 4 nm、z が 40 nm（FlyWire のボクセル）
        xy = {int(k): (float(x), float(y) * sy) for k, x, y in b.itertuples(index=False)}
        for k in ks:
            h = g[g >= k]
            m.write(f"flywire{tag}_{k}", xy, ((int(p), int(q)) for p, q in h.index))


jobs = {"checkins": checkins, "flywire": flywire}
if __name__ == "__main__":
    for k in which or jobs:
        try: jobs[k]()
        except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
