"""GPU 版と公式の CUBu の時間を同じ範囲（GPU への転送 → 計算 → CPU への転送）で測る（reports/20）。
カーネルのコンパイル、ファイルの読み書き、CUBu の WSL の起動は含めない。
どちらも 1 回ごとに新しいプロセスで動かし、交互に測る。GPU 版は、プロセスごとに 1 回捨てて 2 回目を測る
（同じプロセスで続けて何度も走らせると、ドライバが GPU のクロックを下げて時間が約 2 倍になる）。
クロックは、計測の直後の値を記録する。GPU をほかのプログラムが使っていないときに動かす。
    python experiments/explore_tools/bench_gpu.py 5 airlines.json eurosis.json external/brightkite/brightkite_us_1.json
    （--out 名前.json で保存先を変える）
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")


def gpu_state():
    return subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,clocks.sm", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()


def one(f):
    from fermat_grid_gpu import PAPER, load_dataset, run_bundling
    _, pos, src, tgt = load_dataset(ROOT / f)
    for _ in range(2):
        info = {}
        run_bundling(pos, src, tgt, info=info, verbose=False, **PAPER)
    print("RESULT" + json.dumps({"nodes": len(pos), "edges": len(src), "grid": info["grid"], "ms": info["total_ms"],
                                 "clock": gpu_state().split(", ")[-1]}))


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    if p.returncode:
        raise SystemExit(p.stderr[-2000:])
    return p.stdout


if sys.argv[1] == "one":
    one(sys.argv[2])
    sys.exit()
OUT = "bench.json"
if "--out" in sys.argv:
    i = sys.argv.index("--out"); OUT = sys.argv[i + 1]; del sys.argv[i:i + 2]
rep, res = int(sys.argv[1]), {"gpu_before": gpu_state(), "data": {}}
print("計測前の GPU:", res["gpu_before"], flush=True)
for f in sys.argv[2:]:
    ours, cubu, clock = [], [], []
    with tempfile.TemporaryDirectory() as tmp:
        for _ in range(rep):
            r = json.loads(run([sys.executable, __file__, "one", f]).split("RESULT")[1])
            ours.append(r["ms"]); clock.append(r["clock"])
            out = run(["python", str(ROOT / "baselines" / "cubu_official.py"), "--dataset", str(ROOT / f), "--out",
                       str(Path(tmp) / "o.json"), "--pR", "0.03", "--iterations", "20", "--image", "1024"])
            cubu.append(float(re.search(r"Total time \(GPU\): ([\d.]+)", out).group(1)))
    res["data"][Path(f).stem] = {**{k: r[k] for k in ("nodes", "edges", "grid")}, "ours_ms": ours, "cubu_ms": cubu, "ours_clock": clock}
    print(f"{Path(f).stem}（{r['nodes']} ノード、{r['edges']} エッジ、{r['grid']}² セル）: "
          f"提案手法 GPU 中央値 {np.median(ours):.0f} ms [{min(ours):.0f}–{max(ours):.0f}]、"
          f"CUBu 中央値 {np.median(cubu):.0f} ms [{min(cubu):.0f}–{max(cubu):.0f}]、比 {np.median(ours) / np.median(cubu):.1f}、"
          f"直後のクロック {' / '.join(clock)}", flush=True)
res["gpu_after"] = gpu_state()
print("計測後の GPU:", res["gpu_after"])
out = ROOT / "results" / "explore_eval" / "gpu" / OUT
json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
