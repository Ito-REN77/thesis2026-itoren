"""VCC_ex の標本化の確認（論文の妥当性の確認の節と、下界違反の原因の切り分け用）。

    python experiments/check_sampling.py

最新の評価（results/eval/<dataset>-latest.json）と同じ描画について、通過数を
標本化の間隔 h（evaluate.py と同じ）と h/4 で数え直し、
  ・平均 VCC_ex の変化、下界違反の本数（h と h/4）
を手法ごとに出す。論文の数値（表）は evaluate.py の h のまま変えない。これは確認だけ。

出力:
    results/eval/sampling_check.json
    <EB_PAPER_DIR>/tables/check_numbers.tex   … 本文用マクロ（\\Check...）

2026-12-13: eurosis の提案手法で下界違反が 2 本あった。h/4 で数えると 2 本とも下界ちょうどになり、
曲線がセルの角を短くかすめたのを h では取りこぼしていたとわかった（reports/13）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CODE_DIR, EVAL_DIR, PAPER_TABLES, resolve  # noqa: E402
from make_tables import macro_part  # noqa: E402

sys.path.insert(0, str(CODE_DIR))
import evaluate as ev  # noqa: E402

DIV = 4


def main() -> int:
    out, macros = {}, []
    for ptr in sorted(EVAL_DIR.glob("*-latest.json")):
        d = EVAL_DIR / json.load(open(ptr))["dir"]
        man = json.load(open(d / "manifest.json"))
        stem = man["label"].rstrip("_")
        nodes, edges = ev.load_nodes_edges(resolve(man["dataset"]))
        ids = list(nodes.keys())
        P, src, tgt = ev.node_index_arrays(nodes, ids, edges)
        bound, tri = ev.delaunay_hop_bound(P, src, tgt)
        h = ev.compute_typical_spacing(nodes) / ev.VCC_SAMPLE_DIV
        draws = [("Straight", ev.make_straight_edges(nodes, edges, ev.N_SAMPLES))]
        draws += [(m["name"], ev.load_result_file(m["path"], len(edges), nodes, edges)) for m in man["methods"]]
        res = {}
        for name, B in draws:
            c1 = ev.voronoi_crossing_counts(P, src, tgt, B, tri, h)[0] - bound
            c4 = ev.voronoi_crossing_counts(P, src, tgt, B, tri, h / DIV)[0] - bound
            res[name] = {"vcc_ex_h": float(c1.mean()), f"vcc_ex_h{DIV}": float(c4.mean()),
                         "viol_h": int((c1 < -1e-9).sum()), f"viol_h{DIV}": int((c4 < -1e-9).sum()),
                         "rel_change": float(c4.mean() / max(c1.mean(), 1e-12) - 1.0)}
            print(stem, name, res[name], flush=True)
        out[stem] = {"h": h, "div": DIV, "methods": res}
        D = macro_part(stem)
        worst = max(abs(r["rel_change"]) for r in res.values())
        macros += [rf"\newcommand{{\Check{D}MaxRelChangePct}}{{{worst * 100:.1f}}}",
                   rf"\newcommand{{\Check{D}FermatViolFine}}{{{res['fermat'][f'viol_h{DIV}']}}}",
                   rf"\newcommand{{\Check{D}FermatVccExFine}}{{{res['fermat'][f'vcc_ex_h{DIV}']:.3f}}}"]
        # h/4 で数えても、提案手法と他の各描画（直線を含む）との大小が変わらないか。
        # 全体の順位（比較手法どうしの入れ替わりも含む）は same_order に記録するだけ
        f1, f4 = res["fermat"]["vcc_ex_h"], res["fermat"][f"vcc_ex_h{DIV}"]
        keep = all((f1 < r["vcc_ex_h"]) == (f4 < r[f"vcc_ex_h{DIV}"]) for k, r in res.items() if k != "fermat")
        r1 = sorted(res, key=lambda k: res[k]["vcc_ex_h"])
        r4 = sorted(res, key=lambda k: res[k][f"vcc_ex_h{DIV}"])
        out[stem]["same_order"] = r1 == r4
        out[stem]["fermat_relations_kept"] = keep
        macros.append(rf"\newcommand{{\Check{D}OursRelationsKept}}{{{'yes' if keep else 'no'}}}")
        rise = min(r["rel_change"] for r in res.values())
        macros.append(rf"\newcommand{{\Check{D}MinRelChangePct}}{{{rise * 100:.1f}}}")
    (EVAL_DIR / "sampling_check.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (PAPER_TABLES / "check_numbers.tex").write_text(
        "% check_sampling.py が自動生成。手で編集しないこと\n" + "\n".join(macros) + "\n", encoding="utf-8")
    print("\n".join(macros))
    return 0


if __name__ == "__main__":
    sys.exit(main())
