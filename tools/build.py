#!/usr/bin/env python3
"""Build the infographics from content/ and check every quotation and citation.

  python3 tools/build.py            build everything
  python3 tools/build.py yusuf      build files whose name contains "yusuf"
  python3 tools/build.py --pdf      also export posters to PDF (needs Google Chrome)

Nothing is written for a page that fails a check. See README.md for the macros.
"""
import html, json, re, subprocess, sys, tempfile
from functools import lru_cache
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"kathir": "Tafsir Ibn Kathir", "maarif": "Ma'arif al-Qur'an", "mukhtasar": "Al-Mukhtasar",
         "wahidi": "Al-Wahidi, Asbab al-Nuzul", "note": "Saheeh International footnote", "verse": "Quran"}
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INDEX = "https://claude.ai/artifact/9nophwKPmLi8idxeUnKPCP"  # the private page made from index.html
BANNED = ["try this", "reflection based on", "chosen for this page"]
COLLECTORS = re.compile(r"Ahmad|Tirmidh|Dawud|Nasa'i|Majah|Tabarani|Hakim|Bazzar|Bayhaqi|Ibn Hibban|Abi Hatim|Ibn Ishaq|Wahidi|Daraqutni|Abu Ya'la")
GRADED = re.compile(r"Bukhari|Muslim\b|sahih|hasan|authentic|graded", re.I)
ARABIC = re.compile(r"[\u0600-\u06ff\ufb50-\ufdff\ufe70-\ufefe]+")

def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    x, y = sorted((lum(a), lum(b)))
    return (y + 0.05) / (x + 0.05)

class Problem(Exception):
    pass

def load(surah, name):
    p = ROOT / "sources" / f"{surah:03d}" / f"{name}.json"
    if not p.exists():
        flag = "--verses " if name in ("saheeh", "uthmani") else ""
        raise Problem(f"no {p.relative_to(ROOT)}. Run: python3 tools/fetch.py {flag}{surah}")
    return json.loads(p.read_text(encoding="utf-8"))

def norm(t):
    """Compare wording only: ignore Arabic script, spacing and quote style."""
    t = ARABIC.sub(" ", html.unescape(t))
    t = re.sub("[\u2018\u2019\u02bf\u02be`\u201c\u201d\"]", "'", t).replace("\u200c", " ")
    return re.sub(r"\s+", " ", t).strip()

@lru_cache(None)
def arabic(s):
    return {int(v["verse_key"].split(":")[1]): v["text_uthmani"].strip() for v in load(s, "uthmani")["verses"]}

@lru_cache(None)
def english(s):
    return {int(v["aya"]): (re.sub(r"\s*\[\d+\]", "", v["translation"]).strip(), v["footnotes"] or "")
            for v in load(s, "saheeh")["result"]}

@lru_cache(None)
def tafsir(s, name):
    d = load(s, name)
    return {a["ayah"]: norm(a["text"]) for a in (d if isinstance(d, list) else d["ayahs"])}

def verse(table, s, a):
    if a not in table(s):
        raise Problem(f"there is no verse {s}:{a}")
    return table(s)[a]

def passage(kind, s, a):
    if kind == "verse":
        return norm(verse(english, s, a)[0])
    if kind == "note":
        return norm(verse(english, s, a)[1])
    t = tafsir(s, kind)
    # Some tafsirs comment on a group of verses under the first of them.
    while a > 1 and not t.get(a):
        a -= 1
    return t.get(a, "")

EV = re.compile(r'(\w+) (\d+):(\d+)(?: "([^"]+)")?')

@lru_cache(None)
def surahs():
    """Number, short name and link of every surah that has a page, in order."""
    links = json.loads((ROOT / "pages.json").read_text(encoding="utf-8"))
    found = {}
    for f in sorted((ROOT / "content").glob("*.html")):
        n = str(int(f.name[:3]))
        if "poster" not in f.name and n in links:
            h1 = re.search(r"<h1>(.*?)</h1>", f.read_text(encoding="utf-8"), re.S)[1]
            found[int(n)] = (re.sub(r"<[^>]+>", "", h1).split(",")[0].strip(), links[n]["url"])
    return found

def navigate(body, n):
    """Add the bar at the top, the links before the sources, and an anchor on each section heading."""
    items = []
    def anchor(m):
        words = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m[3])).strip()
        items.append(f'<li><a href="#part-{len(items) + 1}">{words}</a></li>')
        return f'<{m[1]} id="part-{len(items)}"{m[2]}>{m[3]}</{m[1]}>'
    def section(m):
        # A section without an h2 is named by its first h3.
        tag, count = ("h2", 0) if "<h2" in m[0] else ("h3", 1)
        return re.sub(rf"<({tag})([^>]*)>(.*?)</{tag}>", anchor, m[0], count=count, flags=re.S)
    body = re.sub(r"<(section|footer)\b.*?</\1>", section, body, flags=re.S)
    def link(k, word, arrow):
        if k not in surahs():
            return ""
        name, url = surahs()[k]
        text = f'<span><small>{word}</small> {k}. {name}</span>'
        mark = f'<i aria-hidden="true">{arrow}</i>'
        return f'<a class="nav{word.lower()}" href="{url}">{mark + text if word == "Previous" else text + mark}</a>'
    near = link(n - 1, "Previous", "←") + link(n + 1, "Next", "→")
    top = (f'<nav class="navtop" id="top" aria-label="Surah by Surah"><a href="{INDEX}">All surahs</a>'
           f'<details><summary>On this page</summary><ul>{"".join(items)}</ul></details><div class="navpair">{near}</div></nav>\n')
    end = (f'<nav class="navend" aria-label="More surahs"><div class="navpair">{near}</div>'
           f'<p><a href="{INDEX}">All surahs</a><a href="#top">Back to top</a></p></nav>\n')
    return top + body.replace("<footer", end + "<footer", 1)

class Page:
    def __init__(self, path):
        self.path, self.errors, self.rows = path, [], []
        raw = path.read_text(encoding="utf-8")
        m = re.match(r"<!--(\{.*?\})-->\s*", raw, re.S)
        if not m:
            sys.exit(f"{path.name}: must start with <!--{{ settings }}-->")
        self.meta, self.body = json.loads(m[1]), raw[m.end():]
        # List a tafsir under Sources only if this page uses it.
        for kind, listed, instead in ((r"wahidi", " and <b>Al-Wahidi, Asbab al-Nuzul:</b> English files", ": English file"),
                                      (r"maarif", " and <b>Ma'arif al-Qur'an</b>, Mufti Muhammad Shafi:", ":")):
            if not re.search(rf"\b{kind} \d+:\d+", self.body):
                self.body = self.body.replace(listed, instead)

    def evidence(self, spec, where):
        found = EV.findall(spec)
        if not found:
            raise Problem("no evidence given")
        for kind, s, a, text in found:
            s, a = int(s), int(a)
            if kind not in NAMES:
                raise Problem(f"unknown source '{kind}'")
            if kind != "verse" and not text:
                raise Problem(f"{kind} {s}:{a} needs the supporting words in quotes")
            p = passage(kind, s, a)
            if text and norm(text) not in p:
                raise Problem(f'{kind} {s}:{a} does not contain "{text}"')
            i = p.find(norm(text)) if text else 0
            self.rows.append((where, NAMES[kind], f"{s}:{a}", p[max(0, i - 120):i + len(text or p) + 160]))
        return found

    def macro(self, m):
        name, _, rest = m[1].partition(" ")
        esc = lambda t: html.escape(t, quote=False)
        try:
            ref = re.match(r"(\d+):(\d+)", rest)
            s, a = (int(ref[1]), int(ref[2])) if ref else (0, 0)
            if name == "ar":
                # Keep pause marks attached to their word when a line wraps.
                t = re.sub(" (?=[\u06d6-\u06dc])", "\u00a0", verse(arabic, s, a))
                return t.replace("\u06de ", "\u06de\u00a0")
            if name == "tr":
                return esc(verse(english, s, a)[0])
            if name == "ex":
                t = re.search(r'"(.+)"', rest)[1]
                if t not in verse(english, s, a)[0]:
                    raise Problem(f'{s}:{a} does not contain "{t}"')
                return ("… " if t[0].islower() else "") + esc(t) + ("" if t[-1] in ".?!" else "\u00a0…")
            if name == "quote":
                k = self.evidence(rest, self.context(m))
                return "“" + esc(k[0][3]) + "”"
            if name in ("cite", "proof"):
                label, _, spec = rest.partition("||")
                self.evidence(spec, self.context(m))
                return f'<span class="src">{label.strip()}</span>' if name == "cite" else ""
            raise Problem(f"unknown macro '{name}'")
        except Problem as e:
            self.errors.append(f"line {self.body.count(chr(10), 0, m.start()) + 1}: [[{m[1][:60]}]] {e}")
            return ""

    def context(self, m):
        """The visible claim just before a citation, for the review report."""
        before = re.sub(r"\[\[(cite|proof) .*?\]\]", "\x00", self.body[:m.start()], flags=re.S)
        before = re.split(r"\x00|<section|<footer|<header", before)[-1]
        before = re.sub(r"\[\[ar .*?\]\]|<svg.*?</svg>", " ", before, flags=re.S)
        before = re.sub(r'\[\[(?:tr|ex|quote)[^\]"]*(?:"([^"]*)")?\]\]', lambda x: f'"{x[1]}"' if x[1] else "(verse)", before)
        return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]*>?|\[\[.*?\]\]", " ", before))).strip()[-320:]

    def lint(self):
        if 'class="src"' in self.body:
            self.errors.append('raw class="src" found: use [[cite label || evidence]]')
        low = re.sub(r"<[^>]+>", " ", self.body).lower()
        self.errors += [f'"{b}" is not allowed: state only what the sources support' for b in BANNED if b in low]
        if ARABIC.search(re.sub(r'<(\w+)[^>]*lang="ar"[^>]*>.*?</\1>', "", self.body.replace("\ufdfa", ""), flags=re.S)):
            self.errors.append('Arabic outside a lang="ar" element: use [[ar s:a]] for verses')
        for li in re.findall(r"<li>.*?</li>", "".join(re.findall(r'<ol class="les">.*?</ol>', self.body, re.S)), re.S):
            if "[[quote" not in li and "[[ex" not in li:
                self.errors.append("lesson without quoted evidence: " + re.sub(r"<[^>]+>|\[\[.*?\]\]", " ", li)[:60].strip())

        # Key places need the Quran, a tafsir, Al-Bukhari, Muslim, or a hadith whose stated grading is on the page.
        for sec in re.findall(r"<section.*?</section>", self.body, re.S):
            if not re.search(r'class="[^"]*ask|class="les"|<h2>The greatness', sec):
                continue
            for label in re.findall(r"\[\[cite (.*?)\|\|", sec, re.S):
                if COLLECTORS.search(label) and not GRADED.search(label):
                    self.errors.append(f'"{label.strip()}": in the opening quote, greatness, lessons and closing, use Al-Bukhari, '
                                       "Muslim, or a hadith the source grades sahih or hasan, and say so in the label")
        th = self.meta.get("theme", {})
        for a, b in [("#ffffff", "main"), ("#ffffff", "second"), ("#ffffff", "accent"), ("ink", "tint"), ("soft", "tint"),
                     ("accent", "tint"), ("inkNight", "night"), ("softNight", "tintNight"), ("linkNight", "tintNight")]:
            if th and (c := contrast(th.get(a, a), th[b])) < 4.5:
                self.errors.append(f"colours {a} on {b} are too hard to read (contrast {c:.1f}, needs 4.5)")

    def build(self):
        self.lint()
        # Macros end at the first ]] that closes them; verse excerpts may contain [single] brackets.
        body = re.sub(r"\[\[((?:[^\]]|\](?!\]))+)\]\]", self.macro, self.body)
        if "[[" in body:
            self.errors.append("unclosed macro")
        if self.errors:
            return False
        if self.meta.get("kind") == "poster":
            out = body
        else:
            css = (ROOT / "template/base.css").read_text()
            css = re.sub(r"\$(\w+)", lambda x: self.meta["theme"][x[1]], css) + self.meta.get("css", "")
            out = Template((ROOT / "template/base.html").read_text()).substitute(
                title=html.escape(self.meta["title"]), search=html.escape(self.meta["search"]), css=css, body=navigate(body, int(self.path.name[:3])))
        (ROOT / self.meta["out"]).write_text(out, encoding="utf-8")
        cell = lambda t: t.replace("|", "\\|")
        report = [f"# Evidence for {self.meta['title']}", "",
                  "Built by tools/build.py. The build confirms that each passage is in the source. "
                  "It cannot judge whether the claim is a fair reading of it, so please check that here.", "",
                  "| Claim on the page | Source | Passage |", "|---|---|---|"]
        report += [f"| {cell(c)} | {n} {r} | {cell(p)} |" for c, n, r, p in self.rows]
        (ROOT / "review" / (Path(self.meta["out"]).stem + ".md")).write_text("\n".join(report) + "\n", encoding="utf-8")
        return True

def pdf(page):
    src = ROOT / page.meta["out"]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([CHROME, "--headless", "--disable-gpu", f"--user-data-dir={tmp}", "--virtual-time-budget=9000",
                        "--no-pdf-header-footer", f"--print-to-pdf={src.with_suffix('.pdf')}", src.as_uri()],
                       check=True, capture_output=True, timeout=60)
    pages = len(re.findall(rb"/Type\s*/Page\b", src.with_suffix(".pdf").read_bytes()))
    if pages != 1:
        page.errors.append(f"the PDF has {pages} pages, so the content overflows: shorten the text")

def main(args):
    want = [a for a in args if not a.startswith("--")]
    files = [f for f in sorted((ROOT / "content").glob("*.html")) if not want or any(w in f.name for w in want)]
    if not files:
        sys.exit("no matching files in content/")
    failed = False
    for f in files:
        p = Page(f)
        ok = p.build()
        print(f"{'ok  ' if ok else 'FAIL'} {f.name}" + (f" -> {p.meta['out']} ({len(p.rows)} passages checked)" if ok else ""))
        if ok and "--pdf" in args and p.meta.get("kind") == "poster":
            pdf(p)
        for e in p.errors:
            print("     " + e)
        failed |= bool(p.errors)
    sys.exit(failed)

if __name__ == "__main__":
    main(sys.argv[1:])
