#!/usr/bin/env python3
"""Validate a creative manifest, local images, and Cartesian compatibility CSV."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

from inspect_images import CONTEXTS, inspect_bundle

MATRIX_COLUMNS = {"asset_id", "headline_id", "text_id", "cta_id", "landing_id", "status", "evidence"}
VALID_STATUSES = {"compatible", "incompatible", "unknown"}


def add_issue(target: list[dict[str, str]], rule_id: str, rule_class: str, message: str) -> None:
    target.append({"rule_id": rule_id, "class": rule_class, "message": message})


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_asset_path(manifest_path: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else manifest_path.parent / path


def expected_combinations(manifest: dict[str, Any]) -> set[tuple[str, str, str, str, str]]:
    asset_ids = [str(item.get("asset_id", "")) for item in manifest.get("assets", [])]
    copy_sets = manifest.get("copy_sets", {})
    dimensions = [
        asset_ids,
        list(copy_sets.get("headline_ids", [])),
        list(copy_sets.get("text_ids", [])),
        list(copy_sets.get("cta_ids", [])),
        list(copy_sets.get("landing_ids", [])),
    ]
    if any(not dimension for dimension in dimensions):
        return set()
    return set(itertools.product(*dimensions))


def validate_matrix(path: Path, expected: set[tuple[str, str, str, str, str]], errors: list[dict[str, str]]) -> dict[str, int]:
    if not path.is_file():
        add_issue(errors, "COMP-FILE-001", "GAP", "Compatibility CSV is missing")
        return {"expected": len(expected), "rows": 0, "compatible": 0}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not MATRIX_COLUMNS.issubset(reader.fieldnames):
            add_issue(errors, "COMP-COLS-001", "HARD_TECH", "Compatibility CSV columns are incomplete")
            return {"expected": len(expected), "rows": 0, "compatible": 0}
        rows = list(reader)

    seen: dict[tuple[str, str, str, str, str], str] = {}
    compatible = 0
    for row in rows:
        key = tuple(row[column].strip() for column in ("asset_id", "headline_id", "text_id", "cta_id", "landing_id"))
        status = row["status"].strip().lower()
        if key in seen:
            add_issue(errors, "COMP-DUP-001", "HARD_TECH", f"Duplicate matrix row: {key}")
        seen[key] = status
        if status not in VALID_STATUSES:
            add_issue(errors, "COMP-STATUS-001", "HARD_TECH", f"Invalid compatibility status for {key}: {status}")
        elif status == "compatible":
            compatible += 1
        else:
            add_issue(errors, "COMP-BLOCK-001", "GAP", f"Combination is not confirmed compatible: {key}={status}")
        if status == "compatible" and not row["evidence"].strip():
            add_issue(errors, "COMP-EVIDENCE-001", "GAP", f"Compatible row lacks evidence: {key}")

    missing = expected - set(seen)
    extra = set(seen) - expected
    if missing:
        add_issue(errors, "COMP-MISSING-001", "GAP", f"Missing {len(missing)} expected compatibility rows")
    if extra:
        add_issue(errors, "COMP-EXTRA-001", "HARD_TECH", f"Found {len(extra)} rows outside the manifest copy sets")
    return {"expected": len(expected), "rows": len(rows), "compatible": compatible}


def validate(manifest_path: Path, matrix_path: Path | None, upload_approved: bool) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "DRAFT", "errors": [{"rule_id": "MANIFEST-READ-001", "class": "HARD_TECH", "message": str(exc)}], "warnings": []}

    context = manifest.get("campaign_context")
    if context not in CONTEXTS:
        add_issue(errors, "CTX-001", "HARD_TECH", f"Invalid campaign_context: {context}")
        context = "general_epc"
    if manifest.get("schema_version") != "1.0":
        add_issue(errors, "MANIFEST-VERSION-001", "HARD_TECH", "schema_version must be 1.0")
    if manifest.get("rights_status") != "confirmed":
        add_issue(errors, "MOD-RIGHTS-001", "GAP", "Bundle rights_status is not confirmed")
    if manifest.get("manual_review_status") != "confirmed":
        add_issue(errors, "MOD-REVIEW-001", "GAP", "Human moderation review is not confirmed")
    if manifest.get("legal_category") and manifest.get("legal_review_status") != "confirmed":
        add_issue(errors, "MOD-LEGAL-001", "GAP", "Regulated/legal category review is not confirmed")

    assets = manifest.get("assets")
    if not isinstance(assets, list) or not assets:
        add_issue(errors, "ASSET-EMPTY-001", "HARD_TECH", "Manifest must contain assets")
        assets = []
    asset_ids: set[str] = set()
    paths: list[Path] = []
    for index, asset in enumerate(assets):
        if not isinstance(asset, dict):
            add_issue(errors, "ASSET-TYPE-001", "HARD_TECH", f"Asset {index} is not an object")
            continue
        asset_id = str(asset.get("asset_id", "")).strip()
        if not asset_id or asset_id in asset_ids:
            add_issue(errors, "ASSET-ID-001", "HARD_TECH", f"Missing or duplicate asset_id at index {index}")
        asset_ids.add(asset_id)
        if not asset.get("concept_id"):
            add_issue(errors, "CONCEPT-001", "GAP", f"Asset {asset_id or index} has no concept_id")
        if asset.get("rights_status") != "confirmed":
            add_issue(errors, "MOD-RIGHTS-ASSET-001", "GAP", f"Asset {asset_id or index} rights are not confirmed")
        path_value = asset.get("path")
        if not isinstance(path_value, str) or not path_value:
            add_issue(errors, "ASSET-PATH-001", "HARD_TECH", f"Asset {asset_id or index} has no path")
            continue
        path = resolve_asset_path(manifest_path, path_value)
        paths.append(path)
        if not path.is_file():
            add_issue(errors, "ASSET-PATH-002", "HARD_TECH", f"Asset file missing: {path}")
            continue
        expected_hash = str(asset.get("sha256", ""))
        if expected_hash != file_sha256(path):
            add_issue(errors, "ASSET-HASH-001", "HARD_TECH", f"SHA-256 mismatch: {asset_id}")

    technical = inspect_bundle(paths, context)
    for item in technical.get("errors", []):
        errors.append(item)
    for item in technical.get("warnings", []):
        warnings.append(item)
    for image in technical.get("items", []):
        errors.extend(image.get("errors", []))
        warnings.extend(image.get("warnings", []))

    expected = expected_combinations(manifest)
    copy_sets = manifest.get("copy_sets", {})
    if not expected:
        add_issue(errors, "COMP-SET-001", "GAP", "Asset and copy ID sets must all be non-empty")
    matrix_summary = validate_matrix(matrix_path, expected, errors) if matrix_path else {"expected": len(expected), "rows": 0, "compatible": 0}
    if not matrix_path:
        add_issue(errors, "COMP-FILE-001", "GAP", "Compatibility CSV was not supplied")

    if errors:
        status = "HUMAN_REVIEW_REQUIRED" if all(item["class"] == "GAP" for item in errors) else "DRAFT"
    else:
        status = "READY_FOR_UPLOAD" if upload_approved else "READY_FOR_APPROVAL"
    if upload_approved and errors:
        add_issue(warnings, "APPROVAL-NOT-SUFFICIENT", "MUTATION", "Approval cannot override technical or evidence blockers")

    return {
        "schema_version": "1.0",
        "status": status,
        "upload_approved": upload_approved,
        "errors": errors,
        "warnings": warnings,
        "technical_summary": technical.get("summary", {}),
        "compatibility_summary": matrix_summary,
        "copy_set_counts": {key: len(value) if isinstance(value, list) else 0 for key, value in copy_sets.items()},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--compatibility", type=Path)
    parser.add_argument("--upload-approved", action="store_true", help="Record exact action-time approval for this validation run")
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    report = validate(args.manifest, args.compatibility, args.upload_approved)
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)
    return 2 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
