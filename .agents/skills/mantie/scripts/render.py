"""Render a historical source page and report reproducible crop coordinates."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import fitz


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("page", type=int, help="1-based PDF reader page")
    parser.add_argument("output", type=Path, help="new PNG file")
    parser.add_argument("--dpi", type=int, default=180)
    parser.add_argument("--box", nargs=4, type=float, default=(0, 0, 1, 1),
                        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    args = parser.parse_args()
    left, top, right, bottom = args.box
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        parser.error("box must have positive area inside [0,1]")
    if args.dpi <= 0 or args.output.suffix.lower() != ".png":
        parser.error("use a positive DPI and a .png output")
    with args.pdf.open("rb") as source:
        digest = hashlib.sha256()
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    with fitz.open(args.pdf) as doc:
        if not 1 <= args.page <= len(doc):
            parser.error("page outside document")
        page = doc[args.page - 1]
        pix = page.get_pixmap(dpi=args.dpi, alpha=False)
        w, h = pix.width, pix.height
        box = (math.floor(left*w), math.floor(top*h),
               math.ceil(right*w), math.ceil(bottom*h))
        # Copy the original raster region without a second interpolation.
        crop = fitz.Pixmap(pix.colorspace, fitz.IRect(box), False)
        crop.copy(pix, fitz.IRect(box))
        crop.set_dpi(args.dpi, args.dpi)
        png = crop.tobytes("png")
    with args.output.open("xb") as output:
        output.write(png)
    print(json.dumps(dict(sha256=digest.hexdigest(), pdf_page=args.page,
                          dpi=args.dpi, page_px=[w, h], bbox_px=box)))


if __name__ == "__main__":
    main()
