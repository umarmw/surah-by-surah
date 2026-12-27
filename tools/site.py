#!/usr/bin/env python3
"""Write dist/: the public website. Same pages, but linking to each other instead of to the private claude.ai pages."""
import json
import re
import shutil
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "dist"
INDEX = re.search(r'^INDEX = "([^"]+)"', (R / "tools/build.py").read_text(encoding="utf-8"), re.M).group(1)
pages = json.loads((R / "pages.json").read_text(encoding="utf-8")).values()
local = {p["url"]: f'{p["name"]}.html' for p in pages} | {INDEX: "index.html"}

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
for name in local.values():
    t = (R / name).read_text(encoding="utf-8")
    for url, target in local.items():
        t = t.replace(f'href="{url}" target="_blank" rel="noopener"', f'href="{target}"').replace(f'href="{url}"', f'href="{target}"')
    if "claude.ai/artifact" in t:
        raise SystemExit(f"{name}: still links to a private page")
    (OUT / name).write_text(t, encoding="utf-8")
print(f"dist: {len(local)} pages")
