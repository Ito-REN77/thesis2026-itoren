"""reports/40: 論文の値（m = 64d, R = 0.2d, 長方形）で評価した実データすべての勝ち負けを、データを選んだ回ごとに数える。
データと回の対応は reports/25・27・28・30・31・32 の gallery_key と、38 の名前の一覧。合成データ（synth*）は入れない。
評価は results/explore_eval/large/<name>.eval.json の ours、なければ strong/<name>.s{30,31,32,38}.eval.json の m64_R0.2_rect。
    python experiments/explore_tools/tally40.py        # 表を reports/40_tally_tables.md に書く
"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
EV = ROOT / "results" / "explore_eval"
groups = {}
for k in ("25", "27", "28", "30", "31", "32"):
    for line in (ROOT / "reports" / f"{k}_gallery_key.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*\d+\s*\|\s*(\S+)\s*\|\s*(.+?)\s*\|", line)
        if m:
            src = m.group(2)
            g = "21" if src.startswith("21") else "22" if src.startswith("22") else k
            groups.setdefault(m.group(1), g)
for n in (EV / "ctx38_names.txt").read_text(encoding="utf-8").split():
    groups.setdefault(n, "38")


def load(n):
    f = EV / "large" / f"{n}.eval.json"
    if f.exists():
        r = json.loads(f.read_text()); return r["straight"], r["ours"], r["cubu"]
    for s in ("30", "31", "32", "38"):
        f = EV / "strong" / f"{n}.s{s}.eval.json"
        if f.exists():
            r = json.loads(f.read_text()); return r["straight"], r["m64_R0.2_rect"], r["cubu"]


LABEL = {"21": "21 大規模（結果を見る前に選んだ）", "22": "22 特徴量で置いた（結果を見る前に選んだ）", "25": "25 一覧に足した候補",
         "27": "27 大きめのデータ", "28": "28 さらに 50 個", "30": "30 傾向に合わせて選んだ", "31": "31 同上", "32": "32 同上", "38": "38 エッジは一部だけ"}
rows, miss = {}, []
for n, g in groups.items():
    if n.startswith("synth"):
        continue
    x = load(n)
    if x is None:
        miss.append(n); continue
    st, o, c = x
    rows.setdefault(g, []).append((o["vcc"] < st["vcc"], o["vcc"] < c["vcc"], o["vcc"] < o["bulge_vcc"], o["ink_reduction"] > c["ink_reduction"],
                                   c["vcc"] > st["vcc"], o["ink_reduction"] < 0))
o = ["# 40 論文の値での勝ち負けの数（experiments/explore_tools/tally40.py が作る）", "",
     "データの数と、それぞれが成り立ったデータの数。膨らみは「提案手法の VCC が膨らみの VCC より低い」。", "",
     "| データを選んだ回 | データ | VCC < 直線 | VCC < CUBu | VCC < 膨らみ | Ink > CUBu | CUBu の VCC > 直線 | Ink < 0 |", "|---|--:|--:|--:|--:|--:|--:|--:|"]
tot = [0] * 7
for g in sorted(rows):
    R = rows[g]; s = [sum(r[i] for r in R) for i in range(6)]
    o.append(f"| {LABEL[g]} | {len(R)} | " + " | ".join(map(str, s)) + " |")
    tot = [a + b for a, b in zip(tot, [len(R)] + s)]
o.append("| 合計 | " + " | ".join(map(str, tot)) + " |")
if miss:
    o += ["", "評価がなかったデータ: " + ", ".join(sorted(miss))]
(ROOT / "reports" / "40_tally_tables.md").write_text("\n".join(o) + "\n", encoding="utf-8")
print("\n".join(o))
