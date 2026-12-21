"""どのデータで提案手法の VCC が直線より低くなるか（reports/21）。直線の通過数でエッジを分け、VCC の比を出す。"""
import json, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
L = Path(__file__).resolve().parents[2] / "results" / "explore_eval" / "large"
B = [(0, 2), (3, 5), (6, 10), (11, 20), (21, 40), (41, 10**9)]
name = lambda a, b: f"{a}–{b}" if b < 10**9 else f"{a}+"
print("直線の通過数で分けた、VCC の合計の比（手法 ÷ 直線）。括弧内はエッジの割合")
print(f"{'データ':<20}{'手法':<6}" + "".join(f"{name(*b):>15}" for b in B) + f"{'全体':>8}")
for f in sorted(L.glob("*.vcc.npz")):
    z = np.load(f); s = z["straight"]
    for m in ("ours", "cubu"):
        row = ""
        for a, b in B:
            k = (s >= a) & (s <= b)
            row += f"{z[m][k].sum() / max(s[k].sum(), 1):>8.2f}({k.mean():4.0%})" if k.any() else f"{'-':>14}"
        print(f"{f.name[:-8]:<22}{m:<6}{row}{z[m].sum() / s.sum():>8.3f}")
