"""reports/38: ノードはすべて置き、エッジは一部だけを描く実データ（エッジのないノードが背景になる）。
37 の合成データ（エッジのないノードの壁）にあたる構造が、実データで自然に出る場合を試す。
元データは external/datasets/ の下（再配布しない）。
    python experiments/explore_tools/make_context.py          # すべて
    python experiments/explore_tools/make_context.py japan    # 1 つだけ
- of_*: OpenFlights。範囲の中の空港をすべてノードにし、1 社の路線（両端が範囲の中）だけをエッジにする。
  of_longhaul は世界の空港すべてと、大圏距離 4000 km 以上の路線。
- census_ctx_*: 米国本土の郡をすべてノードにし、郡の間の引っ越し（2016–2020 年）の一部だけをエッジにする。
- arxiv_ctx_*: arxiv_2018 と同じ配置（UMAP）のノードすべてと、分野の違う論文の間の引用だけ、または 2020 年の論文どうしの引用だけ。
- jp_flights: 国土数値情報の鉄道（N02-23）の駅（0.05 度のマスごとにまとめる）と日本の空港をノードにし、OpenFlights の日本の国内線だけをエッジにする。
"""
import json, sys, zipfile
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
WHICH = sys.argv[1:]; sys.argv = sys.argv[:1]   # make_large は読み込むときに sys.argv を見る
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
D = m.D


def km(lon1, lat1, lon2, lat2):
    p1, p2, dl = np.radians(lat1), np.radians(lat2), np.radians(lon2 - lon1)
    return 6371 * np.arccos(np.clip(np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl), -1, 1))


def flights():
    a = pd.read_csv(D / "openflights" / "airports.dat", header=None, na_values="\\N")
    ll = {int(r[0]): (float(r[7]), float(r[6])) for r in a.itertuples(index=False) if pd.notna(r[6])}
    r = pd.read_csv(D / "openflights" / "routes.dat", header=None, na_values="\\N").dropna(subset=[3, 5])
    r = r[r[3].astype(int).isin(ll) & r[5].astype(int).isin(ll)]
    # （名前, 航空会社, 経度の範囲, 緯度の範囲, 投影の基準緯度）
    for name, al, (x0, x1), (y0, y1), lat0 in [("of_FR_europe", "FR", (-25, 45), (25, 72), 50), ("of_U2_europe", "U2", (-25, 45), (25, 72), 50),
                                               ("of_AA_na", "AA", (-170, -50), (10, 72), 40), ("of_UA_na", "UA", (-170, -50), (10, 72), 40),
                                               ("of_CZ_china", "CZ", (70, 140), (15, 55), 32)]:
        box = {k for k, (x, y) in ll.items() if x0 <= x <= x1 and y0 <= y <= y1}
        e = [(int(p), int(q)) for c, p, q in zip(r[0], r[3], r[5]) if c == al and int(p) in box and int(q) in box]
        m.write(name, {k: m.geo(*ll[k], lat0) for k in box}, e, keep_all=True)
    d = km(*np.array([ll[int(p)] for p in r[3]]).T, *np.array([ll[int(q)] for q in r[5]]).T)
    e = [(int(p), int(q)) for p, q, x in zip(r[3], r[5], d) if x >= 4000]
    m.write("of_longhaul", {k: (x, -y) for k, (x, y) in ll.items()}, e, keep_all=True)


def census():
    with zipfile.ZipFile(D / "census" / "2020_Gaz_counties_national.zip") as z:
        c = pd.read_csv(z.open("2020_Gaz_counties_national.txt"), sep="\t", dtype={"GEOID": str})
    c.columns = c.columns.str.strip()
    c = c[~c.USPS.isin(["AK", "HI", "PR"])]
    ll = {g: (x, y) for g, x, y in zip(c.GEOID, c.INTPTLONG, c.INTPTLAT)}
    xy = {g: m.geo(x, y, 38) for g, (x, y) in ll.items()}
    w = Counter()
    for line in open(D / "census" / "CtyxCty_US.txt", encoding="latin-1"):
        a, b, f = line[1:6], line[7:12], line.split()[-2]
        if a in xy and b in xy and f.isdigit():
            w[min(a, b), max(a, b)] += int(f)
    m.write("census_ctx_k1000", xy, [e for e, v in w.items() if v >= 1000], keep_all=True)
    m.write("census_ctx_long", xy, [(a, b) for (a, b), v in w.items() if v >= 100 and km(*ll[a], *ll[b]) >= 1000], keep_all=True)


def arxiv():
    d = D / "arxiv" / "arxiv" / "raw"
    year = pd.read_csv(d / "node_year.csv.gz", header=None)[0].to_numpy()
    E = pd.read_csv(d / "edge.csv.gz", header=None).to_numpy()
    lab = pd.read_csv(d / "node-label.csv.gz", header=None)[0].to_numpy()
    keep = year >= 2018                         # make_feat.arxiv と同じノード、同じ順
    ids = np.flatnonzero(keep); new = -np.ones(len(year), int); new[ids] = np.arange(len(ids))
    g = json.load(open(D / "built" / "arxiv_2018.json", encoding="utf-8"))
    assert len(g["nodes"]) == len(ids)
    xy = {v["id"]: (v["x"], v["y"]) for v in g["nodes"]}
    Ek = E[keep[E[:, 0]] & keep[E[:, 1]]]
    cross = Ek[lab[Ek[:, 0]] != lab[Ek[:, 1]]]
    m.write("arxiv_ctx_cross", xy, zip(new[cross[:, 0]].tolist(), new[cross[:, 1]].tolist()), keep_all=True)
    y20 = Ek[(year[Ek[:, 0]] == 2020) & (year[Ek[:, 1]] == 2020)]
    m.write("arxiv_ctx_2020", xy, zip(new[y20[:, 0]].tolist(), new[y20[:, 1]].tolist()), keep_all=True)


def japan():
    g = json.load(open(D / "ksj_n02" / "utf8" / "N02-23_Station.geojson", encoding="utf-8"))
    st = {}
    for f in g["features"]:                     # 駅は 0.05 度のマスごとに 1 つにまとめ、駅の線の中点の平均を位置にする（グリッドを小さくするため）
        c = np.array(f["geometry"]["coordinates"], float).mean(0)
        st.setdefault(("s",) + tuple(np.floor(c / .05).astype(int).tolist()), []).append(c)
    ll = {k: tuple(np.mean(v, 0)) for k, v in st.items()}
    a = pd.read_csv(D / "openflights" / "airports.dat", header=None, na_values="\\N")
    a = a[(a[3] == "Japan") & a[6].notna()]
    ll |= {("a", int(r[0])): (float(r[7]), float(r[6])) for r in a.itertuples(index=False)}
    r = pd.read_csv(D / "openflights" / "routes.dat", header=None, na_values="\\N").dropna(subset=[3, 5])
    e = [(("a", int(p)), ("a", int(q))) for p, q in zip(r[3], r[5]) if ("a", int(p)) in ll and ("a", int(q)) in ll]
    m.write("jp_flights", {k: m.geo(*v, 36) for k, v in ll.items()}, e, keep_all=True)


if __name__ == "__main__":
    for f in ([globals()[a] for a in WHICH] or (flights, census, arxiv, japan)):
        f()
    names = ["of_FR_europe", "of_U2_europe", "of_AA_na", "of_UA_na", "of_CZ_china", "of_longhaul", "census_ctx_k1000", "census_ctx_long",
             "arxiv_ctx_2020", "jp_flights", "arxiv_2018", "arxiv_ctx_cross"]   # arxiv_2018 は make_feat.py で作ったもの
    (HERE.parents[1] / "results" / "explore_eval" / "ctx38_names.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
