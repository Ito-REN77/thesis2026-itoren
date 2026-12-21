"""GPU 版（fermat_grid_gpu.py）の点列を、論文の run（CPU 版）と比べる（reports/20）。CuPy を入れた環境で動かす。
    python experiments/explore_tools/compare_gpu.py
"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from fermat_grid_gpu import PAPER, load_dataset, run_bundling, save_result  # noqa: E402

RUN = {"airlines": "airlines-fermat-06bc2ee7f0", "eurosis": "eurosis-fermat-2792d74cd5"}
out = ROOT / "results" / "explore_eval" / "gpu"
for ds, run in RUN.items():
    _, pos, src, tgt = load_dataset(ROOT / f"{ds}.json")
    for _ in range(3):
        info = {}
        new = run_bundling(pos, src, tgt, info=info, **PAPER)
    save_result(new, out / f"{ds}_edges.json")
    old = np.array(json.load(open(ROOT / "results" / "runs" / run / "edges.json")))
    dev = np.linalg.norm(new - old, axis=2).max(1) / info["d"]        # エッジごとの最大のずれ（d の何倍か）
    length = lambda P: np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1)
    print(f"[{ds}] 最大のずれ/d: 中央値 {np.median(dev):.4f}, 90% {np.quantile(dev, .9):.4f}, 99% {np.quantile(dev, .99):.3f}, "
          f"最大 {dev.max():.2f}; 0.25d（1 セル）を超えるエッジ {100 * (dev > .25).mean():.2f}%, 1d 超 {100 * (dev > 1).mean():.2f}%; "
          f"総曲線長の比 {length(new).sum() / length(old).sum():.6f}; 未収束タイル {info['unconverged']}")
