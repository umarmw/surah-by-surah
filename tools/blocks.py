"""Building blocks for writing a page in Python. See tools/WRITING.md.

Each function returns a piece of content HTML; W() writes content/NNN-slug.html.
Evidence strings look like: kathir 108:1 "exact words"; verse 6:162
"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
P = str(ROOT / "content") + "/"
C=lambda label,ev:f"[[cite {label} || {ev}]]"
def V(s,n,mean,label,ev,h,t,l2,e2):
  return f'<li class="v"><p class="ar" lang="ar">[[ar {s}:{n}]]</p><div><p class="tr"><span class="no">{n}.</span> [[tr {s}:{n}]]</p><p>{mean}</p>{C(label,ev)}</div><div class="say"><b>{h}</b>{t}{C(l2,e2)}</div></li>\n'
def G(col,h,p,rows): return f'<section class="grp on few" style="background:var(--{col})"><div class="side"><h3>{h}</h3><p>{p}</p></div><ol>\n{"".join(rows)}</ol></section>\n\n'
def T(h,lead,items,tint=False):
  return f'<section{" style=\"background:var(--tint)\"" if tint else ""}><h2>{h}</h2><p class="lead">{lead}</p><ul class="three">\n'+"".join(f'<li><span class="big">{a}</span><p>{b}</p>{C(l,e)}</li>\n' for a,b,l,e in items)+'</ul></section>\n\n'
def D(h,items): return f'<div><h2>{h}</h2><dl>\n'+"".join(f'<div><dt>{a}</dt><dd>{b}{C(l,e)}</dd></div>\n' for a,b,l,e in items)+'</dl></div>\n'
def L(items): return '<section><h2>Five lessons to live by</h2><p class="lead">Each lesson is shown with the words it rests on.</p><ol class="les">\n'+"".join(f'<li><div><h3>{a}</h3><p>{b}</p></div><div class="do"><b>Evidence</b><span class="qt">{q}</span>{C(l,e)}</div></li>\n' for a,b,q,l,e in items)+'</ol></section>\n\n'
def X(h,items): return f'<section style="padding-top:0"><h2>{h}</h2><ul class="two con">\n'+"".join(f'<li><h3>{a}</h3><q>{q}</q>{t}{C(l,e)}</li>\n' for a,q,t,l,e in items)+'</ul></section>\n\n'
def F(n,art): return f'''<footer><h2 style="font-size:26px">Sources</h2><ul>
<li><b>Arabic:</b> Uthmani text from <a href="https://quran.com/{n}">Quran.com</a>, unaltered.</li>
<li><b>Translation:</b> Saheeh International, via <a href="https://quranenc.com/en/browse/english_saheeh/{n}">QuranEnc</a>. Footnote numbers removed. Lines ending in "…" are excerpts.</li>
<li><b>Tafsir Ibn Kathir</b> (abridged English) and <b>Ma'arif al-Qur'an</b>, Mufti Muhammad Shafi: <a href="https://quran.com/{n}:1/tafsirs/en-tafisr-ibn-kathir">Quran.com</a>.</li>
<li><b>Al-Mukhtasar</b>{" and <b>Al-Wahidi, Asbab al-Nuzul:</b> English files" if (ROOT/"sources"/f"{n:03d}"/"wahidi.json").exists() else ": English file"} from <a href="https://github.com/spa5k/tafsir_api">tafsir_api</a>.</li>
<li><b>Hadith</b> are cited as these books report them.</li>
<li><b>Artwork:</b> {art}</li></ul><p>Tafsir is summarised, not quoted in full. This is a study aid drafted with AI, and has not yet been reviewed by a scholar.</p></footer>
'''
def write(f,meta,b): open(P+f,"w").write("<!--"+json.dumps(meta,indent=1,ensure_ascii=False)+"-->\n"+b)

def SC(col,h,p,items): return f'<section class="grp on" style="background:var(--{col})"><div class="side"><h3>{h}</h3><p>{p}</p></div><ol class="sc">\n'+"".join(f'<li><h4>{a}</h4><p>{b}</p>{C(l,e)}</li>\n' for a,b,l,e in items)+'</ol></section>\n\n'
def DUO(h,lead,items,style=""): return f'<section{style}><h2>{h}</h2>'+(f'<p class="lead" style="margin-bottom:0">{lead}</p>' if lead else "")+'<div class="duo">\n'+"".join(f'<div><h3>{a}</h3><p>{b}</p>{C(l,e)}</div>\n' for a,b,l,e in items)+'</div></section>\n\n'
TINT=' style="background:var(--tint)"'
def FACTS(items,ev): return '<section class="facts">'+"".join(f'<div><b>{a}</b><span>{b}</span></div>' for a,b in items)+f'</section>[[proof || {ev}]]\n\n'
def HEAD(ar,h,p,ev,art,cls=""): return f'<header{cls}><div><p class="name" lang="ar">{ar}</p><h1>{h}</h1><p>{p}</p>[[proof || {ev}]]</div>{art}</header>\n'
def ASK(q,p,l,e): return f'<section class="ask"><p class="say2">{q}</p><p>{p}{C(l,e)}</p></section>\n\n'
def TH(s): return dict(zip("main second accent tint tintNight night ink soft line lineNight inkNight softNight linkNight bright".split(),s.split()))
def W(n,slug,name,search,theme,b,css=""): write(f"{n:03d}-{slug}.html",{"title":f"Surah {name} infographic","out":f"{slug}.html","search":search,"theme":TH(theme),"css":css},b)

def MAP(h,lead,items):
  """Outline of a long surah: (verse range, title, text, label, evidence)."""
  return f'<section><h2>{h}</h2><p class="lead">{lead}</p><ol class="map">\n'+"".join(f'<li><b>{r}</b><div><h3>{a}</h3><p>{b}</p>{C(l,e)}</div></li>\n' for r,a,b,l,e in items)+'</ol></section>\n\n'
MAPCSS=".map li{display:grid;grid-template-columns:120px minmax(0,1fr);gap:20px;padding-block:14px;border-top:1px solid var(--line)}.map li>b{font:800 26px/1.1 Alegreya,serif;color:var(--mark)}@media(max-width:640px){.map li{grid-template-columns:1fr;gap:4px}}"
def SVG(label,body,h=440,door=False): return f'<svg viewBox="0 0 600 {h}"'+(' style="overflow:visible"' if door else '')+f' role="img" aria-label="{label}">{body}</svg>'
def KEY(h,refs,p,l,e,col="blue"):
  """Closing verse(s) with Arabic: refs is a list of (surah, ayah)."""
  return f'<section class="on ask close key" style="background:var(--{col})"><h2>{h}</h2>'+"".join(f'<p class="ar" lang="ar" style="max-width:none">[[ar {s}:{a}]]</p>' for s,a in refs)+'<p class="tr">'+" ".join(f"[[tr {s}:{a}]]" for s,a in refs)+f'</p><p>{p}{C(l,e)}</p></section>\n\n'
