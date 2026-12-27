#!/usr/bin/env python3
"""Write index.html: one page that links every surah page listed in pages.json."""
import html
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
links = json.loads((R / "pages.json").read_text())
cards = []
for f in sorted((R / "content").glob("*.html")):
    n = str(int(f.name[:3]))
    if "poster" in f.name or n not in links:
        continue
    t = f.read_text()
    meta = json.loads(re.match(r"<!--(\{.*?\})\s*-->", t, re.S).group(1))
    head = re.search(r"<header.*?</header>", t, re.S).group(0)
    ar = re.search(r'class="name"[^>]*>(.*?)</p>', head, re.S).group(1)
    name = re.sub(r"<[^>]+>", " ", re.search(r"<h1>(.*?)</h1>", head, re.S).group(1))
    intro = re.search(r"</h1>\s*<p>(.*?)</p>", head, re.S).group(1)
    intro = re.sub(r"<[^>]+>|\[\[.*?\]\]", "", intro).strip()
    colour = meta.get("theme", {}).get("main", "#1d3f72")
    find = html.escape(f"{n} {name} {f.stem[4:]} {intro}".lower(), quote=True)
    cards.append(f'<li data-find="{find}"><a href="{links[n]["url"]}" target="_blank" rel="noopener">'
                 f'<span class="top" style="background:{colour}"><b>{n}</b><span lang="ar">{ar}</span></span>'
                 f'<strong>{name}</strong><span class="intro">{intro}</span></a></li>')

page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Surah by Surah</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Amiri:wght@700&family=Alegreya:wght@700;800&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#10161f);--ink:light-dark(#15243a,#eef3fa);--soft:light-dark(#51607a,#b4c1d4);--line:light-dark(#cfd8e5,#33415a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 "Alegreya Sans",Candara,sans-serif}
main,header,footer{padding:32px max(16px,calc((100vw - 1180px)/2))}
h1{font:800 clamp(36px,6vw,52px)/1.08 Alegreya,Georgia,serif;margin:0 0 12px;text-wrap:balance}
p{margin:0;max-width:62ch}label{display:block;font-weight:700;margin:24px 0 6px}
input{font:inherit;color:inherit;background:var(--bg);border:2px solid var(--soft);border-radius:10px;padding:10px 14px;width:min(100%,420px)}
input:focus-visible,a:focus-visible{outline:3px solid light-dark(#1d5fae,#8dbcf5);outline-offset:3px}
main{padding-top:0}ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:24px 20px}
li[hidden]{display:none}a{display:block;color:inherit;text-decoration:none;border-radius:12px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;color:#fff;border-radius:12px;padding:6px 18px;margin-bottom:10px}
.top b{font:800 24px/1 Alegreya,serif}.top span{font:700 32px/1.7 Amiri,serif;direction:rtl}
strong{display:block;font:700 21px/1.2 Alegreya,Georgia,serif}a:hover strong{text-decoration:underline}
.intro{display:block;color:var(--soft);margin-top:4px}
#none{margin-block:24px}footer{color:var(--soft);border-top:1px solid var(--line)}footer p+p{margin-top:10px}
</style></head><body>
<header><h1>Surah by Surah</h1>
<p>COUNT Each page covers one surah of the Quran: its subject, key verses, history, lessons and what it teaches about Allah, with sources.</p>
<label for="q">Find a surah by name, number or subject</label><input id="q" type="search" autocomplete="off"></header>
<main><ul>
CARDS
</ul><p id="none" role="status" hidden>No surah matches that. Try a number from 1 to 114, or part of a name.</p></main>
<footer><p>The Arabic text is from Quran.com and the translation is Saheeh International. Explanations come from Tafsir Ibn Kathir, Ma'arif al-Qur'an, Al-Mukhtasar and Al-Wahidi. Each page lists its sources.</p>
<p>These are study aids drafted with AI. They have not been reviewed by a scholar.</p></footer>
<script>
const q=document.getElementById("q"),items=[...document.querySelectorAll("li")],none=document.getElementById("none");
const bare=s=>s.replace(/[^\\p{L}\\d]/gu,"");
q.addEventListener("input",()=>{const w=q.value.trim().toLowerCase();let n=0;
for(const i of items){const f=i.dataset.find,hit=/^\\d+$/.test(w)?f.startsWith(w+" "):f.includes(w)||bare(w)!==""&&bare(f).includes(bare(w));i.hidden=!hit;n+=hit}none.hidden=n>0});
</script></body></html>
"""
count = "The Quran in 114 illustrated pages." if len(cards) == 114 else f"{len(cards)} of 114 surahs so far."
(R / "index.html").write_text(page.replace("COUNT", count).replace("CARDS", "\n".join(cards)))
print(f"index.html: {len(cards)} surahs linked")
