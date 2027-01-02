"""reports/44 の 3 回目（45）: SuiteSparse 行列集（https://sparse.tamu.edu/）から、44 と同じ条件のグラフを取る。
44 までで VCC が直線と CUBu の両方より低いものが 100 個に届かなかったため（44 で Netzschleuder の条件に合うものは使い切った）。
選び方は 44 と同じ考え方で、結果を見る前に決めた。
  条件: 正方行列、種類（kind）に graph か network を含む（bipartite、random、duplicate を含むものは外す）、
        ノード 4000〜60000、エッジ 4000〜120000、エッジ数 / ノード数 1〜4
        （エッジ数は、対称なら pattern_entries / 2、そうでなければ pattern_entries）。
  これまでに使ったグループ（SNAP、Newman）と、使ったデータと同じもの（SKIP_NAMES）は外す。
  グループごとにエッジ数で並べ、make_nz.QUANT と同じ順に取る（1 つのグループから多くても 6 個）。
置き方: 最大の連結成分を Fruchterman–Reingold で置く（make_more.fr と同じ）。グリッドが 8000² を超えるもの、エッジが 300 本未満のもの、
CUBu が失敗したものは外す。
元データは external/datasets/ss45/ に置く（再配布しない）。一覧は external/datasets/ss_meta/ssstats.csv。
    python experiments/explore_tools/make_ss45.py select | download | build
"""
import csv, gzip, io, json, subprocess, sys, tarfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
CMD = sys.argv[1]
sys.argv = [sys.argv[0], "none"]              # make_nz は読み込むときに sys.argv[1] を見る
sys.path.insert(0, str(HERE))
import make_nz as z             # noqa: E402
import make_more as mm          # noqa: E402
ROOT = z.ROOT
RAW = z.D / "ss45"
LIST = ROOT / "results" / "explore_eval" / "nz45_order.json"
NAMES = ROOT / "results" / "explore_eval" / "nz45_names.txt"
SKIP_GROUPS = {"SNAP", "Newman"}
# これまでに使ったものと同じデータ（email は以前、PGP は 42、Erdos は 43・44、ACTIVSg10K は 44 の matpower、EPA は 43 の kleinberg_web）
SKIP_NAMES = {("Arenas", "email"), ("Arenas", "PGPgiantcompo"), ("Pajek", "Erdos982"), ("TAMU_SmartGridCenter", "ACTIVSg10K"), ("Pajek", "EPA")}


def select():
    r = list(csv.reader(open(z.D / "ss_meta" / "ssstats.csv")))[2:]
    grp = {}
    for g, n, nr, nc, nnz, *rest in r:
        nr, nc = int(nr), int(nc); kind = rest[6]; pe = int(rest[7]); sym = float(rest[4])
        if nr != nc or not ("graph" in kind or "network" in kind) or any(k in kind for k in ("bipartite", "random", "duplicate")):
            continue
        if g in SKIP_GROUPS or (g, n) in SKIP_NAMES:
            continue
        E = pe / 2 if sym == 1 else pe
        if 4000 <= nr <= 60000 and 4000 <= E <= 120000 and 1 <= E / nr <= 4:
            grp.setdefault(g, []).append((E, n, nr, kind))
    tiers = [[] for _ in z.QUANT]
    for g, L in sorted(grp.items()):
        L.sort()
        for T, (q, k) in zip(tiers, z.QUANT):
            if len(L) >= k:
                T.append((g, L[min(len(L) - 1, int(q * len(L)))]))
    order, seen = [], set()
    for T in tiers:
        for g, (E, n, N, kind) in T:
            if (g, n) not in seen:
                seen.add((g, n)); order.append({"coll": g, "net": n, "N": N, "E": E, "kind": kind})
    json.dump(order, open(LIST, "w"), indent=0)
    print(f"グループ {len(grp)}, 候補 {len(order)}")


def zpath(o):
    return RAW / f"{o['coll']}__{o['net']}.tar.gz"


def download():
    RAW.mkdir(exist_ok=True)
    for o in json.load(open(LIST)):
        f = zpath(o)
        if f.exists() and f.stat().st_size > 0:
            continue
        r = subprocess.run(["curl", "-sS", "-L", "-f", "-m", "600", "-o", str(f), f"https://sparse.tamu.edu/MM/{o['coll']}/{o['net']}.tar.gz"])
        print(o["coll"], o["net"], "ok" if r.returncode == 0 else "失敗", flush=True)


def pairs(o):
    with tarfile.open(zpath(o)) as t:
        m = next(x for x in t.getmembers() if x.name.endswith(f"/{o['net']}.mtx"))
        f = io.TextIOWrapper(t.extractfile(m), encoding="utf-8", errors="replace")
        head = True
        for l in f:
            if l.startswith("%") or not l.strip():
                continue
            if head:
                head = False; continue
            p = l.split()
            yield int(p[0]), int(p[1])


def build():
    fail = ROOT / "results" / "explore_eval" / "strong" / "cubu_failed.txt"
    fail = {l.split("\t")[0] for l in fail.read_text(encoding="utf-8").splitlines()} if fail.exists() else set()
    ok, log = [], []
    for o in json.load(open(LIST)):
        n = "ss_" + (o["coll"] + "_" + o["net"]).lower().replace("-", "_").replace(".", "_") + "_fr"
        if n in fail:
            log.append((o["coll"], o["net"], "CUBu が失敗した")); continue
        try:
            mm.fr(n, list(pairs(o)))
        except Exception as e:                       # noqa: BLE001
            log.append((o["coll"], o["net"], f"作れなかった: {type(e).__name__}")); continue
        good, E, grid = z.check(n)
        if good:
            ok.append(n)
        else:
            log.append((o["coll"], o["net"], f"外した（エッジ {E}、グリッド {grid:.0f}²）"))
        NAMES.write_text("\n".join(ok) + "\n", newline="\n")
    json.dump(log, open(ROOT / "results" / "explore_eval" / "nz45_skipped.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"作った {len(ok)} 個、外した {len(log)} 個")


if __name__ == "__main__":
    {"select": select, "download": download, "build": build}[CMD]()
