#!/usr/bin/env python3
"""List which surahs have a page, and which are still to do."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
done = {int(f.name[:3]) for f in (R / "content").glob("*.html") if "poster" not in f.name}
print(len(done), "of 114 written:", *sorted(done))
print("to do:", *[s for s in range(1, 115) if s not in done])

import json
links = json.loads((R / "pages.json").read_text())
print("written but no private page yet:", *[s for s in sorted(done) if str(s) not in links])
