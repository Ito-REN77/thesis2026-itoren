"""データの候補を番号つきで並べた一覧の図（reports/25）。1 つの枠に 直線 / 提案手法（GPU 版、論文の設定）/ CUBu。
並びは種類が固まらないよう乱数（seed 0）で混ぜる。番号は全候補を混ぜた順で固定（まだ走っていないデータは飛ばし、後で同じ番号で足す）。
    python experiments/explore_tools/gallery.py
    python experiments/explore_tools/gallery.py 27 name1 name2 ...     # 別の組（図と対応表の頭が 27 になる）
"""
import json, sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from fermat_grid_eb import load_dataset  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
OLD21 = ["migration", "airtraffic", "amazon200k", "panama", "gowalla_us_0.5", "gowalla_us_0.25", "gowalla_europe_0.5", "gowalla_europe_0.25",
         "census_migration_100", "census_migration_10", "census_migration_1", "citibike_30", "citibike_10", "citibike_3",
         "capitalbike_10", "capitalbike_3", "facebook_combined", "wiki-Vote", "ca-HepPh"]
OLD22 = ["amazon_photo", "amazon_photo_full", "amazon_computers", "coauthor_cs", "coauthor_physics", "cora", "citeseer", "pubmed", "wikics",
         "arxiv_2018", "github", "lastfm_asia", "deezer_europe", "twitch_DE", "twitch_ENGB", "twitch_FR", "twitch_ES", "chameleon", "squirrel", "crocodile"]
NEW25 = ["cora_full", "amazon_ratings", "questions", "film", "twitch_PTBR", "twitch_RU", "arxiv_all",
         "openflights", "flywire_20", "flywire_50", "polblogs_fa2", "email_eu_fa2", "cora_fa2", "amazon_photo_fa2"]
O = ROOT / "external" / "datasets" / "out"
PER_SHEET, COLS = 8, 2


def density(L, lo, hi, bins):
    """曲線の点を 2 次元のヒストグラムに積む（点はエッジの長さで重みづけ、つまり曲線の長さに比例した濃さ）。"""
    L = np.asarray(L, np.float32)
    if L.shape[1] > 2:
        L = L[:, ::4]
    else:                                   # 直線は 25 点に分ける
        u = np.linspace(0, 1, 25, dtype=np.float32)[None, :, None]
        L = L[:, :1] * (1 - u) + L[:, 1:] * u
    seg = np.linalg.norm(np.diff(L, axis=1), axis=2).sum(1) / L.shape[1]
    H, _, _ = np.histogram2d(L[..., 0].ravel(), L[..., 1].ravel(), bins=bins, range=[[lo[0], hi[0]], [lo[1], hi[1]]],
                             weights=np.repeat(seg, L.shape[1]))
    return H.T


def tile(axs, name, no):
    _, pos, s, t = load_dataset(ROOT / f"external/datasets/built/{name}.json")
    panels = [np.stack([pos[s], pos[t]], 1)] + [np.load(O / f"{name}.{m}.npy", mmap_mode="r") for m in ("ours", "cubu")]
    lo, hi = np.percentile(pos, .5, axis=0), np.percentile(pos, 99.5, axis=0)   # 離れた少数のノードで縮まないよう、ノードの 99% が入る範囲を描く
    w, h = np.maximum(hi - lo, 1e-9); lo, hi = lo - .03 * np.array([w, h]), hi + .03 * np.array([w, h])
    bins = (300, max(30, int(300 * h / w))) if w >= h else (max(30, int(300 * w / h)), 300)
    Hs = [np.log1p(density(L, lo, hi, bins)) for L in panels]
    vmax = max(np.percentile(H[H > 0], 99.5) for H in Hs if (H > 0).any())
    for x, H, k in zip(axs, Hs, ("Straight", "Ours", "CUBu")):
        origin = "lower" if name == "airtraffic" else "upper"
        x.imshow(H if origin == "lower" else H, origin=origin if name == "airtraffic" else "lower", cmap="Blues", vmin=0, vmax=vmax,
                 extent=[lo[0], hi[0], lo[1], hi[1]], interpolation="nearest")
        if name != "airtraffic":
            x.invert_yaxis()                # y は下向き
        x.set_aspect("equal"); x.axis("off"); x.set_title(k, fontsize=9, pad=2)
    axs[0].text(0, 1.12, f"#{no}  {len(s):,} edges", transform=axs[0].transAxes, fontsize=11, fontweight="bold", va="bottom")


if __name__ == "__main__":
    TAG = sys.argv[1] if len(sys.argv) > 2 else "25"
    alln = sys.argv[2:] if len(sys.argv) > 2 else OLD21 + OLD22 + NEW25
    alln = [alln[i] for i in np.random.default_rng(0).permutation(len(alln))]      # 番号はまだ走っていないデータも含めて固定する
    num = {n: i + 1 for i, n in enumerate(alln)}
    names = [n for n in alln if all((O / f"{n}.{m}.npy").exists() for m in ("ours", "cubu"))]
    key = []
    for p in range(0, len(names), PER_SHEET):
        chunk = names[p:p + PER_SHEET]
        rows = -(-len(chunk) // COLS)
        fig = plt.figure(figsize=(COLS * 12, rows * 4.6))
        gs = fig.add_gridspec(rows, COLS * 3, wspace=.03, hspace=.3)
        for i, n in enumerate(chunk):
            r, c = divmod(i, COLS)
            no = num[n]
            tile([fig.add_subplot(gs[r, 3 * c + j]) for j in range(3)], n, no)
            key.append((no, n, "21" if n in OLD21 else "22" if n in OLD22 else f"{TAG}（新）"))
            print(no, n, flush=True)
        fig.savefig(ROOT / "reports" / "figures" / f"{TAG}_gallery_{p // PER_SHEET + 1}.png", dpi=90, bbox_inches="tight")
        plt.close(fig)
    (ROOT / "reports" / f"{TAG}_gallery_key.md").write_text(
        f"# {TAG} の一覧の番号とデータ（gallery.py が作る）\n\n図では名前を伏せた。選んでもらった後に照らし合わせる。\n\n| 番号 | データ | 出どころ |\n|--:|---|---|\n"
        + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in key) + "\n", encoding="utf-8")
