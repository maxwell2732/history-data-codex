<div align="center">

# History Data Codex

**Historical statistics from Chinese and Japanese archival scans**

**Chen Zhu (朱晨)** · China Agricultural University · 遗传社科研究 · [@maxwell2732](https://github.com/maxwell2732)

[![中文版](https://img.shields.io/badge/语言-简体中文-963E31?style=for-the-badge)](README.md)
[![Codex Skill](https://img.shields.io/badge/Codex_Skill-mantie-263D50?style=for-the-badge)](.agents/skills/mantie/SKILL.md)
[![MIT License](https://img.shields.io/badge/License-MIT-37766B?style=for-the-badge)](LICENSE)

</div>

A Codex skill for quantitative economic historians working with scanned censuses, agricultural surveys, and county statistical yearbooks. Each observation keeps its place name, category, unit, and qualifications alongside the transcribed figure and a location in the source.

If this skill helped you work with archival sources, give it a ⭐ Star on the [project page](https://github.com/maxwell2732/history-data-codex). To adapt the workflow to your sources, [fork the repository](https://github.com/maxwell2732/history-data-codex/fork) and clone your copy.

When publishing a paper or sharing a dataset, please credit the tool in your methods section or data documentation. You can use this sentence directly.

> We used [History Data Codex](https://github.com/maxwell2732/history-data-codex) (the mantie skill), developed by Chen Zhu (朱晨), to transcribe statistical tables from archival sources.

## Reading the plate · How 五 becomes an observation

The two views show the household table in the first volume of *Mantetsu Survey Reports, First Series* (《满铁调查报告（第一辑）》). It is page 55 in the PDF reader and page 三一 (31) in the collected edition. Select either image to open it at full resolution.

| Original scan | Grid overlay on the same page |
| :---: | :---: |
| [![Vertical historical table with settlement names across the top and household categories on the right](image/page_gray.png)](image/page_gray.png) | [![Colored horizontal and vertical lines over the printed table boundaries](image/overlay.png)](image/overlay.png) |

Find 車陸 in the top row of the scan. Follow its column down to the row labeled 滿洲人 on the right. The intersection contains 五. The overlay helps locate the cell, while the nested headings identify the reported category and establish that the count is in households. The original labels remain available alongside the interpretation.

| PDF page | Settlement as printed | Measure | Category as printed | Transcription | Value | Unit |
| ---: | --- | --- | --- | :---: | ---: | --- |
| 55 | 車陸 | Household count | 滿洲人 | 五 | 5 | households |

## Getting started

1. **Star and fork the repository (recommended).** On the [project page](https://github.com/maxwell2732/history-data-codex), select **Star** to support the project, then [Fork](https://github.com/maxwell2732/history-data-codex/fork) to create a copy in your GitHub account.
2. Clone your fork and open its root in a Codex session with image input. You can also clone the original repository directly.
3. Place the source PDF in `data/raw/`. The rendering and archiving tools require Python and PyMuPDF. Install the dependency with `python -m pip install pymupdf`.
4. Use the prompt below. Open the resulting CSV or its matching source note in `data/csv/`.

> Use $mantie to extract the household and population table beginning on PDF reader page 55 of data/raw/满铁调查报告 （第一辑）1.pdf. Find the end of the table and record one measure per settlement per row. Preserve the original text, units, page references, and unresolved readings. Export the CSV and its source note.

## Visual transcription

| View | Procedure | Decision in this example |
| --- | --- | --- |
| Full page and neighboring pages | PyMuPDF renders the scans. The multimodal model in Codex reads the images to determine reading order, heading hierarchy, and how pages connect. | Page 55 reports households. Page 56 reports population for the same eight settlements. Joining the measures by settlement avoids doubling the settlement count. |
| Rows and columns with headings | Follow the rulings to connect each value with its unit, category, and subtotal. Widen the crop when a boundary cuts through a number. | The historical heading 日本人 spans 內地人, 朝鮮人, and their subtotal 計. Adding all three would double-count the subtotal. |
| Individual cell and marginal notes | Enlarge damaged characters and compare glyphs on the same page. Keep the transcription, normalized value, and qualifications in separate fields. | 二五｜二六 denotes a range of 25–26 households. On the population page, 女ノミ二四 gives 24 people with the qualification “women only.” |

The rendering helper reports the PNG crop coordinates, DPI, and full-page dimensions. Coordinates start at the top left of the displayed page. The overlay illustrates how to inspect alignment. If a sum disagrees with the printed total, revisit headings, missing entries, and the original figures. Preserve both the printed total and the calculation. Record alternatives for damaged characters. Repeated views by one model constitute one reading. Independent review can refer back to the original cell. [Review and evaluation guide (Chinese)](.agents/skills/mantie/references/review.md)

## Files and numbering

| Location | Contents |
| --- | --- |
| `data/raw/` | Source PDFs named by title, volume, and edition where needed. |
| `data/csv/` | One UTF-8 CSV with BOM and a matching Markdown source note per export. |
| `image/` | The two illustrations displayed in this README. |

Filenames contain the **export date, book title, sequence for that book and day, PDF pages, and table title**. A paired export looks like this:

```text
2026-12-06-满铁调查报告 （第一辑）1-001-p0055-0056-户数人口一览表.csv
2026-12-06-满铁调查报告 （第一辑）1-001-p0055-0056-户数人口一览表.md
```

Numbering starts at `001` and continues after the highest existing number for the same book and day. Filenames use one-based PDF reader pages. The source note also records printed page labels, discontiguous page spans, the PDF's SHA-256, file links, observation count, and review status. It locates the table as a whole. Cell-level review requires coordinates in the CSV or accompanying evidence. Git ignores source PDFs, research CSVs, and local source notes in the data directories.

<details>
<summary><b>Archive an existing CSV and generate its source note</b></summary>

```powershell
python .agents/skills/mantie/scripts/publish_csv.py "户数人口一览表.csv" "data/raw/满铁调查报告 （第一辑）1.pdf" --title "户数人口一览表" --pages 55-56 --printed "三一、三二" --note "Model transcription pending independent review"
```

</details>

## Prompts for research tasks

**Turn the contents into a page-by-page index**

> Use $mantie to read the contents of volume 1 of *Mantetsu Survey Reports, First Series*, then check each scanned page and export the volume index as a CSV in `data/csv/`. Use one row per PDF reader page, starting at 1, including the title page, preface, and blank pages. Use these columns in order: PDF page, printed page in the collected edition, section, printed page verification status, page description, source PDF, table title, and table description. Use the section titles from the contents and transcribe printed page labels as shown. Leave the printed page field empty on unnumbered pages and mark their status “unnumbered.” Mark ambiguous readings “needs review.” For each table, record its printed title and briefly describe what it measures and for whom or where. Mark continuation pages and leave the final two fields empty on pages without tables.

**Join a continuation table**

> Use $mantie to read the county agricultural table beginning on page 80 of this yearbook. Check county names, years, and units on each page. Join measures by county and year, and preserve the printed spelling of uncertain place names.

**Investigate discrepancies**

> Use $mantie to check rows where the CSV components disagree with a printed total. Identify missing entries, duplicated subtotals, and discrepancies in the book. Save a newly numbered version and list the cells that need human review.

**Prepare an independent review**

> Use $mantie to assemble unresolved cells with transcriptions, alternative readings, PDF pages, and pixel locations for a second researcher. Identify the observations still awaiting a decision.
