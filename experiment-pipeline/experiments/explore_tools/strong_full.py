"""束ねる力（質量 m）を大きくし、長方形をなくして（グリッド全体で）解いた提案手法を試す（reports/23、論文には使わない）。
    （CuPy の環境で）python experiments/explore_tools/strong_full.py run amazon_photo airlines eurosis
    （論文の環境で）  python experiments/explore_tools/strong_full.py eval amazon_photo airlines eurosis
    （論文の環境で）  python experiments/explore_tools/strong_full.py fig amazon_photo
    （論文の環境で）  python experiments/explore_tools/strong_full.py table airlines eurosis amazon_photo ...
    --set 26 は reports/26（選んだデータで m と R を振る）。
    --set 24 を付けると reports/24 の組（届く範囲 R も変える）: python experiments/explore_tools/strong_full.py run --set 24 airlines
データは external/datasets/built/<name>.json、なければ <ROOT>/<name>.json（airlines、eurosis）。"""
import json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "baselines"), str(Path(__file__).resolve().parent)]
sys.stdout.reconfigure(encoding="utf-8")
OUT = ROOT / "external" / "datasets" / "out"
LOG = ROOT / "results" / "explore_eval" / "strong"
# (名前, m / d, R / d, 長方形の余白 / エッジの長さ)。余白 1e6 はグリッド全体と同じ（端で切られる）
SETS = {"23": [("m64_rect", 64.0, 0.2, 1.0), ("m64_full", 64.0, 0.2, 1e6), ("m128_full", 128.0, 0.2, 1e6), ("m256_full", 256.0, 0.2, 1e6)],
        "24": [("m64_rect", 64.0, 0.2, 1.0)] + [(f"m{m}_R{r:g}_full", float(m), r, 1e6) for r in (0.5, 1.0, 2.0) for m in (64, 256, 1024)],
        # reports/26: 伊藤が選んだデータで、長方形のまま m と R を論文の値の前後で振る
        "26": [(f"m{m}_R{r:g}_rect", float(m), r, 1.0) for r in (0.1, 0.2, 0.4) for m in (16, 32, 64, 128)],
        # reports/29: 27・28 で CUBu との差が大きかったデータで、26 で良かった向き（m を下げ R を上げる）の先まで振る
        "29": [(f"m{m}_R{r:g}_rect", float(m), r, 1.0) for r in (0.2, 0.4, 0.8) for m in (4, 8, 16, 32, 64)],
        # reports/29 の 2 回目: 1 回目で最も良かった m4_R0.8 が端だったので、さらに先まで
        "29b": [(f"m{m:g}_R{r:g}_rect", float(m), r, 1.0) for r in (0.8, 1.6, 3.2) for m in (0.5, 1, 2, 4)],
        # reports/29 の 3 回目: 選んだ m1_R1.6 を 27・28 の全データと airlines で論文の値と比べる
        "29c": [("m1_R1.6_rect", 1.0, 1.6, 1.0)],
        # reports/30: 傾向に合うデータで、論文の値と 29 で選んだ値を比べる
        "30": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m1_R1.6_rect", 1.0, 1.6, 1.0)],
        "31": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m1_R1.6_rect", 1.0, 1.6, 1.0)],           # reports/31: 30 と同じ比べ方
        "32": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m1_R1.6_rect", 1.0, 1.6, 1.0)],           # reports/32: 30 と同じ比べ方
        "33": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m1_R1.6_rect", 1.0, 1.6, 1.0)],           # reports/33: 合成データで 30 と同じ比べ方
        # reports/34: 33 で最も良かった合成データで m と R を振る（見た目を良くするため）
        "34": [(f"m{m:g}_R{r:g}_rect", float(m), r, 1.0) for m in (1, 4, 16, 64, 256) for r in (0.1, 0.2, 0.4, 0.8, 1.6)],
        # reports/35: 同じデータで n に上限（5 番目の値）をつける
        "35": [(f"m{m:g}_R{r:g}_cap{c:g}", float(m), r, 1.0, c) for m, r in ((64, 0.2), (16, 0.2), (4, 0.4)) for c in (1.5, 2, 3, 5, 10, 30)],
        # reports/36: すべての評価で CUBu に勝てるデータを探す。曲がりを小さくする向き（m が小さい）と、n の上限 2
        "36": [(f"m{m:g}_R{r:g}_rect", float(m), r, 1.0) for m in (0.5, 1, 2, 4) for r in (0.4, 0.8, 1.6)]
              + [(f"m{m:g}_R{r:g}_cap2", float(m), r, 1.0, 2.0) for m, r in ((1, 0.8), (2, 0.8), (4, 0.8), (1, 1.6))],
        # reports/36 の 2 回目: 上限をつけると Ink と長さの釣り合いが良くなったので、上限をつけたまま m を上げる
        "36b": [(f"m{m:g}_R{r:g}_cap{c:g}", float(m), r, 1.0, float(c)) for m in (4, 8, 16, 32) for r in (0.4, 0.8) for c in (2, 3)],
        # reports/37: エッジのないノードの壁があるデータ。論文の値と、その前後
        "37": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m16_R0.2_rect", 16.0, 0.2, 1.0), ("m64_R0.4_rect", 64.0, 0.4, 1.0),
               ("m16_R0.8_rect", 16.0, 0.8, 1.0), ("m64_R0.2_cap3", 64.0, 0.2, 1.0, 3.0)],
        # reports/38: ノードはすべて置き、エッジは一部だけを描く実データ。論文の値と、37 で良かった向き
        "38": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m64_R0.4_rect", 64.0, 0.4, 1.0), ("m16_R0.8_rect", 16.0, 0.8, 1.0)],
        # reports/42: 新しく入手したまばらでハブのあるグラフ。論文の値と、36 で全評価に勝った上限つきの組
        "42": [("m64_R0.2_rect", 64.0, 0.2, 1.0), ("m32_R0.4_cap3", 32.0, 0.4, 1.0, 3.0)],
        # reports/43: Netzschleuder から新しく取った 300 個。論文の値だけ
        "43": [("m64_R0.2_rect", 64.0, 0.2, 1.0)],
        "44": [("m64_R0.2_rect", 64.0, 0.2, 1.0)],                                             # reports/44: 43 と同じ
        "45": [("m64_R0.2_rect", 64.0, 0.2, 1.0)],
        "46": [("m64_R0.2_rect", 64.0, 0.2, 1.0)],
        "eb": [("m64_R0.2_rect", 64.0, 0.2, 1.0)]}                                             # reports/45: これまでの束ねの論文のデータ                                             # reports/44 の 4 回目                                             # reports/44 の 3 回目（SuiteSparse）
SET = "23"
if "--set" in sys.argv:
    i = sys.argv.index("--set"); SET = sys.argv[i + 1]; del sys.argv[i:i + 2]
VARIANTS = SETS[SET]
TAG = "" if SET == "23" else f".s{SET}"          # 23 のファイル名はそのまま


def path(name):
    f = ROOT / "external" / "datasets" / "built" / f"{name}.json"
    return f if f.exists() else ROOT / f"{name}.json"


def run(names):
    import fermat_grid_gpu as g
    OUT.mkdir(parents=True, exist_ok=True); LOG.mkdir(parents=True, exist_ok=True)
    for name in names:
        _, pos, src, tgt = g.load_dataset(path(name))
        for v, rg, R, margin, *cap in VARIANTS:
            if (OUT / f"{name}.{v}.npy").exists() and (LOG / f"{name}.{v}.json").exists():
                continue                      # 止まった後に続きから走らせるとき、済んだものは飛ばす
            info = {}
            P = g.run_bundling(pos, src, tgt, info=info, verbose=False, **{**g.PAPER, "rg_rel": rg, "screen_rel": R, "margin_rel": margin},
                               **({"n_cap": cap[0]} if cap else {}))
            np.save(OUT / f"{name}.{v}.npy", P.astype(np.float32))
            info = {k: (x.item() if hasattr(x, "item") else x) for k, x in info.items()}
            json.dump({"rg_rel": rg, "screen_rel": R, "margin_rel": margin, **({"n_cap": cap[0]} if cap else {}), **info}, open(LOG / f"{name}.{v}.json", "w"), indent=1)
            print(f"{name} {v}: {info['total_ms'] / 1e3:.1f} 秒", flush=True)
        if not (OUT / f"{name}.cubu.npy").exists():
            import cubu_official as c
            import contextlib, io
            _, pos2, edges = c.load_dataset(path(name))
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    np.save(OUT / f"{name}.cubu.npy", np.asarray(c.run(pos2, edges, 0.03, 20, 1024, 0.2), np.float32))
            except Exception as e:            # noqa: BLE001  CUBu が失敗したデータは記録して先へ進む（reports/43）
                with open(LOG / "cubu_failed.txt", "a", encoding="utf-8") as f:
                    f.write(f"{name}\t{type(e).__name__}: {e}\n")
                print(f"{name} CUBu 失敗: {type(e).__name__}", flush=True)


def evaluate(names):
    from eval_large import evaluate as ev_all, show
    from fermat_grid_eb import load_dataset
    for name in names:
        t = time.time()
        _, pos, src, tgt = load_dataset(path(name))
        cur = {v: np.load(OUT / f"{name}.{v}.npy").astype(float) for v, *_ in VARIANTS}
        cur["cubu"] = np.load(OUT / f"{name}.cubu.npy").astype(float)
        r, _ = ev_all(pos, src, tgt, cur)
        show(name, r, len(src), len(pos))
        json.dump(r, open(LOG / f"{name}{TAG}.eval.json", "w"), indent=1)
        print(f"  ({time.time() - t:.0f} 秒)", flush=True)


def fig(names):
    import matplotlib
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from fermat_grid_eb import load_dataset
    for name in names:
        _, pos, s, t = load_dataset(path(name))
        panels = [("Straight", np.stack([pos[s], pos[t]], 1))]
        panels += [(f"Ours m={rg:g}d R={R:g}d " + ("rect" if margin < 10 else "full"), np.load(OUT / f"{name}.{v}.npy")) for v, rg, R, margin, *_ in VARIANTS]
        panels += [("CUBu", np.load(OUT / f"{name}.cubu.npy"))]
        allp = np.concatenate([L.reshape(-1, 2) for _, L in panels])      # 曲線がノードの外に出ても切らない
        lo, hi = allp.min(0), allp.max(0); w, h = hi - lo
        alpha = float(np.clip(1500 / len(s), .02, .3))
        nr = 2 if len(panels) <= 6 else 3; nc = -(-len(panels) // nr)
        fig_, ax = plt.subplots(nr, nc, figsize=(6 * nc, 6 * nr * h / w + .6))
        for x in ax.ravel()[len(panels):]:
            x.axis("off")
        for x, (k, L) in zip(ax.ravel(), panels):
            x.add_collection(LineCollection(L, colors="#1f4e8c", linewidths=.3, alpha=alpha))
            x.scatter(*pos.T, s=min(1.5, 3000 / len(pos)), c="k", linewidths=0, zorder=3)
            x.set_title(k); x.set_xlim(lo[0] - .03 * w, hi[0] + .03 * w); x.set_ylim(hi[1] + .03 * h, lo[1] - .03 * h)
            x.set_aspect("equal"); x.axis("off")
        fig_.tight_layout(pad=.3); fig_.savefig(ROOT / "reports" / "figures" / f"{SET}_{name}.png", dpi=120); plt.close(fig_)


def table(names):
    o = [f"# {SET} の表（experiments/explore_tools/strong_full.py table{'' if SET == '23' else ' --set ' + SET} が作る）", "",
         "VCC はエッジ 1 本あたりの平均、比は直線に対するもの。膨らみは同じ長さだけ外へ膨らませた線の VCC。時間は提案手法の GPU 版（1 回だけの値）。", "",
         "| データ | 描画 | VCC（比） | 膨らみ | Ink | 長さ | 凸包の外 | 時間（秒） |", "|---|---|--:|--:|--:|--:|--:|--:|"]
    for name in names:
        r = json.load(open(LOG / f"{name}{TAG}.eval.json"))
        o.append(f"| {name} | 直線 | {r['straight']['vcc']:.3f} | | | | | |")
        for v in [v for v, *_ in VARIANTS] + ["cubu"]:
            e = r[v]
            t = f"{json.load(open(LOG / f'{name}.{v}.json'))['total_ms'] / 1e3:.1f}" if v != "cubu" else ""
            o.append(f"| | {v} | {e['vcc']:.3f}（{e['ratio']:.3f}） | {e['bulge_vcc']:.3f} | {e['ink_reduction']:.1%} | {e['distortion']:.3f} | {e['outside']:.1%} | {t} |")
    (ROOT / "reports" / ("23_strong_full_tables.md" if SET == "23" else {"24": "24_strong_range_tables.md", "26": "26_picked_params_tables.md", "29": "29_best_tuning_tables.md", "29b": "29_best_tuning_tables_b.md", "29c": "29_best_tuning_tables_c.md", "30": "30_new_data_tables.md", "31": "31_more_data_tables.md", "32": "32_lbsn_tables.md", "33": "33_synth_tables.md", "34": "34_synth_param_tables.md", "35": "35_field_cap_tables.md", "36": "36_win_all_tables.md", "36b": "36_win_all_tables_b.md", "37": "37_walls_tables.md", "38": "38_context_tables.md", "42": "42_internet_tables.md", "43": "43_nz300_tables.md", "44": "44_nz_sparse_tables.md", "45": "44_ss_sparse_tables.md", "46": "44_nz_sparse2_tables.md", "eb": "45_eb_bench_tables.md"}[SET])).write_text("\n".join(o) + "\n", encoding="utf-8")


if __name__ == "__main__":
    {"run": run, "eval": evaluate, "fig": fig, "table": table}[sys.argv[1]](sys.argv[2:])
