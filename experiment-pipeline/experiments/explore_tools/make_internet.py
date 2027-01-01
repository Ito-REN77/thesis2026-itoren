"""reports/42: まばらで次数がハブに集まるグラフ（インターネットの AS の接続、P2P、ルータ、信頼関係、送電網）を新しく入手し、
最大の連結成分を Fruchterman–Reingold で置く（make_more.fr と同じ。igraph、seed 0、500 反復）。
40・41 で、この種類のデータ（as20000102_fr、p2p_gnutella08_fr、oregon1_010331_fr、bitcoinalpha_fr）が、
CUBu の VCC が悪く、提案手法の Ink が良い釣り合いの所にあったため。
元データ（再配布しない）:
  external/datasets/snap4/   https://snap.stanford.edu/data/ の as-733.tar.gz、as-caida.tar.gz、oregon1_*.txt.gz、oregon2_*.txt.gz、p2p-Gnutella05/06.txt.gz
  external/datasets/nr_tech/ https://nrvis.com/download/data/ の tech-routers-rf、tech-pgp、tech-as-caida2007、tech-internet-as、tech-WHOIS、inf-power
    python experiments/explore_tools/make_internet.py
"""
import gzip, io, sys, tarfile, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]                      # make_large は読み込むときに sys.argv を見る
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
import make_more as mm          # noqa: E402
D = m.D
AS733 = ("as19971108", "as19980311", "as19980920", "as19990325", "as19990731", "as19991001")
CAIDA = ("as-caida20040105", "as-caida20051003")
OREGON = ("oregon1_010407", "oregon1_010428", "oregon1_010512", "oregon1_010526",
          "oregon2_010331", "oregon2_010414", "oregon2_010505", "oregon2_010526")
GNU = ("p2p-Gnutella05", "p2p-Gnutella06")
NR = ("tech-routers-rf", "tech-pgp", "tech-as-caida2007", "tech-internet-as", "tech-WHOIS", "inf-power")


def pairs(lines):
    """空行と注釈（#、%）を飛ばし、1 行目が「行数 列数 要素数」の mtx の頭なら飛ばす。"""
    first = True
    for l in lines:
        if not l.strip() or l[0] in "#%":
            continue
        p = l.replace(",", " ").split()
        if first and len(p) == 3:
            first = False; continue
        first = False
        yield int(p[0]), int(p[1])


def name(n):
    return n.lower().replace("-", "_") + "_fr"


def main():
    names = []
    for tf, files in (("as-733.tar.gz", AS733), ("as-caida.tar.gz", CAIDA)):
        with tarfile.open(D / "snap4" / tf) as t:
            for n in files:
                mm.fr(name(n), list(pairs(io.TextIOWrapper(t.extractfile(f"{n}.txt"), "latin-1")))); names.append(name(n))
    for n in OREGON + GNU:
        mm.fr(name(n), list(pairs(gzip.open(D / "snap4" / f"{n}.txt.gz", "rt")))); names.append(name(n))
    for n in NR:
        with zipfile.ZipFile(D / "nr_tech" / f"{n}.zip") as z:
            f = [x for x in z.namelist() if x.endswith((".mtx", ".edges"))][0]
            mm.fr(name(n), list(pairs(io.TextIOWrapper(z.open(f), "latin-1")))); names.append(name(n))
    (HERE.parents[1] / "results" / "explore_eval" / "net42_names.txt").write_text("\n".join(names) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
