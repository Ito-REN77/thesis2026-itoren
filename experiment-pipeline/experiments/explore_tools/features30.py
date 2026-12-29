"""reports/30: データの形の特徴量と、提案手法の結果（27・28・29 の評価）の関係を調べる。
    python experiments/explore_tools/features30.py <データ名…>      # results/explore_eval/features30.json と表を書く
特徴量（d はノードの最近傍距離の中央値）:
  mid_med   直線のエッジの中点から最も近いノードまでの距離の中央値 / d
  mid_far   その距離が 3d を超えるエッジの割合（何もない場所を横切るエッジ）
  len_med   エッジの長さの中央値 / d
  len_p90   エッジの長さの 90 パーセンタイル / d
  deg       平均次数
  fill      凸包の面積 / (ノード数 × d²)（ノードの散らばり方。大きいほど空いた場所が多い）"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull, cKDTree
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "external" / "datasets" / "built"
E = ROOT / "results" / "explore_eval"
sys.path.insert(0, str(ROOT))
from fermat_grid_eb import load_dataset  # noqa: E402


def features(path):
    _, P, src, tgt = load_dataset(path)
    P = np.asarray(P, float); e = np.stack([src, tgt], 1)
    t = cKDTree(P)
    nn = t.query(P, k=2)[0][:, 1]
    d = np.median(nn[nn > 0])
    L = np.hypot(*(P[e[:, 0]] - P[e[:, 1]]).T) / d
    mid = t.query((P[e[:, 0]] + P[e[:, 1]]) / 2)[0] / d
    return dict(N=len(P), E=len(e), mid_med=float(np.median(mid)), mid_far=float((mid > 3).mean()), len_med=float(np.median(L)),
                len_p90=float(np.percentile(L, 90)), deg=2 * len(e) / len(P), fill=float(ConvexHull(P).volume / (len(P) * d * d)))


def result(n):
    """論文の値と m1_R1.6 の、直線に対する VCC の比、CUBu に対する比、凸包の外。
    30 で足したデータは strong/<name>.s30.eval.json、それ以外は 29 の評価から読む。"""
    f30 = [E / "strong" / f"{n}.s{t}.eval.json" for t in ("30", "31", "32", "33") if (E / "strong" / f"{n}.s{t}.eval.json").exists()]
    if f30:
        r = json.load(open(f30[0])); p = r["m64_R0.2_rect"]
    else:
        r = json.load(open(E / "strong" / f"{n}.s29c.eval.json"))
        p = json.load(open(E / "strong" / "airlines.eval.json"))["m64_rect"] if n == "airlines" else json.load(open(E / "large" / f"{n}.eval.json"))["ours"]
    s, c, v = r["straight"]["vcc"], r["cubu"]["vcc"], r["m1_R1.6_rect"]
    return dict(paper_str=p["vcc"] / s, paper_cubu=p["vcc"] / c, new_str=v["vcc"] / s, new_out=v["outside"], new_ink=v["ink_reduction"])


if __name__ == "__main__":
    NEW = "--new" in sys.argv            # 30 で足したデータ。相関は取らず、29 の 104 個から作った目安と並べる
    TAG = "30"                           # --tag 31 で reports/31_new_data_features.md に書く
    if "--tag" in sys.argv:
        i = sys.argv.index("--tag"); TAG = sys.argv[i + 1]; del sys.argv[i:i + 2]
    names = [a for a in sys.argv[1:] if a != "--new"]
    if NEW:
        rows = {n: {**features(B / f"{n}.json"), **result(n)} for n in names}
        F = ["mid_med", "mid_far", "len_med", "len_p90", "deg", "fill"]; R = ["paper_cubu", "paper_str", "new_str", "new_out", "new_ink"]
        o = [f"# {TAG} で足したデータの特徴量と結果（experiments/explore_tools/features30.py --new --tag {TAG} が作る）", "",
             "paper は論文の値（m = 64d, R = 0.2d）、new は m = 1d, R = 1.6d。比はそれぞれ CUBu・直線に対するもの。", ""]
        import statistics as st
        old = [r["paper_cubu"] for r in json.load(open(E / "features30.json")).values()]       # 29 までの 104 個
        pc = [r["paper_cubu"] for r in rows.values()]
        o += [f"- paper_cubu の中央値: 29 までの {len(old)} 個 {st.median(old):.3f}、{TAG} の {len(pc)} 個 {st.median(pc):.3f}",
              f"- paper_cubu が 1 未満（論文の値で CUBu より VCC が低い）: {TAG} の {sum(x < 1 for x in pc)} / {len(pc)} 個（最大 {max(pc):.3f}）",
              f"- new_str が paper_str より低い: {sum(r['new_str'] < r['paper_str'] for r in rows.values())} / {len(pc)} 個",
              f"- new_out が 3% を超える: {sum(r['new_out'] > .03 for r in rows.values())} / {len(pc)} 個", "",
              "| データ | N | E | " + " | ".join(F) + " | " + " | ".join(R) + " |", "|---|--:|--:|" + "--:|" * (len(F) + len(R))]
        for n, r in sorted(rows.items(), key=lambda kv: kv[1]["paper_cubu"]):
            o.append(f"| {n} | {r['N']} | {r['E']} | " + " | ".join(f"{r[k]:.2f}" for k in F) + " | " + " | ".join(f"{r[k]:.3f}" for k in R) + " |")
        (ROOT / "reports" / f"{TAG}_new_data_features.md").write_text("\n".join(o) + "\n", encoding="utf-8")
        print("\n".join(o)); sys.exit()
    rows = {}
    for n in names:
        f = B / f"{n}.json"
        rows[n] = {**features(f if f.exists() else ROOT / f"{n}.json"), **result(n)}
    json.dump(rows, open(E / "features30.json", "w"), indent=1)
    F = ["mid_med", "mid_far", "len_med", "len_p90", "deg", "fill"]
    R = ["paper_cubu", "new_str", "new_out"]
    from scipy.stats import spearmanr
    o = ["# 30 の特徴量と結果の相関（experiments/explore_tools/features30.py が作る）", "",
         f"データ {len(rows)} 個。Spearman の順位相関。paper_cubu は論文の値の VCC / CUBu の VCC、new_str は m1_R1.6 の VCC / 直線、new_out は m1_R1.6 の凸包の外の割合。", "",
         "| 特徴量 | " + " | ".join(R) + " |", "|---|" + "--:|" * len(R)]
    for k in F:
        o.append(f"| {k} | " + " | ".join(f"{spearmanr([r[k] for r in rows.values()], [r[x] for r in rows.values()])[0]:+.2f}" for x in R) + " |")
    o += ["", "| データ | N | E | " + " | ".join(F) + " | " + " | ".join(R) + " |", "|---|--:|--:|" + "--:|" * (len(F) + len(R))]
    for n, r in sorted(rows.items(), key=lambda kv: kv[1]["paper_cubu"]):
        o.append(f"| {n} | {r['N']} | {r['E']} | " + " | ".join(f"{r[k]:.2f}" for k in F) + " | " + " | ".join(f"{r[k]:.3f}" for k in R) + " |")
    (ROOT / "reports" / "30_features_tables.md").write_text("\n".join(o) + "\n", encoding="utf-8")
    print("\n".join(o[:14]))
