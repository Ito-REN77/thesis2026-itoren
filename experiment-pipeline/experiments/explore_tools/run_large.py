"""大規模データ（external/datasets/built/）で提案手法の GPU 版か CUBu を走らせ、点列（npy、(エッジ, 100, 2)）と時間を保存する（reports/21）。
パラメータはどちらも論文の値。時間の範囲は bench_gpu.py と同じ（転送 → 計算 → 転送）。
    （CuPy の環境で）python experiments/explore_tools/run_large.py ours migration airtraffic
    （論文の環境で）  python experiments/explore_tools/run_large.py cubu migration airtraffic"""
import contextlib, io, json, re, sys, time, traceback
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "baselines")]
sys.stdout.reconfigure(encoding="utf-8")
method, names = sys.argv[1], sys.argv[2:]
OUT = ROOT / "external" / "datasets" / "out"
LOG = ROOT / "results" / "explore_eval" / "large"
OUT.mkdir(parents=True, exist_ok=True); LOG.mkdir(parents=True, exist_ok=True)
for name in names:
    f = ROOT / "external" / "datasets" / "built" / f"{name}.json"
    try:
        if method == "ours":
            import fermat_grid_gpu as g
            _, pos, src, tgt = g.load_dataset(f)
            info = {}
            P = g.run_bundling(pos, src, tgt, info=info, **g.PAPER)
        else:
            import cubu_official as c
            _, pos, edges = c.load_dataset(f)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                P = np.asarray(c.run(pos, edges, 0.03, 20, 1024, 0.2))
            info = {"total_ms": float(re.search(r"Total time \(GPU\): ([\d.]+)", buf.getvalue()).group(1))}
        info = {k: (v.item() if hasattr(v, "item") else v) for k, v in info.items()}
        np.save(OUT / f"{name}.{method}.npy", P.astype(np.float32))
        json.dump({"nodes": len(pos), "edges": len(P), **info}, open(LOG / f"{name}.{method}.json", "w"), indent=1)
        print(f"{method} {name}: {len(P)} エッジ {info['total_ms'] / 1e3:.2f} 秒 {info}", flush=True)
    except Exception as e:
        traceback.print_exc(limit=3); print(f"{method} {name}: 失敗 {type(e).__name__} {str(e)[:200]}", flush=True)
