# How to write a surah page

Read this file and `template/example.py` first. Aim: a reader understands the surah's topic, lessons, history and the greatness of Allah from one illustrated page.

## Rules that must not be broken

1. **Evidence only.** Every claim rests on the Quran, a hadith reported in one of the tafsirs (name the collector), or a tafsir in `sources/`. No personal reflections, no "try this" advice, no general knowledge, even if you are sure it is right. If the sources don't say it, leave it out.
2. **The evidence must support the sentence beside it**, not only contain similar words. The build checks wording; you check meaning.
3. **Never retype scripture.** Use the macros. Never shorten a verse so that its meaning changes.
4. **State weakness.** If a source calls a report weak, odd or Isra'iliyyat, say so on the page or leave the report out. Prefer Al-Bukhari, Muslim and reports graded sahih or hasan. A report whose grading isn't stated (unless it is in Al-Bukhari or Muslim) is never used in the header, facts, `ASK`, "The greatness of Allah", the lessons or the closing. Elsewhere it may appear only if its collector is named and the page says no grading is given.
5. **Differences of opinion** are shown as differences, with who said what. Where scholars disagree on a legal ruling, summarise neutrally and don't issue a ruling.
6. **Allah's attributes:** use the wording of the sources. Don't reinterpret, explain how, or compare Him to creation.
7. **Makkan or Madinan** only if a source in `sources/` says it, with evidence.
8. **Sensitive passages** (fighting, punishment, other faiths, women, slavery): give the context the tafsir gives, accurately and calmly. No modern politics, no softening that the source doesn't support.
9. **Named people:** don't name a Companion as the one blamed in a report unless the source grades it authentic.
10. Write ﷺ after the Prophet's name or title. Plain English, short sentences, no em dashes, British spelling outside quotations. Explain Arabic terms. In our own wording use Arabic names for prophets and other people (Musa, 'Isa, Ibrahim, Nuh, Lut, Jibril), except Pharaoh. Leave quoted translations as they are.
11. **Art:** simple flat inline SVG of objects, places, patterns or nature from the surah. No people, faces, animals, angels, prophets, or pictures of Allah, Paradise or Hell as if real. Each page needs its own idea and its own colours, not a copy of another surah's.

## Steps

1. `python3 tools/show.py en,mukhtasar,wahidi 78`, then `kathir` and `maarif`. For long surahs read `en,mukhtasar` in full, then read kathir and maarif for the passages you will use (`show.py kathir 2:255-257`, `show.py find "some words" kathir 2`). Never cite a passage you haven't read in context. Source files can be misfiled (`082/maarif.json` holds commentary on surah 81 under 82:1, and `015/maarif.json` holds 14:48-52 under 15:1), so make sure a passage is about your verse.
2. Write a Python draft in your scratch folder like `template/example.py` (`sys.path.insert(0,"tools")`, run from the project root), using `tools/blocks.py`. It writes `content/NNN-slug.html`.
3. `python3 tools/build.py NNN` (the number, so only your page is built). Fix every failure by correcting the claim or finding the right passage, not by weakening the check.
4. `tools/preview.sh SCRATCH slug`, then look at `slug-top.png` and the numbered pieces. Overflow must be 0. Header art must not cover text or end in a hard cut edge. Fix what looks wrong.
5. Read `review/slug.md` once: does each passage really support its claim?

## Shape of a page

`HEAD` (Arabic name, "Name, meaning", one-line summary, art) → `FACTS` (4; prefer real facts, don't pad) → `ASK` (one striking quotation) → the verses → sections suited to the surah → `T` "The greatness of Allah" → `L` (exactly five lessons) → `X` "Where the Quran connects" (4 verses from other surahs) → closing (`KEY`, or a dua) → `F` footer.

- **Up to about 12 verses:** every verse, grouped with `G` and `V`.
- **13 to 60 verses:** `MAP` outline of the whole surah (4 to 8 parts, covering every verse range), then the 5 to 8 key verses with `G`/`V`.
- **Longer:** `MAP` with 6 to 12 parts covering the whole surah, 6 to 9 key verses, the main stories as `SC` scenes, main rulings or themes with `T`, `DUO` or `D`.
- Add `MAPCSS` to the page's css when you use `MAP`.
- Useful extras: `SC` story scenes, `DUO` comparison, `D` definitions in pairs inside `<section class="two">`, small custom CSS for one visual that explains the surah (see `.ways` and `.all` in the example).
- Vary the middle to fit the surah. Say plainly what is Quran and what is a later report.
- Colours: `TH()` takes 14 hex values in the order in `blocks.py`. `main`, `second`, `accent` carry white text. The build rejects low contrast.
- With `HEAD(..., cls=' class="door"')` the art sits on the bottom edge and wide shapes bleed across the page behind the title, so keep them low.

## Do not

Change anything in `tools/`, `template/`, `README.md` or another surah's files. Don't commit, publish or create artifacts. Don't start other agents. Don't fetch from the web: all sources are already in `sources/`.

## Report back (under 150 words per batch)

For each surah: built or not, passages checked, overflow result, what you left out and why, and anything a scholar should look at.
