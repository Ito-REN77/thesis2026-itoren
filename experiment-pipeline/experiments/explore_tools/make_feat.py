"""特徴量を UMAP で 2 次元に置いたグラフを作る（reports/22）。ノードの位置は特徴量だけで決まり、エッジは見ない。
特徴量を TruncatedSVD で 64 次元にし（128 次元以下の密な特徴量はそのまま）、UMAP（n_neighbors 15、min_dist 0.1、cosine、random_state 1）で 2 次元にする。y は反転する。
元データは external/datasets/ の下に置く（再配布しない。入手先は reports/22）。
    python experiments/explore_tools/make_feat.py            # すべて
    python experiments/explore_tools/make_feat.py cora pubmed
"""
import json, sys, time
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
from sklearn.decomposition import TruncatedSVD
import umap
sys.path.insert(0, str(Path(__file__).resolve().parent)); which = sys.argv[1:]; sys.argv = sys.argv[:1]
import make_large as m
D = m.D

def layout(name, X, pairs, labels=None, dense=False):
    t = time.time()
    Y = X if dense and X.shape[1] <= 128 else TruncatedSVD(64, random_state=1).fit_transform(X)
    P = umap.UMAP(n_neighbors=15, min_dist=0.1, metric="cosine", random_state=1).fit_transform(Y)
    if labels is not None:
        np.save(D / "built" / f"{name}_labels.npy", np.asarray(labels))
    m.write(name, {i: (float(x), float(-y)) for i, (x, y) in enumerate(P)}, pairs, keep_all=True)
    print(f"  {name}: {time.time() - t:.0f} s", flush=True)


def sparse_rows(rows, ncol=None):
    r = [i for i, f in enumerate(rows) for _ in f]; c = [j for f in rows for j in f]
    return sp.csr_matrix((np.ones(len(c)), (r, c)), shape=(len(rows), ncol or max(c) + 1))


def linqs(name):
    rows = [l.rstrip("\n").split("\t") for l in open(D / "linqs" / name / f"{name}.content", encoding="utf-8")]
    idx = {r[0]: i for i, r in enumerate(rows)}
    X = sp.csr_matrix(np.array([r[1:-1] for r in rows], float))
    pairs = [(idx[a], idx[b]) for a, b in (l.split() for l in open(D / "linqs" / name / f"{name}.cites")) if a in idx and b in idx]
    layout(name, X, pairs, [r[-1] for r in rows])


def pubmed():
    d = D / "linqs" / "Pubmed-Diabetes" / "data"
    lines = open(d / "Pubmed-Diabetes.NODE.paper.tab").read().splitlines()[2:]
    vocab, rows, ids, lab = {}, [], {}, []
    for l in lines:
        f = l.split("\t"); ids[f[0]] = len(ids); lab.append(f[1].split("=")[1])
        rows.append({vocab.setdefault(k, len(vocab)): float(v) for k, v in (x.split("=") for x in f[2:] if x.startswith("w-"))})
    r = [i for i, w in enumerate(rows) for _ in w]; c = [j for w in rows for j in w]; v = [x for w in rows for x in w.values()]
    X = sp.csr_matrix((v, (r, c)), shape=(len(rows), len(vocab)))
    pairs = []
    for l in open(d / "Pubmed-Diabetes.DIRECTED.cites.tab").read().splitlines()[2:]:
        f = l.split("\t"); a, b = f[1].split(":")[1], f[3].split(":")[1]
        if a in ids and b in ids: pairs.append((ids[a], ids[b]))
    layout("pubmed", X, pairs, lab)


def wikics():
    g = json.load(open(D / "wikics" / "data.json"))
    X = np.array(g["features"], float)
    layout("wikics", X, [(i, j) for i, nb in enumerate(g["links"]) for j in nb], g["labels"])


def musae(name, edges, feats, target):
    F = json.load(open(feats))
    n = max(map(int, F)) + 1
    X = sparse_rows([sorted(set(F.get(str(i), []))) for i in range(n)])
    E = pd.read_csv(edges)
    T = pd.read_csv(target)
    layout(name, X, zip(E.iloc[:, 0].tolist(), E.iloc[:, 1].tolist()), None)


def arxiv():
    d = D / "arxiv" / "arxiv" / "raw"
    year = pd.read_csv(d / "node_year.csv.gz", header=None)[0].to_numpy()
    E = pd.read_csv(d / "edge.csv.gz", header=None).to_numpy()
    for y0 in (2018, 2019, 2020):
        keep = year >= y0
        Ek = E[keep[E[:, 0]] & keep[E[:, 1]]]
        print(f"  arxiv >= {y0}: ノード {keep.sum()}, エッジ {len(Ek)}", flush=True)
        if len(Ek) <= 300000: break
    ids = np.flatnonzero(keep); new = -np.ones(len(year), int); new[ids] = np.arange(len(ids))
    X = pd.read_csv(d / "node-feat.csv.gz", header=None).to_numpy()[ids]
    lab = pd.read_csv(d / "node-label.csv.gz", header=None)[0].to_numpy()[ids]
    layout(f"arxiv_{y0}", X, zip(new[Ek[:, 0]].tolist(), new[Ek[:, 1]].tolist()), lab, dense=True)


def amazon_photo():
    """伊藤から受け取った JSON（UMAP の座標つき）をそのまま使う。"""
    g = json.load(open(D / "amazon_photo" / "amazon_photo.json", encoding="utf-8"))
    print(len(g["nodes"]), len(g["links"]), Counter(v["cluster"] for v in g["nodes"]).most_common())
    m.write("amazon_photo", {v["id"]: (v["x"], -v["y"]) for v in g["nodes"]},
            ((e["source"], e["target"]) for e in g["links"]), keep_all=True)


def gnnbench(f, n):
    """Shchur ら の gnn-benchmark の npz。"""
    z = np.load(D / "gnnbench" / f"{f}.npz", allow_pickle=False)
    A = sp.csr_matrix((z["adj_data"], z["adj_indices"], z["adj_indptr"]), shape=z["adj_shape"])
    X = sp.csr_matrix((z["attr_data"], z["attr_indices"], z["attr_indptr"]), shape=z["attr_shape"])
    A = sp.triu(A + A.T, 1).tocoo()
    layout(n, X, zip(A.row.tolist(), A.col.tolist()), z["labels"])


M = D / "musae"
jobs = {"amazon_photo": amazon_photo,
        "cora": lambda: linqs("cora"), "citeseer": lambda: linqs("citeseer"), "pubmed": pubmed, "wikics": wikics, "arxiv": arxiv,
        "github": lambda: musae("github", M / "git_web_ml/musae_git_edges.csv", M / "git_web_ml/musae_git_features.json", M / "git_web_ml/musae_git_target.csv"),
        "lastfm_asia": lambda: musae("lastfm_asia", M / "lasftm_asia/lastfm_asia_edges.csv", M / "lasftm_asia/lastfm_asia_features.json", M / "lasftm_asia/lastfm_asia_target.csv"),
        "deezer_europe": lambda: musae("deezer_europe", M / "deezer_europe/deezer_europe_edges.csv", M / "deezer_europe/deezer_europe_features.json", M / "deezer_europe/deezer_europe_target.csv")}
for c in ("DE", "ENGB", "FR", "ES"):
    f = M / "twitch" / c / (f"musae_{c}.json" if c == "DE" else f"musae_{c}_features.json")
    jobs[f"twitch_{c}"] = (lambda c=c, f=f: musae(f"twitch_{c}", M / "twitch" / c / f"musae_{c}_edges.csv", f, M / "twitch" / c / f"musae_{c}_target.csv"))
for w in ("chameleon", "squirrel", "crocodile"):
    jobs[w] = (lambda w=w: musae(w, M / "wikipedia" / w / f"musae_{w}_edges.csv", M / "wikipedia" / w / f"musae_{w}_features.json", M / "wikipedia" / w / f"musae_{w}_target.csv"))
for f, n in {"amazon_electronics_photo": "amazon_photo_full", "amazon_electronics_computers": "amazon_computers",
             "ms_academic_cs": "coauthor_cs", "ms_academic_phy": "coauthor_physics"}.items():
    jobs[n] = (lambda f=f, n=n: gnnbench(f, n))
if __name__ == "__main__":
  for k in which or jobs:
    try: jobs[k]()
    except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
