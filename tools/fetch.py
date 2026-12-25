#!/usr/bin/env python3
"""Download the source texts for one or more surahs into sources/NNN/.

  python3 tools/fetch.py 1 12 112     everything needed to write these surahs
  python3 tools/fetch.py --verses 2   translation and Arabic only (for cross-references)
"""
import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAFSIR = "https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main/tafsir/{}/{}.json"
VERSES = {
    "saheeh": "https://quranenc.com/api/v1/translation/sura/english_saheeh/{}",
    "uthmani": "https://api.quran.com/api/v4/quran/verses/uthmani?chapter_number={}",
}
TAFSIRS = {
    "mukhtasar": "en-tafsir-al-mukhtasar",
    "kathir": "en-tafisr-ibn-kathir",  # spelled this way at the source
    "maarif": "en-tafsir-maarif-ul-quran",
    "wahidi": "en-asbab-al-nuzul-by-al-wahidi",
}

def get(job):
    url, path = job
    if path.exists():
        return f"have    {path.relative_to(ROOT)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=40).read()
        json.loads(data)
    except Exception as e:
        return f"MISSING {path.relative_to(ROOT)} ({e})"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return f"saved   {path.relative_to(ROOT)}"

def main(args):
    only_verses = "--verses" in args
    surahs = [int(a) for a in args if a.isdigit()]
    if not surahs or any(not 1 <= s <= 114 for s in surahs):
        sys.exit(__doc__)
    jobs = []
    for s in surahs:
        d = ROOT / "sources" / f"{s:03d}"
        jobs += [(u.format(s), d / f"{k}.json") for k, u in VERSES.items()]
        if not only_verses:
            jobs += [(TAFSIR.format(t, s), d / f"{k}.json") for k, t in TAFSIRS.items()]
    with ThreadPoolExecutor(6) as pool:
        lines = list(pool.map(get, jobs))
    print("\n".join(lines))
    # Al-Wahidi has no entry for many surahs, so only the others are required.
    if any(l.startswith("MISSING") and "wahidi" not in l for l in lines):
        sys.exit(1)

main(sys.argv[1:])
