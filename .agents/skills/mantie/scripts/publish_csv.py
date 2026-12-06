"""Publish a checked CSV and a matching source note in the local archive."""
import argparse
import csv
import hashlib
import os
import re
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import quote

import fitz


def parse_pages(spec, page_count):
    pages = set()
    for part in spec.split(","):
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", part.strip())
        if not match:
            raise ValueError(f"Invalid PDF page range: {part}")
        first = int(match[1])
        last = int(match[2] or first)
        if not 1 <= first <= last <= page_count:
            raise ValueError(f"PDF page range outside document: {part}")
        pages.update(range(first, last + 1))
    return sorted(pages)


def page_label(pages):
    spans = []
    first = last = pages[0]
    for page in pages[1:]:
        if page == last + 1:
            last = page
            continue
        spans.append((first, last))
        first = last = page
    spans.append((first, last))
    return "+".join(f"p{a:04d}" if a == b else f"p{a:04d}-{b:04d}" for a, b in spans)


def publish(source, pdf, folder, pages=None, title=None, printed=None, note=None):
    title = title or source.stem
    short_title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip(" .")[:48] or "表"
    with fitz.open(pdf) as doc:
        page_count = len(doc)
    with pdf.open("rb") as inp:
        digest = hashlib.sha256()
        for chunk in iter(lambda: inp.read(1024 * 1024), b""):
            digest.update(chunk)
    folder.mkdir(parents=True, exist_ok=True)
    prefix = f"{date.today().isoformat()}-{pdf.stem}-"
    pattern = re.compile(re.escape(prefix) + r"(\d{3,})(?:-.*)?\.(?:csv|md)", re.I)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp) / "table.csv"
        observed = set()
        with source.open(encoding="utf-8-sig", newline="") as inp, stage.open(
            "w", encoding="utf-8-sig", newline=""
        ) as out:
            reader = csv.reader(inp, strict=True)
            header = next(reader, [])
            if not header:
                raise ValueError("Missing header")
            page_col = next((header.index(k) for k in ("PDF页码", "pdf_page") if k in header), None)
            writer = csv.writer(out)
            writer.writerow(header)
            count = 0
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"Field count mismatch near line {reader.line_num}")
                if page_col is not None and row[page_col].strip():
                    observed.update(parse_pages(row[page_col], page_count))
                writer.writerow(row)
                count += 1
        if not count:
            raise ValueError("CSV contains no records")
        selected = parse_pages(pages, page_count) if pages else sorted(observed)
        if not selected or observed.difference(selected):
            raise ValueError("Supply --pages covering the table and all referenced CSV pages")
        label = page_label(selected)
        compact = label if len(label) <= 40 else f"p{selected[0]:04d}-{selected[-1]:04d}-选页"
        seq = max((int(m[1]) for p in folder.iterdir()
                   if (m := pattern.fullmatch(p.name))), default=0) + 1
        while True:
            stem = f"{prefix}{seq:03d}"
            lock = folder / f".{stem}.reserve"
            try:
                lock.mkdir()
            except FileExistsError:
                seq += 1
                continue
            try:
                if any(m and int(m[1]) == seq for m in
                       (pattern.fullmatch(p.name) for p in folder.iterdir())):
                    seq += 1
                    continue
                target = folder / f"{stem}-{compact}-{short_title}.csv"
                card = target.with_suffix(".md")
                try:
                    book_link = quote(Path(os.path.relpath(pdf, folder)).as_posix())
                    book_ref = f"[打开原件]({book_link}#page={selected[0]})"
                except ValueError:  # Different Windows drives
                    book_ref = pdf.resolve().as_uri() + f"#page={selected[0]}"
                content = (
                    f"# {title}\n\n"
                    f"- 原始文件：{pdf.name} · {book_ref}\n"
                    f"- PDF 阅读器页（从 1 起）：{label}\n"
                    f"- 原书印刷页：{printed or '未记录'}\n"
                    f"- 原件 SHA-256：`{digest.hexdigest()}`\n"
                    f"- 数据：[打开 CSV]({quote(target.name)})（{count} 条记录）\n"
                    f"- 导出日期：{prefix[:10]}\n"
                    f"- 审校说明：{note or '未记录独立核验结果'}\n"
                )
                card_stage = Path(tmp) / "source.md"
                card_stage.write_text(content, encoding="utf-8")
                os.link(card_stage, card)
                try:
                    os.link(stage, target)
                except BaseException:
                    card.unlink()
                    raise
                return target
            finally:
                lock.rmdir()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="checked UTF-8 CSV")
    parser.add_argument("pdf", type=Path, help="source book")
    parser.add_argument("--pages", help="1-based PDF pages, e.g. 55-56 or 55,57-59")
    parser.add_argument("--title", help="table title (defaults to input CSV stem)")
    parser.add_argument("--printed", help="printed page labels as seen on the scan")
    parser.add_argument("--note", help="review status, limitations or related edition")
    parser.add_argument("--out-dir", type=Path, default=Path("data/csv"))
    args = parser.parse_args()
    print(publish(args.source, args.pdf, args.out_dir, args.pages,
                  args.title, args.printed, args.note))
