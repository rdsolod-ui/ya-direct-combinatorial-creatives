#!/usr/bin/env python3
"""Render approximate smart-center crop previews for four Yandex ratios."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

RATIOS = {"16x9": 16 / 9, "4x3": 4 / 3, "1x1": 1.0, "3x4": 3 / 4}


def crop_box(width: int, height: int, target_ratio: float, focal_x: float, focal_y: float) -> tuple[int, int, int, int]:
    source_ratio = width / height
    if source_ratio > target_ratio:
        crop_height = height
        crop_width = round(height * target_ratio)
    else:
        crop_width = width
        crop_height = round(width / target_ratio)
    center_x = focal_x * width
    center_y = focal_y * height
    left = max(0, min(round(center_x - crop_width / 2), width - crop_width))
    top = max(0, min(round(center_y - crop_height / 2), height - crop_height))
    return left, top, left + crop_width, top + crop_height


def render(source: Path, output_dir: Path, focal_x: float, focal_y: float) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = source.stem
    records = []
    previews: list[tuple[str, Image.Image]] = []
    with Image.open(source) as image:
        base = image.convert("RGB")
        for label, ratio in RATIOS.items():
            box = crop_box(base.width, base.height, ratio, focal_x, focal_y)
            cropped = base.crop(box)
            path = output_dir / f"{stem}__crop-{label}.jpg"
            cropped.save(path, "JPEG", quality=92, optimize=True)
            records.append({"ratio": label.replace("x", ":"), "box": box, "path": str(path)})
            previews.append((label.replace("x", ":"), cropped.copy()))

    cell_w, cell_h = 460, 350
    sheet = Image.new("RGB", (cell_w * 2, cell_h * 2), "#f2f3f5")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for index, (label, preview) in enumerate(previews):
        thumb = ImageOps.contain(preview, (420, 290))
        x0 = (index % 2) * cell_w
        y0 = (index // 2) * cell_h
        x = x0 + (cell_w - thumb.width) // 2
        y = y0 + 38 + (290 - thumb.height) // 2
        sheet.paste(thumb, (x, y))
        draw.text((x0 + 20, y0 + 14), f"{label} — approximate crop", fill="#111111", font=font)
    sheet_path = output_dir / f"{stem}__crop-contact-sheet.png"
    sheet.save(sheet_path, "PNG")
    return {
        "source": str(source),
        "focal_point": {"x": focal_x, "y": focal_y},
        "disclaimer": "Approximate crop-risk preview; not an exact Yandex placement renderer.",
        "crops": records,
        "contact_sheet": str(sheet_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--focal-x", type=float, default=0.5)
    parser.add_argument("--focal-y", type=float, default=0.5)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error("source must be an existing image file")
    if not 0 <= args.focal_x <= 1 or not 0 <= args.focal_y <= 1:
        parser.error("focal coordinates must be between 0 and 1")
    report = render(args.source, args.output_dir, args.focal_x, args.focal_y)
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)
    return 0


if __name__ == "__main__":
    sys.exit(main())
