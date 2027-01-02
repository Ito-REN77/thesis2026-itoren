"""reports/45: これまでのエッジバンドリング手法の論文で使われたデータのうち、手に入るものを作る。
どの論文がどのデータを使ったかは reports/45_eb_datasets.md。ここで新しく作るのは次のもの（ほかは作ってある）。
  eb_yeast_fr       SuiteSparse Pajek/yeast（MINGLE、3DHEB、スペクトル疎化の yeastppi）。最大の連結成分を FR で置く
  eb_net50_fr       SuiteSparse Andrianov/net50（MINGLE、3DHEB）。同上
  eb_net100_fr      SuiteSparse Andrianov/net100（MINGLE、3DHEB）。同上
  eb_amazon0302_fr  SuiteSparse SNAP/amazon0302（MINGLE）。同上
  eb_us_flights     R の edgebundle パッケージの us_flights（空港の緯度・経度）
  eb_metro_berlin   同じく metro_berlin（駅の緯度・経度）
  eb_us_migration   同じく us_migration の 2010 年（州の間の全組）。州の位置は 2020 年の Gazetteer の郡の位置を、陸の面積で重みづけた平均
  eb_cubu_<名前>    CUBu の公式コードに付いている DATA/*.trl（多次元データの射影の誤差を表す線）。線の両端を点にする（同じ座標は 1 点）
  eb_noise          EPB の Noise（ノード 1000 個を正方形に一様に置き、完全マッチングでつなぐ）。seed 0
元データは external/datasets/ss_eb/（SuiteSparse）、external/datasets/edgebundle/、external/cubu/DATA/、external/datasets/census/ に置く（再配布しない）。
    python experiments/explore_tools/make_ebbench.py download
    python experiments/explore_tools/make_ebbench.py build
"""
import io, json, subprocess, sys, tarfile, warnings, zipfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
CMD = sys.argv[1]; sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
import make_more as mm          # noqa: E402
D = m.D
ROOT = HERE.parents[1]
SS = {"eb_yeast_fr": ("Pajek", "yeast"), "eb_net50_fr": ("Andrianov", "net50"), "eb_net100_fr": ("Andrianov", "net100"),
      "eb_amazon0302_fr": ("SNAP", "amazon0302")}
STATES = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO", "Connecticut": "CT",
          "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
          "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI",
          "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH",
          "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
          "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
          "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY"}


def download():
    (D / "ss_eb").mkdir(exist_ok=True)
    for g, n in SS.values():
        f = D / "ss_eb" / f"{g}__{n}.tar.gz"
        if not f.exists():
            r = subprocess.run(["curl", "-sS", "-L", "-f", "-m", "900", "-o", str(f), f"https://sparse.tamu.edu/MM/{g}/{n}.tar.gz"])
            print(g, n, "ok" if r.returncode == 0 else "失敗", flush=True)


def mtx_pairs(g, n):
    with tarfile.open(D / "ss_eb" / f"{g}__{n}.tar.gz") as t:
        mem = next(x for x in t.getmembers() if x.name.endswith(f"/{n}.mtx"))
        head = True
        for l in io.TextIOWrapper(t.extractfile(mem), encoding="utf-8", errors="replace"):
            if l.startswith("%") or not l.strip():
                continue
            if head:
                head = False; continue
            p = l.split()
            yield int(p[0]), int(p[1])


def rda_igraph(n, lat, lon):
    import rdata
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = rdata.read_rda(str(D / "edgebundle" / f"{n}.rda"))[n]
    va = d[8][2]
    la, lo = np.asarray(va[lat], float), np.asarray(va[lon], float)
    lat0 = float(np.median(la))
    xy = {i: m.geo(lo[i], la[i], lat0) for i in range(int(d[0][0]))}
    m.write(f"eb_{n}", xy, zip(d[2].astype(int), d[3].astype(int)))      # igraph の from / to は 0 始まり


def us_migration():
    import pandas as pd, rdata
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = rdata.read_rda(str(D / "edgebundle" / "us_migration.rda"))["us_migration"]
    with zipfile.ZipFile(D / "census" / "2020_Gaz_counties_national.zip") as z:
        c = pd.read_csv(z.open("2020_Gaz_counties_national.txt"), sep="\t")
    c.columns = c.columns.str.strip()
    xy = {}
    for s, k in STATES.items():
        q = c[c.USPS == k]
        la, lo = np.average(q.INTPTLAT, weights=q.ALAND), np.average(q.INTPTLONG, weights=q.ALAND)
        xy[s] = m.geo(lo, la, 38)
    d = d[d.year == 2010]
    m.write("eb_us_migration", xy, zip(d["from"], d["to"]))


def trl(n):
    pts, E = {}, []
    for l in open(ROOT / "external" / "cubu" / "DATA" / f"{n}.trl"):
        v = l.partition(":")[2].split()
        if len(v) < 4:
            continue
        a, b = (float(v[0]), float(v[1])), (float(v[-2]), float(v[-1]))
        E.append((pts.setdefault(a, len(pts)), pts.setdefault(b, len(pts))))
    m.write(f"eb_cubu_{n}", {i: (x, -y) for (x, y), i in pts.items()}, E)


def noise():
    rng = np.random.default_rng(0)
    P = rng.random((1000, 2)) * 1000
    perm = rng.permutation(1000)
    m.write("eb_noise", {i: tuple(p) for i, p in enumerate(P)}, [(int(perm[2 * k]), int(perm[2 * k + 1])) for k in range(500)])


def build():
    for name, (g, n) in SS.items():
        mm.fr(name, list(mtx_pairs(g, n)))
    rda_igraph("us_flights", "latitude", "longitude")
    rda_igraph("metro_berlin", "lat", "lon")
    us_migration()
    for n in ("segmentation_lamp", "us_counties_lamp", "us_counties_lsp"):
        trl(n)
    noise()


if __name__ == "__main__":
    {"download": download, "build": build}[CMD]()
