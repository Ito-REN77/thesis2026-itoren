"""GPU 版と公式の CUBu の時間を同じ範囲（GPU への転送 → 計算 → CPU への転送）で測る（reports/20）。
カーネルのコンパイル、ファイルの読み書き、CUBu の WSL の起動は含めない。GPU 版は最初の 1 回を捨てる。
GPU をほかのプログラムが使っていないときに動かす。始めと終わりの GPU の使用率も記録する。
    python experiments/explore_tools/bench_gpu.py 5 airlines.json eurosis.json external/brightkite/brightkite_us_1.json
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")


def gpu_use():
    return subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()


from fermat_grid_gpu import PAPER, load_dataset, run_bundling  # noqa: E402
rep, res = int(sys.argv[1]), {"gpu_before": gpu_use(), "data": {}}
print("計測前の GPU:", res["gpu_before"], flush=True)
for f in sys.argv[2:]:
    _, pos, src, tgt = load_dataset(ROOT / f)
    ours = []
    for i in range(rep + 1):
        info = {}
        run_bundling(pos, src, tgt, info=info, verbose=False, **PAPER)
        if i:
            ours.append(info["total_ms"])
    cubu = []
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(rep):
            p = subprocess.run(["python", str(ROOT / "baselines" / "cubu_official.py"), "--dataset", str(ROOT / f), "--out",
                                str(Path(tmp) / "o.json"), "--pR", "0.03", "--iterations", "20", "--image", "1024"],
                               capture_output=True, text=True, cwd=ROOT)
            cubu.append(float(re.search(r"Total time \(GPU\): ([\d.]+)", p.stdout).group(1)))
    res["data"][Path(f).stem] = r = {"nodes": len(pos), "edges": len(src), "grid": info["grid"], "ours_ms": ours, "cubu_ms": cubu}
    print(f"{Path(f).stem}（{r['nodes']} ノード、{r['edges']} エッジ、{r['grid']}² セル）: "
          f"提案手法 GPU 中央値 {np.median(ours):.0f} ms [{min(ours):.0f}–{max(ours):.0f}]、"
          f"CUBu 中央値 {np.median(cubu):.0f} ms [{min(cubu):.0f}–{max(cubu):.0f}]、比 {np.median(ours) / np.median(cubu):.1f}", flush=True)
res["gpu_after"] = gpu_use()
print("計測後の GPU:", res["gpu_after"])
out = ROOT / "results" / "explore_eval" / "gpu" / "bench.json"
json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
