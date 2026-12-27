# Surah by Surah

The Quran in 114 illustrated pages, one per surah, built from checked sources.

## The rule

Every claim must rest on the Quran, a hadith reported in the tafsir with its collector named, or a recognised Sunni
tafsir. No personal reflections. If a grading or weakness is mentioned in the source, state it on the page.

## Add a surah

1. `python3 tools/fetch.py 114` downloads its sources into `sources/114/`.
2. Copy `template/new-surah.html` to `content/114-an-nas.html` and fill it in. The finished surahs in `content/` show every kind of section.
3. `python3 tools/build.py an-nas` checks it and writes `an-nas.html`.
4. Read `review/an-nas.md`. It puts each claim beside its passage.

`python3 tools/build.py --pdf` also exports posters. Edit files in `content/`, never the built pages.

## Other tools

| Command | What it does |
|---|---|
| `python3 tools/status.py` | Lists the surahs that are written, still to do, or have no private page yet |
| `python3 tools/show.py` | Reads or searches the sources by verse |
| `python3 tools/index.py` | Writes `index.html`, which links every surah in `pages.json` |
| `python3 tools/site.py` | Writes `dist/`, the public website, with the pages linked to each other. Netlify publishes this folder |
| `tools/preview.sh` | Takes desktop and phone pictures of a page |

`pages.json` holds the link of each surah's private page. The build uses it for the previous and next
links, and makes the "On this page" menu from each page's headings, so don't write navigation by hand. `tools/WRITING.md` has the full writing rules, and
`tools/blocks.py` with `template/example.py` shows a quicker way to write a page. `FOR-A-SCHOLAR.md` lists the points
that most need a scholar's check.

## Macros

| Write | Result |
|---|---|
| `[[ar 1:2]]` | Arabic verse from the source file. Use inside a `lang="ar"` element. |
| `[[tr 1:2]]` | Saheeh International translation of the verse |
| `[[ex 12:87 "despair not of relief from Allāh"]]` | Part of a verse, with "…" where it is cut |
| `[[quote kathir 1:6 "exact words"]]` | A quotation in quote marks |
| `[[cite Ibn Kathir 1:6 \|\| kathir 1:6 "exact words"]]` | A visible source line, with its hidden evidence |
| `[[proof \|\| kathir 1:6 "exact words"]]` | Evidence only, nothing shown |

Write `||` without the backslashes. Separate several pieces of evidence with `;`. Sources: `kathir`, `maarif`,
`mukhtasar`, `wahidi`, `note` (Saheeh International footnotes) and `verse`.

## What the build checks

It stops if quoted words are not in the named source, a verse does not exist, a source line has no evidence, a lesson
has no quotation, Arabic appears outside a `lang="ar"` element, text is hard to read against its background, or a
hadith from a collection that needs grading is used without one in a key section.

It cannot tell whether a claim is a fair reading of its passage, notice a sentence that has no citation, or check the
short Arabic names typed by hand. It does not grade hadith. A person needs to check those, ideally a scholar.

Al-Mukhtasar and Al-Wahidi have no entry for some verses. Ibn Kathir often comments on a group of verses under the first
one, so the build looks back to the nearest earlier entry.
