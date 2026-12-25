"""reports/28 のデータ（27 に続けてさらに約 50 個）。新しい入手はなく、external/datasets/ にある元データだけを使う（再配布しない）。
- 22・25 で UMAP や ForceAtlas2 で置いたグラフを、同じエッジのまま Fruchterman–Reingold で置き直す（make_more.fr）
- まだ使っていない SNAP のグラフ（Fruchterman–Reingold）
- 27 の地域・しきい値の追加（チェックインの細かいマス、通勤、FlyWire、自転車シェア）
    python experiments/explore_tools/make_more2.py               # すべて
    python experiments/explore_tools/make_more2.py geo snap
"""
import csv, gzip, io, json, sys, tarfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
which = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import make_large as m          # noqa: E402
import make_more as mm          # noqa: E402
from make_cand import flywire, gml_edges  # noqa: E402
D = m.D

BUILT = ("cora", "citeseer", "pubmed", "amazon_photo", "amazon_computers", "coauthor_cs", "coauthor_physics", "wikics", "film",
         "chameleon", "crocodile", "squirrel", "twitch_DE", "twitch_ENGB", "twitch_ES", "twitch_FR", "twitch_PTBR", "twitch_RU",
         "lastfm_asia", "deezer_europe", "github", "amazon_ratings", "questions", "roman_empire", "tolokers", "minesweeper",
         "facebook_combined", "wiki-Vote", "ca-HepPh")


def rebuilt():
    for n in BUILT:
        try:
            g = json.load(open(D / "built" / f"{n}.json"))
            mm.fr(f"{n.lower().replace('-', '_')}_fr", ((e["source"], e["target"]) for e in g["edges"]))
        except Exception as e: print(f"  {n}: 失敗 {type(e).__name__} {e}", flush=True)
    mm.fr("polblogs_fr", gml_edges(D / "newman" / "polblogs.zip", "polblogs.gml"))
    mm.fr("email_eu_fr", mm.txt("snap2/email-Eu-core.txt.gz"))


def snap():
    for n in ("cit-HepPh", "email-EuAll", "p2p-Gnutella09", "p2p-Gnutella25", "p2p-Gnutella31"):
        try: mm.fr(f"{n.lower().replace('-', '_')}_fr", mm.txt(f"snap3/{n}.txt.gz"))
        except Exception as e: print(f"  {n}: 失敗 {type(e).__name__} {e}", flush=True)
    with tarfile.open(D / "snap3" / "gemsec_facebook_dataset.tar.gz") as t:
        rows = list(csv.reader(io.TextIOWrapper(t.extractfile("facebook_clean_data/artist_edges.csv"), "utf-8")))[1:]
    mm.fr("fb_artist_fr", ((int(a), int(b)) for a, b in rows))


def geo():
    mm.GEO.update({"us_northeast_fine": ((37, 45.5), (-81, -69), 41, .05), "france_fine": ((42, 51.5), (-5, 8.5), 47, .05),
                   "uk_fine": ((49.5, 59), (-11, 2), 54, .05), "scandinavia_fine": ((54, 71), (4, 32), 62, .1)})
    mm.checkins(("gowalla/loc-gowalla_totalCheckins.txt.gz", "gowalla/loc-gowalla_edges.txt.gz"),
                ("us_northeast_fine", "france_fine", "uk_fine", "scandinavia_fine"), "gowalla")
    mm.checkins(("snap3/loc-brightkite_totalCheckins.txt.gz", "snap3/loc-brightkite_edges.txt.gz"),
                ("us_west_fine", "us_northeast_fine", "uk_fine"), "brightkite")


def other():
    mm.commute((50, 10))
    for k in (10, 100):
        flywire(k)
    m.bike("capitalbike", D / "capitalbike" / "202410-capitalbikeshare-tripdata.zip", 38.9, (30, 1))
    m.bike("divvy", D / "bikes" / "divvy_202409.zip", 41.9, (1,))
    m.bike("bluebikes", D / "bikes" / "bluebikes_202409.zip", 42.4, (1,))


jobs = {"rebuilt": rebuilt, "snap": snap, "geo": geo, "other": other}
if __name__ == "__main__":
    for k in which or jobs:
        try: jobs[k]()
        except Exception as e: print(f"  {k}: 失敗 {type(e).__name__} {e}", flush=True)
