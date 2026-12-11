## 実験のルール（既存の CLAUDE.md の末尾に追記する）

### 守ること
1. `experiments/PLAN.md` は変更しない。変えたほうがいいと思ったら、変更案を Issue に書く。
2. `results/runs/` と `results/eval/` の中身は上書き・削除しない。やり直したいときは config かコードを変えて新しい exp_id で走らせる。
3. 本文や PR に数値を手で書かない。論文では `paper/tables/numbers.tex` のマクロを、PR では `results/eval/SUMMARY.md` を使う。
4. 論文用の config（`experiments/configs/<dataset>/`）には `limit` を使わない。試しは `experiments/configs/explore/` で行う（evaluate_all の対象外）。
5. 提案手法のパラメータは eurosis だけで調整する。テスト用のデータセットの結果を見てからパラメータを変えない。
6. 手法の理論（場はノード＝星だけから作る。エッジ同士を引き寄せる項は足さない）は、実験の都合で変えない。
7. `fermat_grid_eb.run_bundling()` の既定値と CLI の既定値は違う。config には全パラメータを明示する。

### 実験の進め方
- 実行: `make results`（= `python experiments/run_all.py`）。完了済みはスキップされ、止まっても続きから再開する。
- 10 分を超えそうな実行は tmux などでバックグラウンドに回し、`experiments/LOG.md` と各 run の `run.log` を定期的に確認する。
- 失敗したら原因を調べて直し、再実行する。同じ失敗が 3 回続いたら、止めて Issue に状況を書く。
- 評価と表: `make eval tables`。全手法の結果が揃ったデータセットだけが評価される。
- 新しいベースラインは `experiments/config_templates/` の雛形から作る。`{dataset}` を読んで `{out}` に evaluate.py 形式（エッジごとの [x, y] 点列、エッジ順はデータセットどおり）を書くラッパーを `baselines/` に置く。

### PR に必ず書くこと
- 走らせた config と exp_id
- `results/eval/SUMMARY.md` の該当部分（表をそのまま貼る）
- PLAN.md とずれた点（なければ「なし」）
- 気になった点：Bulge control に負けた、下界違反が出た、h 半分で 1% 以上変わった、ベースラインの見た目が原論文と違う、など
- ベースラインを追加した PR では、原論文の図と自分の出力を並べた画像
