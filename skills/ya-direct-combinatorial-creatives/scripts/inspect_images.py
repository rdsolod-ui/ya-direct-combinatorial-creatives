#!/usr/bin/env python3
"""Deterministically inspect Yandex Direct creative image files."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Iterable

from PIL import Image, UnidentifiedImageError

MAX_BYTES = 10 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "GIF"}
CONTEXTS = {"general_epc", "carousel", "product_gallery", "mobile_app"}
RATIO_TOLERANCE = 0.02


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def issue(rule_id: str, rule_class: str, message: str) -> dict[str, str]:
    return {"rule_id": rule_id, "class": rule_class, "message": message}


def is_wide_16_9(width: int, height: int) -> bool:
    return abs(width / height - 16 / 9) <= RATIO_TOLERANCE


def ratio_label(width: int, height: int) -> str:
    common = {"16:9": 16 / 9, "4:3": 4 / 3, "1:1": 1.0, "3:4": 3 / 4}
    ratio = width / height
    return min(common, key=lambda name: abs(ratio - common[name]))


def has_transparency(image: Image.Image) -> bool:
    if "A" in image.getbands():
        return image.getchannel("A").getextrema()[0] < 255
    if image.mode == "P" and "transparency" in image.info:
        return image.convert("RGBA").getchannel("A").getextrema()[0] < 255
    return False


def inspect_image(path: Path, context: str = "general_epc") -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": str(path),
        "context": context,
        "errors": [],
        "warnings": [],
        "manual_review": [],
    }
    if context not in CONTEXTS:
        result["errors"].append(issue("CTX-001", "HARD_TECH", f"Unknown context: {context}"))
        return result
    if not path.is_file():
        result["errors"].append(issue("FILE-001", "HARD_TECH", "File does not exist"))
        return result

    size = path.stat().st_size
    result["bytes"] = size
    result["sha256"] = sha256_file(path)
    if size > MAX_BYTES:
        result["errors"].append(issue("IMG-SIZE-001", "HARD_TECH", "File exceeds 10 MiB"))

    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            width, height = image.size
            fmt = image.format or "UNKNOWN"
            frames = int(getattr(image, "n_frames", 1))
            transparent = has_transparency(image)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        result["errors"].append(issue("IMG-DECODE-001", "HARD_TECH", f"Cannot decode image: {exc}"))
        return result

    result.update(
        {
            "format": fmt,
            "width": width,
            "height": height,
            "ratio": round(width / height, 6),
            "ratio_label": ratio_label(width, height),
            "frames": frames,
            "transparent": transparent,
        }
    )

    if fmt not in ALLOWED_FORMATS:
        result["errors"].append(issue("IMG-FMT-001", "HARD_TECH", f"Unsupported decoded format: {fmt}"))
    expected_extensions = {
        "JPEG": {".jpg", ".jpeg"},
        "PNG": {".png"},
        "GIF": {".gif"},
    }
    if fmt in expected_extensions and path.suffix.lower() not in expected_extensions[fmt]:
        result["warnings"].append(issue("IMG-EXT-001", "YANDEX_REC", "Extension does not match decoded format"))
    if fmt == "GIF" and frames > 1:
        result["warnings"].append(issue("IMG-GIF-001", "YANDEX_REC", "Only the first GIF frame is used; review it in isolation"))
    if transparent:
        result["errors"].append(issue("MOD-ALPHA-001", "MODERATION", "Image contains transparent pixels"))

    if context == "carousel":
        if width < 450 or height < 450:
            result["errors"].append(issue("CAR-DIM-001", "HARD_TECH", "Carousel image must be at least 450×450 px"))
        if width > 5000 or height > 5000:
            result["errors"].append(issue("IMG-DIM-MAX-001", "HARD_TECH", "Image side exceeds 5000 px"))
    elif context == "mobile_app":
        result["manual_review"].append(issue("APP-PROFILE-001", "GAP", "Recheck the current mobile-app ratio profile before delivery"))
    else:
        ratio = width / height
        wide = is_wide_16_9(width, height)
        standard = 3 / 4 <= ratio <= 4 / 3
        if not (wide or standard):
            result["errors"].append(issue("IMG-RATIO-001", "HARD_TECH", "Ratio is outside 3:4–4:3 and is not 16:9"))
        elif wide:
            if not (1080 <= width <= 5000 and 607 <= height <= 2812):
                result["errors"].append(issue("IMG-DIM-002", "HARD_TECH", "16:9 image is outside 1080×607–5000×2812 bounds"))
        elif not (450 <= width <= 5000 and 450 <= height <= 5000):
            result["errors"].append(issue("IMG-DIM-001", "HARD_TECH", "Standard image sides must be 450–5000 px"))
        elif min(width, height) < 1080:
            result["warnings"].append(issue("IMG-RES-001", "YANDEX_REC", "Accepted size is below the preferred 1080 px range"))

    if context == "product_gallery":
        result["manual_review"].append(issue("PG-CONTENT-001", "CONTEXT", "Confirm white background, isolated product, and no text/watermark/effects"))

    result["manual_review"].extend(
        [
            issue("MOD-MATCH-001", "GAP", "Confirm image-copy-landing consistency"),
            issue("MOD-RIGHTS-001", "GAP", "Confirm provenance, rights, and required consents"),
            issue("MOD-CONTENT-001", "GAP", "Human-review QR, fake UI, competitor marks, safety, text coverage, and legal context"),
        ]
    )
    return result


def collect_paths(values: Iterable[str]) -> list[Path]:
    paths: list[Path] = []
    image_suffixes = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tif", ".tiff"}
    for value in values:
        path = Path(value)
        if path.is_dir():
            paths.extend(sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in image_suffixes))
        else:
            paths.append(path)
    return paths


def inspect_bundle(paths: list[Path], context: str) -> dict[str, Any]:
    items = [inspect_image(path, context) for path in paths]
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    if not items:
        errors.append(issue("BUNDLE-EMPTY-001", "HARD_TECH", "No image files found"))
    if context == "carousel" and not 2 <= len(items) <= 10:
        errors.append(issue("CAR-COUNT-001", "HARD_TECH", "Carousel requires 2–10 images"))
    if context != "carousel" and len(items) > 5:
        errors.append(issue("IMG-COUNT-001", "HARD_TECH", "Main image set allows at most five images"))

    hashes: dict[str, list[str]] = {}
    for item in items:
        if "sha256" in item:
            hashes.setdefault(item["sha256"], []).append(item["path"])
    for duplicate_paths in hashes.values():
        if len(duplicate_paths) > 1:
            warnings.append(issue("IMG-DUP-001", "DESIGN_INFERENCE", f"Duplicate image content: {duplicate_paths}"))

    valid_items = [item for item in items if not item["errors"] and "ratio" in item]
    if context in {"general_epc", "product_gallery"} and valid_items:
        has_wide = any(is_wide_16_9(item["width"], item["height"]) for item in valid_items)
        has_standard = any(3 / 4 <= item["ratio"] <= 4 / 3 for item in valid_items)
        if len(valid_items) == 1:
            if not math.isclose(valid_items[0]["ratio"], 4 / 3, abs_tol=RATIO_TOLERANCE):
                warnings.append(issue("IMG-FAMILY-001", "YANDEX_REC", "For one image, Yandex recommends 4:3"))
        elif not (has_wide and has_standard):
            warnings.append(issue("IMG-FAMILY-001", "YANDEX_REC", "Provide both standard and 16:9 compositions"))

    error_count = len(errors) + sum(len(item["errors"]) for item in items)
    return {
        "schema_version": "1.0",
        "context": context,
        "status": "TECHNICALLY_VALID" if error_count == 0 else "DRAFT",
        "errors": errors,
        "warnings": warnings,
        "items": items,
        "summary": {
            "files": len(items),
            "errors": error_count,
            "warnings": len(warnings) + sum(len(item["warnings"]) for item in items),
            "manual_review_items": sum(len(item["manual_review"]) for item in items),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Image files or directories")
    parser.add_argument("--context", choices=sorted(CONTEXTS), default="general_epc")
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    report = inspect_bundle(collect_paths(args.paths), args.context)
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)
    return 2 if report["summary"]["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
