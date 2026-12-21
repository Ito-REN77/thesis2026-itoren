"""results/explore_eval/large と bench の値から、reports/21_large_tables.md を作る（数値を手で書かないため）。"""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
L = ROOT / "results" / "explore_eval" / "large"
NAME = {"migration": "米国の引っ越し（S-EPB 論文のデータ）", "airtraffic": "世界の航空（S-EPB 論文のデータ）", "amazon200k": "Amazon の共同購入（S-EPB 論文のデータ）",
        "panama": "パナマ文書（S-EPB 論文のデータ）",
        "gowalla_us_0.5": "Gowalla 米国 0.5 度", "gowalla_us_0.25": "Gowalla 米国 0.25 度", "gowalla_europe_0.5": "Gowalla 欧州 0.5 度", "gowalla_europe_0.25": "Gowalla 欧州 0.25 度",
        "census_migration_100": "郡間の引っ越し 100 人以上", "census_migration_10": "郡間の引っ越し 10 人以上", "census_migration_1": "郡間の引っ越し 全件",
        "citibike_30": "Citi Bike 月 30 回以上", "citibike_10": "Citi Bike 月 10 回以上", "citibike_3": "Citi Bike 月 3 回以上",
        "capitalbike_10": "Capital Bikeshare 月 10 回以上", "capitalbike_3": "Capital Bikeshare 月 3 回以上",
        "facebook_combined": "Facebook", "wiki-Vote": "Wikipedia の投票", "ca-HepPh": "共著（高エネルギー物理）"}
b = ROOT / "results" / "explore_eval" / "gpu" / "bench_large.json"
bench = json.load(open(b, encoding="utf-8"))["data"] if b.exists() else {}
rows = [(json.load(open(L / f"{k}.eval.json")), json.load(open(L / f"{k}.ours.json")), json.load(open(L / f"{k}.cubu.json")), k)
        for k in NAME if (L / f"{k}.eval.json").exists()]
rows.sort(key=lambda r: r[0]["ours"]["ratio"])
o = ["# 21 の表（experiments/explore_tools/table_large.py が作る）", "",
     "VCC はエッジ 1 本あたりの平均。比は直線の描画に対するもの。膨らみは、同じ長さだけ外へ膨らませた線の VCC。太字は 2 手法のうち良いほう。", "",
     "| データ | ノード | エッジ | 直線 VCC | 提案 VCC（比） | CUBu VCC（比） | 提案の膨らみ | 提案 Ink | CUBu Ink | 提案 長さ | CUBu 長さ | 提案 外 |",
     "|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
bold = lambda s, f: f"**{s}**" if f else s
for e, a, c, k in rows:
    p, q = e["ours"], e["cubu"]
    o.append(f"| {NAME[k]} | {a['nodes']:,} | {a['edges']:,} | {e['straight']['vcc']:.2f} | "
             + bold(f"{p['vcc']:.2f}（{p['ratio']:.3f}）", p["vcc"] < q["vcc"]) + " | " + bold(f"{q['vcc']:.2f}（{q['ratio']:.3f}）", q["vcc"] < p["vcc"])
             + f" | {p.get('bulge_vcc', float('nan')):.2f} | " + bold(f"{p['ink_reduction']:.1%}", p["ink_reduction"] > q["ink_reduction"]) + " | "
             + bold(f"{q['ink_reduction']:.1%}", q["ink_reduction"] > p["ink_reduction"]) + f" | {p['distortion']:.2f} | {q['distortion']:.2f} | {p['outside']:.1%} |")
lo = lambda f: sum(f(e["ours"], e["cubu"], e) for e, *_ in rows)
o += ["", f"{len(rows)} 件のうち、提案手法の VCC が CUBu より低い: {lo(lambda p, q, e: p['vcc'] < q['vcc'])} 件、直線より低い: {lo(lambda p, q, e: p['ratio'] < 1)} 件、"
      f"膨らみより低い: {lo(lambda p, q, e: p['vcc'] < p.get('bulge_vcc', 0))} 件、Ink が CUBu より良い: {lo(lambda p, q, e: p['ink_reduction'] > q['ink_reduction'])} 件、"
      f"Ink が直線より増えた: {lo(lambda p, q, e: p['ink_reduction'] < 0)} 件。", "",
      "## 時間（転送 → 計算 → 転送）", "", "各 3 回の中央値。＊は 1 回だけの値。", "", "| データ | エッジ | グリッド | 提案手法 GPU（秒） | CUBu（秒） |", "|---|--:|--:|--:|--:|"]
for e, a, c, k in sorted(rows, key=lambda r: r[1]["edges"]):
    m = "" if k in bench else "＊"
    t = np.median(bench[k]["ours_ms"]) if k in bench else a["total_ms"]
    u = np.median(bench[k]["cubu_ms"]) if k in bench else c["total_ms"]
    o.append(f"| {NAME[k]} | {a['edges']:,} | {a['grid']:,}² | {t / 1e3:.2f}{m} | {u / 1e3:.3f}{m} |")
(ROOT / "reports" / "21_large_tables.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o))
