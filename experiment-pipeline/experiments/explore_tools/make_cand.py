"""データの候補を増やす（reports/25）。位置の作り方は 3 通り: 特徴量の UMAP（make_feat.layout）、実際の位置、ForceAtlas2。
元データは external/datasets/ の下（再配布しない。入手先は reports/25）。
    python experiments/explore_tools/make_cand.py            # すべて
    python experiments/explore_tools/make_cand.py hetero openflights
"""
import gzip, io, json, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent
which = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
from make_feat import layout, sparse_rows, musae, M  # noqa: E402
D = m.D


def gnnbench2():
    z = np.load(D / "gnnbench2" / "cora_full.npz", allow_pickle=False)
    A = sp.csr_matrix((z["adj_data"], z["adj_indices"], z["adj_indptr"]), shape=z["adj_shape"])
    X = sp.csr_matrix((z["attr_data"], z["attr_indices"], z["attr_indptr"]), shape=z["attr_shape"])
    A = sp.triu(A + A.T, 1).tocoo()
    layout("cora_full", X, zip(A.row.tolist(), A.col.tolist()), z["labels"])


def hetero():
    """Platonov ら の heterophilous-graphs。"""
    for n in ("roman_empire", "amazon_ratings", "minesweeper", "tolokers", "questions"):
        z = np.load(D / "hetero" / f"{n}.npz", allow_pickle=False)
        X = z["node_features"].astype(float)
        layout(n, X, map(tuple, z["edges"].tolist()), z["node_labels"], dense=True)


def film():
    d = D / "geomgcn" / "film"
    rows = [l.rstrip("\n").split("\t") for l in open(d / "out1_node_feature_label.txt")][1:]
    ids = {int(r[0]): i for i, r in enumerate(rows)}
    X = sparse_rows([[int(x) for x in r[1].split(",") if x] for r in rows], 932)
    E = [tuple(map(int, l.split())) for l in list(open(d / "out1_graph_edges.txt"))[1:]]
    layout("film", X, ((ids[a], ids[b]) for a, b in E), [int(r[2]) for r in rows])


def twitch2():
    for c in ("PTBR", "RU"):
        t = M / "twitch" / c
        musae(f"twitch_{c}", t / f"musae_{c}_edges.csv", t / f"musae_{c}_features.json", t / f"musae_{c}_target.csv")


def arxiv_all():
    d = D / "arxiv" / "arxiv" / "raw"
    E = pd.read_csv(d / "edge.csv.gz", header=None).to_numpy()
    X = pd.read_csv(d / "node-feat.csv.gz", header=None).to_numpy()
    lab = pd.read_csv(d / "node-label.csv.gz", header=None)[0].to_numpy()
    layout("arxiv_all", X, map(tuple, E.tolist()), lab, dense=True)


def openflights():
    """空港の経度・緯度（正距円筒、y は下向き）と路線。"""
    a = pd.read_csv(D / "openflights" / "airports.dat", header=None, na_values="\\N")
    xy = {int(r[0]): (float(r[7]), -float(r[6])) for r in a.itertuples(index=False) if pd.notna(r[6])}
    r = pd.read_csv(D / "openflights" / "routes.dat", header=None, na_values="\\N").dropna(subset=[3, 5])
    m.write("openflights", xy, zip(r[3].astype(int), r[5].astype(int)))


def flywire(min_syn=20):
    """FlyWire の神経細胞（細胞体の位置 x, y を正面から見る）と、シナプス min_syn 個以上のつながり。"""
    a = pd.read_csv(D / "flywire" / "neuron_annotations.tsv", sep="\t", usecols=["root_id", "soma_x", "soma_y"], low_memory=False).dropna()
    xy = {int(k): (float(x), float(y)) for k, x, y in a.itertuples(index=False)}
    c = pd.read_feather(D / "flywire" / "proofread_connections_783.feather")
    g = c.groupby(["pre_pt_root_id", "post_pt_root_id"])["syn_count"].sum()
    g = g[g >= min_syn]
    m.write(f"flywire_{min_syn}", xy, ((int(p), int(q)) for p, q in g.index))


def fa2(name, pairs):
    """位置のないグラフ。最大の連結成分を ForceAtlas2（networkx、seed=0、500 反復）で配置する（make_large.snap と同じ）。"""
    import networkx as nx
    g = nx.Graph(); g.add_edges_from((a, b) for a, b in pairs if a != b)
    g = g.subgraph(max(nx.connected_components(g), key=len)).copy()
    P = nx.forceatlas2_layout(g, max_iter=500, seed=0)
    m.write(name, {k: tuple(v) for k, v in P.items()}, g.edges())


def gml_edges(zf, name):
    """GML の source と target だけを読む（polblogs には重複した辺があり、networkx の読み込みが止まるため）。"""
    import re
    txt = zipfile.ZipFile(zf).read(name).decode("utf-8", "replace")
    return [(int(a), int(b)) for a, b in re.findall(r"source\s+(\d+)\s+target\s+(\d+)", txt)]


def forceatlas():
    fa2("polblogs_fa2", gml_edges(D / "newman" / "polblogs.zip", "polblogs.gml"))
    fa2("email_eu_fa2", (tuple(map(int, l.split())) for l in gzip.open(D / "snap2" / "email-Eu-core.txt.gz", "rt")))
    g = json.load(open(D / "built" / "cora.json"))          # 同じグラフを UMAP と ForceAtlas2 で比べる
    fa2("cora_fa2", ((e["source"], e["target"]) for e in g["edges"]))
    g = json.load(open(D / "built" / "amazon_photo.json"))
    fa2("amazon_photo_fa2", ((e["source"], e["target"]) for e in g["edges"]))


jobs = {"gnnbench2": gnnbench2, "hetero": hetero, "film": film, "twitch2": twitch2, "arxiv_all": arxiv_all,
        "openflights": openflights, "flywire": flywire, "flywire50": lambda: flywire(50), "forceatlas": forceatlas}
if __name__ == "__main__":
    for k in which or jobs:
        try: jobs[k]()
        except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
