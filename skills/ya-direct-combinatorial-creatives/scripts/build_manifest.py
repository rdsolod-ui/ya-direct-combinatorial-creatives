#!/usr/bin/env python3
"""Build a conservative draft manifest from local creative image files."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from inspect_images import CONTEXTS, collect_paths, inspect_image


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Image files or directories")
    parser.add_argument("--context", choices=sorted(CONTEXTS), default="general_epc")
    parser.add_argument("--rights-status", choices=["unknown", "pending", "confirmed"], default="unknown")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    assets = []
    errors = 0
    for path in collect_paths(args.paths):
        inspected = inspect_image(path, args.context)
        errors += len(inspected["errors"])
        digest = inspected.get("sha256", "")
        assets.append(
            {
                "asset_id": f"asset-{digest[:12]}" if digest else f"asset-invalid-{len(assets)+1:03d}",
                "path": str(path.resolve()),
                "sha256": digest,
                "concept_id": None,
                "source": None,
                "rights_status": args.rights_status,
                "focal_point": {"x": 0.5, "y": 0.5},
                "technical_snapshot": {
                    key: inspected.get(key)
                    for key in ("format", "width", "height", "ratio", "ratio_label", "bytes")
                },
            }
        )

    manifest = {
        "schema_version": "1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "campaign_context": args.context,
        "rights_status": args.rights_status,
        "legal_category": None,
        "legal_review_status": "pending",
        "manual_review_status": "pending",
        "assets": assets,
        "copy_sets": {"headline_ids": [], "text_ids": [], "cta_ids": [], "landing_ids": []},
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "assets": len(assets), "technical_errors": errors}, ensure_ascii=False))
    return 2 if not assets or errors else 0


if __name__ == "__main__":
    sys.exit(main())
