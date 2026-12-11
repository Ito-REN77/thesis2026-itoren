"""KDEEB（Hurter, Ersoy & Telea, EuroVis 2012）のベースライン。

実装: datashader の hammer_bundle（KDEEB の変種を Python で実装したもの）。
      https://datashader.org/user_guide/Networks.html
パラメータ: hammer_bundle の既定値をそのまま使う（こちらでは調整しない）。
      使ったライブラリのバージョンと実際のパラメータは標準出力（= run.log）に残す。

    python baselines/kdeeb.py --dataset eurosis.json --out out.json

元: theme2026-itoren/bundling_comparison/run_kdeeb.py（入出力だけパイプラインに合わせた）
"""
from __future__ import annotations

import argparse
import time

import datashader
import numpy as np
import pandas as pd
from datashader.bundling import hammer_bundle

from common_io import load_dataset, resample, save


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    _, pos, edges = load_dataset(a.dataset)
    print(f"nodes={len(pos)}, edges={len(edges)}, datashader {datashader.__version__}")
    params = {k: v.default for k, v in hammer_bundle.param.objects().items()
              if k not in ("name",) and not callable(v.default)}
    print("hammer_bundle params (defaults):", params)

    t0 = time.perf_counter()
    nodes_df = pd.DataFrame({"x": pos[:, 0], "y": pos[:, 1]})
    edges_df = pd.DataFrame(edges, columns=["source", "target"])
    df = hammer_bundle(nodes_df, edges_df)
    print(f"hammer_bundle done in {time.perf_counter() - t0:.1f}s")

    # 出力は NaN 区切りの 1 本の点列。区切りごとに 1 エッジ（入力順）
    xs, ys = df["x"].to_numpy(), df["y"].to_numpy()
    cuts = np.where(np.isnan(xs))[0]
    if len(cuts) != len(edges):
        raise ValueError(f"区切りの数 {len(cuts)} がエッジ数 {len(edges)} と一致しません")
    paths, start = [], 0
    for end in cuts:
        paths.append(resample(np.stack([xs[start:end], ys[start:end]], axis=1)))
        start = end + 1
    save(paths, a.out)


if __name__ == "__main__":
    main()
