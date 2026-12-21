# 20 提案手法の GPU 版を作り、CUBu と比べた

2026-12-22、伊藤の指示（「fermat_grid_eb.py を GPU 実装したい、CUBu との比較も」、データは [Brightkite](https://snap.stanford.edu/data/loc-Brightkite.html)）。
論文、`fermat_grid_eb.py`、`results/runs`、`results/eval` は変えていない。

## 何をしたか
- `fermat_grid_gpu.py`: GPU 版（CuPy + CUDA）。場の式、グリッド、長方形、2 次の風上差分、∇T の下り方、取り直し、平滑化は CPU 版と同じ。違う点は次の 3 つ。
  1. Fast Marching の代わりに、8×8 セルのタイルを並列に反復して解く（fast iterative method）。全エッジのタイルを 1 つのリストにまとめ、終点までの見込みの光路長が短いタイルから解く。
  2. 最短経路が通りえないタイルは解かない（n_st ≥ 1 なので、直線距離で下界が出る）。上限が小さすぎて解けなかったエッジは、上限なしで解き直す。
  3. 単精度で計算する。
- 環境は論文用の Python と分けた（`logs/20/requirements_gpu.txt`）。
- `experiments/explore_tools/make_brightkite.py`: Brightkite の加工。元のままではノードが近すぎてグリッドが作れないので、
  米国本土だけを使い、同じ緯度経度のマス（1 度、0.5 度）の利用者を 1 ノードにまとめ、マスの間に友人関係があれば 1 本のエッジにした。
  利用者の位置は、最も多くチェックインした地点。元データと加工後のデータは git に入れていない（`external/brightkite/`）。
- 提案手法と CUBu のパラメータは、どちらも airlines で決めた論文の値のまま。Brightkite を見て変えたものはない。
  GPU 版だけにある計算の設定（1 回に解くタイルの幅 `delta` と、タイルの中の反復 `inner`）は eurosis と Brightkite の速さで選んだ。描画を変えるための値ではない。

## 確かめたこと
- **CPU 版との差**（`logs/20/compare_gpu.log`）: 点列は完全には一致しない。大半のエッジの差は 1 セル未満だが、d 以上離れた別の道を通るエッジが少数ある。
- **ずれたエッジの光路長**（`logs/20/cost_*.log`）: 平滑化の前の経路を、グリッドを使わずに計算した n_st で比べた。
  d 以上ずれたエッジでは、中央値で GPU 版のほうが短い。ただし GPU 版のほうが長いエッジもある。
- **論文と同じ評価**（`logs/20/eval_*.log`）: VCC、Ink、曲線の長さは CPU 版と GPU 版でほぼ同じ。CUBu との優劣は、CPU 版と GPU 版で変わらない。
- **Brightkite**（`logs/20/eval_bk*.log`、図 `figures/20_brightkite.png`）: 提案手法の VCC は直線と CUBu より低い。Ink と曲線の長さは CUBu のほうがよい。

![Brightkite（0.5 度）](figures/20_brightkite.png)

## 時間
値は `logs/20/bench.log`（GPU 版と CUBu、各 5 回）と `logs/20/cpu_time.log`（CPU 版、8 並列、各 1 回）にある。

- GPU 版は CPU 版より 100 倍以上速い。CUBu よりは遅く、データが大きいほど差が広がる。
  CUBu は決まった大きさの画像の上で計算するが、提案手法はエッジごとに最短経路を解くので、エッジの数とグリッドの細かさの両方で計算が増える。
- 計測は `experiments/explore_tools/bench_gpu.py`。GPU 版も CUBu も「GPU への転送 → 計算 → CPU への転送」を測り、コンパイル、ファイルの読み書き、WSL の起動は含めない。
  どちらも 1 回ごとに新しいプロセスで動かし、交互に測った。ほかに GPU を使うアプリは止めた。
- CPU 版の時間は、並列用のプロセスの起動を含む。1 回しか測っていないので、目安として見る。
- 同じプロセスで GPU 版を続けて走らせると、ドライバが GPU のクロックを下げ、大きいデータで約 2 倍遅くなることがある。
  最初の計測はこの影響を受けていたので、上の条件で測り直した。
- この計測のあと、GPU のメモリの使い方を直した（報告書 21）。今の版の時間は `logs/21/bench_large.log` にある。

## 問題
- Brightkite では、提案手法の VCC が Bulge control（同じ長さだけ外側に膨らませた線）より高い。つまり、VCC の低さは線が長く外に膨らんだことだけでも説明できてしまう。
  airlines と eurosis では Bulge control より低い。
- GPU 版は並列に更新するので、走らせるたびにごく一部のエッジの経路が変わる。論文の結果は CPU 版のままにしている。

## 判断してほしいこと
- GPU 版の時間と Brightkite の結果を論文に載せるかどうか。
