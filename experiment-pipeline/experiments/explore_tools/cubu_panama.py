"""panama と coauthor_physics（reports/22）では、CUBu の出力の一部のエッジ（数本）が空になり cubu_official.py が止まる。
空のエッジを直線とみなして、run_large.py と同じ形で保存する（reports/21、22）。論文用のラッパーは変えない（exp_id が変わるため）。"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "baselines"))
sys.stdout.reconfigure(encoding="utf-8")
import cubu_official as c  # noqa: E402
name = sys.argv[1] if len(sys.argv) > 1 else "panama"     # python cubu_panama.py coauthor_physics
_, pos, E = c.load_dataset(ROOT / f"external/datasets/built/{name}.json")
E = np.array(E); A, B = pos[E[:, 0]], pos[E[:, 1]]
d = ROOT / f"external/datasets/cubu_{name}"; d.mkdir(exist_ok=True)
with open(d / "in.trl", "w") as f:
    f.writelines(f"{i}: {a[0]:.6f} {a[1]:.6f} {b[0]:.6f} {b[1]:.6f}\n" for i, (a, b) in enumerate(zip(A, B)))
w = c.wsl_path(d)
r = subprocess.run(["wsl", "-d", c.WSL_DISTRO, "-e", "bash", "-c",
                    f"cd '{c.wsl_path(c.BIN)}' && LD_LIBRARY_PATH=$PWD/lib:/usr/lib/wsl/lib ./cubu_batch -f '{w}/in.trl' "
                    f"-o '{w}/out.trl' -i 1024 -h 30.72 -niter 20 -max_displacement 0.2"], capture_output=True, text=True, check=True)
ms = float(re.search(r"Total time \(GPU\): ([\d.]+)", r.stdout).group(1))
allp = np.concatenate([A, B]); lo = allp.min(0); rng = allp.max(0) - lo      # cubu_official.run と同じ逆変換
scale = .9 * 1024 / rng.max(); trans = (1024 - scale * rng) / 2
P, empty, two = np.empty((len(E), 100, 2), np.float32), 0, 0
for i, line in enumerate(open(d / "out.trl")):
    q = np.array(line.partition(":")[2].split(), float).reshape(-1, 2)
    empty += len(q) == 0; two += len(q) <= 2
    q = (q - trans) / scale + lo if len(q) > 1 else np.stack([A[i], B[i]])
    q[0], q[-1] = A[i], B[i]
    P[i] = c.resample(q)
np.save(ROOT / f"external/datasets/out/{name}.cubu.npy", P)
json.dump({"nodes": len(pos), "edges": len(E), "total_ms": ms, "empty": int(empty), "two_points": int(two)},
          open(ROOT / f"results/explore_eval/large/{name}.cubu.json", "w"), indent=1)
print(f"CUBu {name}: {ms:.0f} ms、空の出力 {empty} 本、2 点以下（直線のまま）{two / len(E):.1%}")
