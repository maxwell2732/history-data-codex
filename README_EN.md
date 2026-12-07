<div align="center">
  
[![DOI](https://zenodo.org/badge/github/1485603854.svg)](https://doi.org/10.5281/zenodo.24910440)
  
# History Data Codex

**Turn scanned Chinese and Japanese historical tables into traceable research data**

**Chen Zhu (朱晨)** · China Agricultural University · 遗传社科研究 · [@maxwell2732](https://github.com/maxwell2732)

[![中文版](https://img.shields.io/badge/语言-简体中文-963E31?style=for-the-badge)](README.md)
[![Codex Skill](https://img.shields.io/badge/Codex_Skill-mantie-263D50?style=for-the-badge)](.agents/skills/mantie/SKILL.md)
[![MIT License](https://img.shields.io/badge/License-MIT-37766B?style=for-the-badge)](LICENSE)

</div>

A Codex skill built for quantitative economic historians working with scanned censuses, agricultural surveys, and county statistical yearbooks. Every transcribed number stays tied to its place name, category, unit, marginal notes, and source page, so you can always trace a figure back to the original scan.

If this tool helps with your archival work, consider giving it a ⭐ Star on the [project page](https://github.com/maxwell2732/history-data-codex). If you plan to adapt the workflow to your own sources, [fork the repository](https://github.com/maxwell2732/history-data-codex/fork) first and clone your copy.

When publishing a paper or releasing a dataset built with this tool, please cite it in your methods section or data documentation—for example:

> We used [History Data Codex](https://github.com/maxwell2732/history-data-codex) (the mantie skill), developed by Chen Zhu (朱晨), to transcribe statistical tables from archival sources.

## Example: Turning a printed 五 into a row of data

Here is the household table from volume 1 of *Mantetsu Survey Reports, First Series* (《满铁调查报告（第一辑）》)—PDF reader page 55, printed page 三一 (31) in the collected edition. Click either image to view it at full resolution.

| Original scan | Grid overlay on the same page |
| :---: | :---: |
| [![Vertical historical table with settlement names across the top and household categories on the right](image/page_gray.png)](image/page_gray.png) | [![Colored horizontal and vertical lines over the printed table boundaries](image/overlay.png)](image/overlay.png) |

Start at 車陸 along the top of the scan and follow its column down to the row labeled 滿洲人 on the right; the cell reads 五. Using the grid overlay to check alignment and the two-level header on the right (戶數 → 滿洲人) to confirm both the unit and the category, that single character becomes a structured record with the original wording intact:

| PDF page | Settlement as printed | Measure | Category as printed | Transcription | Value | Unit |
| ---: | --- | --- | --- | :---: | ---: | --- |
| 55 | 車陸 | Household count | 滿洲人 | 五 | 5 | households |

## Getting started

1. **Star and fork the repository (recommended).** Visit the [project page](https://github.com/maxwell2732/history-data-codex), click **Star** to support the project, and [Fork](https://github.com/maxwell2732/history-data-codex/fork) a copy to your GitHub account.
2. **Open the workspace.** Clone your fork (or the original repo) and open its root directory in a Codex session with image input enabled.
3. **Add your source PDF and install PyMuPDF.** Place your scanned PDF in `data/raw/`. The rendering and archiving scripts require Python and PyMuPDF (`python -m pip install pymupdf`).
4. **Run an extraction.** Use the prompt below, then inspect the exported CSV and matching source note in `data/csv/`.

> Use $mantie to extract the household and population table beginning on PDF reader page 55 of data/raw/满铁调查报告 （第一辑）1.pdf. Find the end of the table and record one measure per settlement per row. Preserve the original text, units, page references, and unresolved readings. Export the CSV and its source note.

## How visual transcription works

| Scope | What happens | How it plays out here |
| --- | --- | --- |
| Full page & adjacent pages | PyMuPDF renders the scans so Codex's multimodal model can read the layout, establish reading order and header hierarchy, and see how continuation pages link up. | Page 55 lists households and page 56 lists population for the same eight settlements. Joining them by settlement name prevents counting 8 settlements as 16. |
| Rows, columns & headers | Follow the printed rulings to pair each number with its unit, nested header, and subtotal. If a crop cuts through a figure, widen the frame and re-read. | Under 日本人, the table lists 內地人, 朝鮮人, and their subtotal 計. Summing across all three rows would double-count the subtotal. |
| Individual cells & notes | Zoom in on damaged or faint glyphs, compare them against clearer characters on the same page, and store the raw text, normalized value, and notes in separate columns. | 二五｜二六 is recorded as a range of 25–26 households; on the population page, 女ノミ二四 becomes 24 people with the note "women only." |

The rendering script logs each PNG's DPI, full-page dimensions, and crop coordinates (measured from the top-left corner of the displayed page), while the grid overlay helps verify row and column alignment. When a recomputed sum does not match the printed total, the workflow checks headers, missing entries, and original figures—keeping both the printed total and the recomputed sum rather than silently overwriting either. For illegible characters, it records candidate readings or leaves the value blank. Keep in mind that zooming in multiple times with the same model still counts as a single reading; for publication-grade data, a second researcher can verify cells independently using the saved pixel coordinates. See the [review and evaluation guide (Chinese)](.agents/skills/mantie/references/review.md).

## Directory layout and file naming

| Path | Contents |
| --- | --- |
| `data/raw/` | Source PDFs, named by title, volume, and edition where needed. |
| `data/csv/` | Exported datasets—one UTF-8 CSV (with BOM) paired with a matching Markdown source note. |
| `image/` | The two sample figures shown in this README. |

Exports follow the naming pattern **date – book title – daily sequence – PDF page range – table title**, for example:

```text
2026-12-06-满铁调查报告 （第一辑）1-001-p0055-0056-户数人口一览表.csv
2026-12-06-满铁调查报告 （第一辑）1-001-p0055-0056-户数人口一览表.md
```

The sequence number starts at `001` and increments for each new export from the same book on the same day, while page spans in the filename always use 1-based PDF reader page numbers. The companion source note records printed page labels, discontiguous page ranges, the source PDF's SHA-256 hash, file links, row count, and review status. It documents provenance at the table level; for cell-by-cell verification, keep pixel coordinates in the CSV or accompanying review sheet. All raw PDFs, CSVs, and local source notes in the data directories are ignored by Git.

<details>
<summary><b>Already have a CSV? Archive it and generate a source note</b></summary>

```powershell
python .agents/skills/mantie/scripts/publish_csv.py "户数人口一览表.csv" "data/raw/满铁调查报告 （第一辑）1.pdf" --title "户数人口一览表" --pages 55-56 --printed "三一、三二" --note "Model transcription pending independent review"
```

</details>

## Example prompts for research tasks

**Build a page-by-page volume index**

> Use $mantie to read the contents of volume 1 of *Mantetsu Survey Reports, First Series*, then check each scanned page and export the volume index as a CSV in `data/csv/`. Use one row per PDF reader page, starting at 1, including the title page, preface, and blank pages. Use these columns in order: PDF page, printed page in the collected edition, section, printed page verification status, page description, source PDF, table title, and table description. Use the section titles from the contents and transcribe printed page labels as shown. Leave the printed page field empty on unnumbered pages and mark their status "unnumbered." Mark ambiguous readings "needs review." For each table, record its printed title and briefly describe what it measures and for whom or where. Mark continuation pages and leave the final two fields empty on pages without tables.

**Join a continuation table**

> Use $mantie to read the county agricultural table beginning on page 80 of this yearbook. Check county names, years, and units on each page. Join measures by county and year, and preserve the printed spelling of uncertain place names.

**Investigate sum discrepancies**

> Use $mantie to check rows where the CSV components disagree with a printed total. Identify missing entries, duplicated subtotals, and discrepancies in the book. Save a newly numbered version and list the cells that need human review.

**Prepare a review sheet**

> Use $mantie to assemble unresolved cells with transcriptions, alternative readings, PDF pages, and pixel locations for a second researcher. Identify the observations still awaiting a decision.
