# AGENTS.md — Psychology of Intelligence Analysis (EN → UK EPUB)

Instructions for any agent working on this project. Read fully before touching files.

## 1. Goal

Turn Richards J. Heuer, Jr., *Psychology of Intelligence Analysis* (CIA Center for the Study of Intelligence, 1999; the book's own front matter allows copying for educational, non-commercial purposes) into a **clean Ukrainian EPUB** that preserves the book's structure.

The user communicates in **Ukrainian**. Reply to the user in Ukrainian; keep file names, code and this file in English.

Deliverables, in order of priority:

1. A clean English Markdown source split by chapter (`en/chNN.md`).
2. A Ukrainian translation per chapter (`uk/chNN.md`).
3. Assembled EPUBs: English (`book_en.epub`) and Ukrainian (`book_uk.epub`) with a generated table of contents.

## 2. Source file

- `Pyschology-of-Intelligence-Analysis.docx` (note the typo in the file name: *Pyschology*; do not "fix" it when referencing the upload).
- It is a **DOCX produced by automatic PDF→DOCX conversion**, not a native Word document. It carries conversion artifacts (section 3). It is ~67,000 words, 14 chapters plus front matter, and contains ~128 embedded images.
- Never `cat` the DOCX. Extract text with `extract-text <file>` (markdown output) or `pandoc <file> -t markdown --wrap=none`. Extract images with `unzip` from `word/media/` or `pandoc --extract-media=media`.
- Treat the original upload as read-only. Work on copies.

## 3. Known artifacts in the source (fix all of these in the English cleanup step)

| Artifact | Example | Fix |
|---|---|---|
| Line-break hyphenation left inside words | `spe-cific`, `con-strued`, `fac-tual`, `in-formation` | Join. **But keep real hyphens** (`short-term`, `long-term`, `mind-set`, `two-digit`, `Sino-Soviet`). Decide with a word list plus context; when unsure, check whether the joined form is a normal English word. Log ambiguous cases. |
| Bold/italic split per word | `**Memory:**** ****How**** ****Do**` | Merge adjacent runs: collapse `****` / `** **` sequences into a single span. |
| Whole-word spacing glitches in italics/bold | `*Human** **Information** **Processing** *` | Same merge; remove the stray spaces inside markers. |
| Paragraphs broken by page breaks | a sentence stops, a blank line, then continues with lowercase | Join when the previous block does not end in sentence punctuation and the next starts lowercase. |
| Footnotes inlined as list items in the body | `\t- A. D. deGroot, ...` appearing mid-text | Move to real footnotes (`[^n]`); keep the original footnote number. |
| Footnote markers glued to words or turned into links | `discussed [below.**33**](https://below.33/)`, `memory.34`, `...(LTM).30` | Remove the fake link; convert to `[^33]` etc. |
| Printed page numbers and running headers | stray numbers, "CENTER for the STUDY of INTELLIGENCE" | Remove. |
| TOC as tab-separated text with page numbers | `Chapter 3: Memory ...\t17` | Drop and regenerate the TOC in the EPUB (`pandoc --toc`). |
| Inconsistent chapter headings | `# Chapter 2` with the title missing or in a bold paragraph | See chapter map below. Normalize to `# Chapter N. Title`. |
| Headings of level 4 demoted to run-in text | `#### Getting Information Into and Out of Long-Term Memory. It used` | Split the run-in heading from the paragraph. Run-in bold-italic heads (`***Title.*** text`) can stay run-in; just clean them. |
| OCR typos | `Tings That Influence` (should be *Things*) | Fix obvious typos, log each fix. |
| Front-matter boilerplate | text about "two-sided printing", PDF distribution | Remove from the book body; may be kept in a short colophon. |

## 4. Chapter map

Use the titles below as the ground truth, not the headings found in the converted file.

Front matter: Author's Preface, Foreword (Douglas MacEachin), Introduction (Jack Davis, "Improving Intelligence Analysis at CIA: Dick Heuer's Contribution").

| Part | Ch | Title |
|---|---|---|
| I — Our Mental Machinery | 1 | Thinking About Thinking |
| | 2 | Perception: Why Can't We See What Is There To Be Seen? |
| | 3 | Memory: How Do We Remember What We Know? |
| II — Tools for Thinking | 4 | Strategies for Analytical Judgment: Transcending the Limits of Incomplete Information |
| | 5 | Do You Really Need More Information? |
| | 6 | Keeping an Open Mind |
| | 7 | Structuring Analytical Problems |
| | 8 | Analysis of Competing Hypotheses |
| III — Cognitive Biases | 9 | What Are Cognitive Biases? |
| | 10 | Biases in Evaluation of Evidence |
| | 11 | Biases in Perception of Cause and Effect |
| | 12 | Biases in Estimating Probabilities |
| | 13 | Hindsight Biases in Evaluation of Intelligence Reporting |
| IV — Conclusions | 14 | Improving Intelligence Analysis |

Heading anomalies observed in the converted file: chapters 2, 3, 5, 8, 10, 11, 12, 13 have a bare `# Chapter N` with the title elsewhere; chapters 4 and 9 have **no** chapter heading at all (the chapter opens directly under the Part heading, with the title only as a bold paragraph); chapters 1, 6, 7, 14 have title and number in one heading. Locate chapter boundaries by title text, then verify by reading the first and last paragraph of each chunk.

## 5. Pipeline

Do the steps in order. Do not skip step 1: translating dirty text produces broken sentences.

1. **Clean (deterministic, scripted).** Use Python/regex, not an LLM, for cleanup, so the text is never silently rewritten. Output `en/chNN.md`. Produce a short `cleanup_log.md` listing ambiguous hyphen joins and typo fixes for the user to review.
2. **Split** by chapter using the map in section 4. Front matter goes to `en/front.md`.
3. **Images.** Extract to `media/`. Match each image to its figure by the reference in the text ("Figure 1", "Figure 4", …). Insert as `![Figure N. caption](../media/imageK.ext)`. The book has only a handful of real figures (Figures 1–6 are referenced in chapters 2–6, more may follow); the large image count is probably mostly conversion artifacts (decorations, line art, page fragments). Do not blindly embed all 128. View candidates before embedding.
4. **Build English EPUB** (`pandoc en/*.md -o book_en.epub --toc`). Open it and check structure before going on.
5. **Translate** chapter by chapter into `uk/chNN.md` (section 6). Translate in chunks of about 1,500–2,500 words, split on paragraph boundaries, never mid-paragraph. Keep the glossary in every chunk's context.
6. **Verify** each chapter (section 7).
7. **Build Ukrainian EPUB** (`pandoc uk/*.md -o book_uk.epub --toc --metadata lang=uk`).

Tooling known to work: `pandoc` (available in the sandbox), `extract-text`. Calibre (`ebook-convert`) and Sigil are optional, for the user's manual review. Network access may be disabled; do not depend on pip/npm installs.

## 6. Translation rules (English → Ukrainian)

**Register.** Scholarly-popular, clear, neutral. This is a book for practitioners, not a legal document: avoid heavy bureaucratic phrasing («здійснювати», «у випадку», «відповідно до»), avoid calques where a natural Ukrainian construction exists. Keep the author's first-person voice ("I", «я») where it appears.

**Fidelity.** Translate everything. Never summarize, shorten, merge paragraphs, or skip passages. Do not add commentary inside the text. If an explanation is unavoidable (untranslatable pun, mnemonic, culture-specific reference), add it as an italic translator's note in square brackets: `*[Прим. пер.: …]*`.

**Structure.** Preserve headings and their levels, italics, bold, lists, epigraphs, and the `***Run-in heading.***` pattern. Keep footnote numbering identical to the source (`[^30]`…). Cross-references to chapters ("Chapter 7") become «розділ 7» with the Ukrainian title in quotes: «Структурування аналітичних проблем».

**Footnotes/citations.** Keep bibliographic data in the original language and format. You may translate connecting words ("cited by" → «цит. за»). Do not invent or "correct" citations.

**Proper names.** Transliterate people per standard Ukrainian practice (Heuer → Хоєр, Kent → Кент, Tito → Тіто). Keep English titles of cited works in italics. Organizations: CIA → ЦРУ, Directorate of Intelligence → Директорат розвідки (first mention may add the English in parentheses).

**Numbers/units.** Keep the numerals as in the source. Use Ukrainian formatting for decimals (comma) only inside translated prose, not inside quoted data tables.

**Typography.** Use the Ukrainian apostrophe `'` consistently (the same character throughout the project), «ялинки» for quotes, an em dash with spaces for dashes.

### Glossary (authoritative; extend, never silently diverge)

When a term is added or changed, record it in `glossary.md` and apply it to **all** chapters.

| English | Ukrainian |
|---|---|
| intelligence analysis | розвідувальний аналіз |
| intelligence analyst / analyst | розвідувальний аналітик / аналітик |
| mind-set | ментальна установка |
| mental rut | ментальна колія |
| schema (pl. schemata) | схема (pl. схеми) |
| sensory information storage (SIS) | сенсорне сховище інформації (ССІ) |
| short-term memory (STM) | короткочасна пам'ять (КЧП) |
| long-term memory (LTM) | довготривала пам'ять (ДП) |
| working memory | робоча пам'ять |
| retrieval / recall | вилучення / відтворення (з пам'яті) |
| maintenance rehearsal | підтримувальне повторення |
| depth of processing | глибина обробки |
| rote learning | механічне завчання |
| assimilation | асиміляція |
| mnemonic device | мнемонічний засіб |
| chunk | блок |
| externalizing the problem | екстерналізація проблеми |
| hardening of the categories | затвердіння категорій |
| selective perception | вибіркове сприйняття |
| satisficing | задоволення мінімально прийнятним (залишити «satisficing» у дужках при першій появі) |
| Analysis of Competing Hypotheses (ACH) | аналіз конкуруючих гіпотез (АКГ) |
| hypothesis / disconfirm | гіпотеза / спростувати |
| cognitive bias | когнітивне упередження |
| hindsight bias | упередження заднім числом |
| mirror-imaging | дзеркальна проєкція (mirror-imaging) |
| denial and deception | приховування й дезінформація |
| mosaic theory | мозаїчна теорія |

Terms not yet fixed (decide on first occurrence, then add to the glossary): availability heuristic, anchoring, base rate, confirmation bias, diagnosticity, evidence/information, estimate vs. forecast (use «оцінка» for *estimate*, «прогноз» for *forecast*), "conceptually driven" vs. "data-driven" analysis.

## 7. Verification checklist (every chapter, before marking done)

- [ ] **Completeness.** Paragraph count of `uk/chNN.md` equals that of `en/chNN.md`. Word-count ratio UK/EN is roughly 0.85–1.15 (Ukrainian in characters is longer than English; in words it is similar). Flag any chunk outside the range and re-translate it.
- [ ] **Headings** match the source in number and level.
- [ ] **Footnotes**: every `[^n]` reference has a definition and vice versa; numbering matches the source.
- [ ] **Glossary** terms are used consistently (grep for the English-derived variants and alternatives).
- [ ] **No leftovers**: no untranslated English sentences (except titles in citations), no stray `****`, no page numbers, no hyphenation artifacts.
- [ ] **Build test**: `pandoc` converts the file with no warnings; the EPUB opens and shows headings, TOC links and footnotes.

If a check fails, fix it and record what changed in `progress.md`.

## 8. Project layout

```
/AGENTS.md
/Pyschology-of-Intelligence-Analysis.pdf           (local, read-only)
/en/front.md, ch01.md … ch14.md
/uk/front.md, ch01.md … ch14.md
/media/                  extracted figures
/markdown_uk/            tracked Ukrainian Markdown copies and their figures
/epub_uk/                tracked finished Ukrainian EPUB files
/glossary.md             authoritative term list (extends section 6)
/cleanup_log.md          hyphen joins and typo fixes needing review
/progress.md             status per chapter (cleaned / translated / verified)
/book_en.epub, /book_uk.epub (future assembled books)
```

## 9. Current status

- **Chapter 3 (Memory) is complete.** Its finished Ukrainian EPUB is
  `epub_uk/chapter03_uk.epub`. The accepted Ukrainian text has been recovered
  from the EPUB without retranslating it and is tracked as
  `markdown_uk/ch03.md`. Use it as a style and terminology reference. The
  canonical `en/ch03.md` and `uk/ch03.md` paths are still absent.
- **Chapter 4 (Strategies for Analytical Judgment) is complete.** Its finished
  Ukrainian EPUB is `epub_uk/chapter04_uk.epub`. The user accepted its natural
  UK/EN word-count ratio of 0.810 after review found no omitted passage. The
  accepted Ukrainian text and Figure 4 have been recovered without
  retranslating and are tracked as `markdown_uk/ch04.md` and
  `markdown_uk/media/figure04.gif`. The canonical `en/ch04.md` and
  `uk/ch04.md` paths are still absent.
- **Chapter 5 (Do You Really Need More Information?) is complete and
  verified.** Its finished Ukrainian EPUB is
  `epub_uk/chapter05_uk.epub`; the tracked Ukrainian Markdown and Figure 5 are
  `markdown_uk/ch05.md` and `markdown_uk/media/figure05.png`. Its reviewed
  UK/EN word-count ratio is 0.801 and character-count ratio is 0.905; aligned
  review found no omitted passage. The local working tree may also contain
  ignored canonical files `en/ch05.md` and `uk/ch05.md`.
- Recovered Markdown for Chapters 3–5 and its media live in `markdown_uk/`.
  Recovery and verification tools live locally in ignored `tools/`.
- The available source is currently
  `Pyschology-of-Intelligence-Analysis.pdf` in the repository root, not the
  DOCX described above. The user approved continuing from the PDF. The PDF is
  ignored by Git. On a fresh machine download the official source from
  `https://www.cia.gov/resources/csi/static/Pyschology-of-Intelligence-Analysis.pdf`.
  Expected SHA-256:
  `bc703f2140e39e14e277c1277a84055a2529161f90db6633136f5457b6c60849`.
- The user has read chapters 1–2 in English.
- **Work is paused. Do not start cleaning or translating another chapter until
  the user explicitly asks to continue.** When instructed, continue in book
  order from Chapter 6 unless the user selects a different chapter.

## 10. Working rules

- **Before starting or resuming any project work, check completed translations**
  in `en/`, `uk/`, `markdown_uk/`, and `epub_uk/`, and read `progress.md`.
  Verify the corresponding files and their actual completion status rather
  than relying only on the status summary in this file, which may be stale.
  Continue from the first unfinished chapter unless the user chooses another;
  never retranslate or overwrite an existing accepted translation.
- **After finishing each chapter translation, update both `README.md` and
  `markdown_uk/README.md` before committing or publishing.** Add the new
  chapter and links to its tracked Markdown and finished EPUB where available;
  accurately note outstanding verification or missing assets. Check the
  listed files exist, and do not describe an unfinished EPUB as complete.
- Prefer scripts over manual edits for anything repeated; keep the scripts (`tools/`) so the cleanup is reproducible.
- Git publishing policy: track only `.gitignore`, `README.md`, `AGENTS.md`,
  finished EPUB files under `epub_uk/`, Ukrainian Markdown under
  `markdown_uk/`, and media under `markdown_uk/media/`. Keep source files,
  canonical working Markdown, logs, progress files, glossaries, scripts,
  caches, and temporary build artifacts local and ignored.
- Every chapter requires both `en/chNN.md` and `uk/chNN.md`. A finished EPUB
  does not replace these source files, and no chapter may be marked fully
  complete while either Markdown file is missing.
- Do not rewrite the author's text "for clarity". Fidelity beats polish.
- Never claim a chapter is verified unless every item in section 7 was actually checked.
- Ask the user only for decisions that change outcomes (term choice with real ambiguity, whether to embed ambiguous images). Otherwise decide, log the decision in `progress.md`, and continue.
- Copyright notice: the source is a CIA publication whose own front matter permits copying by non-governmental organizations for educational purposes and forbids commercial use. Keep the output non-commercial and keep the original attribution (author, publisher, year) in the colophon.
