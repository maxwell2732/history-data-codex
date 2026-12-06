"""Publish a checked UTF-8 CSV under the next local date/book sequence."""
import argparse
import csv
import os
import re
import tempfile
from datetime import date
from pathlib import Path


def publish(source, pdf, folder):
    if not pdf.is_file() or pdf.suffix.lower() != ".pdf":
        raise ValueError("Expected an existing source PDF")
    prefix = f"{date.today().isoformat()}-{pdf.stem}-"
    folder.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(re.escape(prefix) + r"(\d{3,})\.csv", re.I)
    seq = max((int(m[1]) for p in folder.iterdir()
               if (m := pattern.fullmatch(p.name))), default=0) + 1
    with tempfile.NamedTemporaryFile(dir=folder, suffix=".tmp", delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        with source.open(encoding="utf-8-sig", newline="") as inp, stage.open(
            "w", encoding="utf-8-sig", newline=""
        ) as out:
            rows = csv.reader(inp, strict=True)
            header = next(rows, [])
            if not header:
                raise ValueError("Missing header")
            writer = csv.writer(out)
            writer.writerow(header)
            count = 0
            for row in rows:
                if len(row) != len(header):
                    raise ValueError(f"Field count mismatch near line {rows.line_num}")
                writer.writerow(row)
                count += 1
            if not count:
                raise ValueError("CSV contains no records")
        while True:
            target = folder / f"{prefix}{seq:03d}.csv"
            try:
                os.link(stage, target)
                return target
            except FileExistsError:
                seq += 1
    finally:
        stage.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="checked CSV")
    parser.add_argument("pdf", type=Path, help="source book")
    parser.add_argument("--out-dir", type=Path, default=Path("data/csv"))
    args = parser.parse_args()
    print(publish(args.source, args.pdf, args.out_dir))
