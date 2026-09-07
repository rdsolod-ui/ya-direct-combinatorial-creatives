#!/usr/bin/env python3
"""Classify a planned creative workflow action without performing it."""

from __future__ import annotations

import argparse
import json
import sys

READ_ONLY = {"inspect_editor", "open_modal", "view_preview", "switch_ratio", "cancel_dialog", "readback"}
LOCAL_WRITE = {"validate_images", "render_previews", "build_manifest", "build_reports", "package_local"}
TRANSMISSIONS = {"upload_image", "upload_by_url", "ai_generate", "ai_edit", "ai_outpaint"}
MUTATIONS = {
    "save_smart_center",
    "save_ad",
    "add_ad",
    "submit_moderation",
    "launch_campaign",
    "update_group",
    "delete_ad",
    "api_write",
    "commander_import",
    "xlsx_import",
}


def plan(action: str, approved: bool = False, target: str = "", details: str = "") -> dict[str, object]:
    if action in READ_ONLY:
        action_class = "read_only"
    elif action in LOCAL_WRITE:
        action_class = "local_write"
    elif action in TRANSMISSIONS:
        action_class = "sensitive_transmission"
    elif action in MUTATIONS:
        action_class = "external_mutation"
    else:
        action_class = "unknown"

    approval_required = action_class in {"sensitive_transmission", "external_mutation", "unknown"}
    gaps = []
    if approval_required and not approved:
        gaps.append("exact action-time approval is missing")
    if approval_required and not target.strip():
        gaps.append("exact account/object or destination is missing")
    if approval_required and not details.strip():
        gaps.append("exact payload/files/fields and expected effect are missing")
    if action_class == "unknown":
        gaps.append("action is not in the allowlist and must fail closed")
    allowed = not gaps
    return {
        "action": action,
        "class": action_class,
        "approval_required": approval_required,
        "approved": approved,
        "target": target or None,
        "details": details or None,
        "allowed": allowed,
        "gaps": gaps,
        "readback_required": action_class in {"sensitive_transmission", "external_mutation"},
        "performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", required=True)
    parser.add_argument("--approved", action="store_true")
    parser.add_argument("--target", default="")
    parser.add_argument("--details", default="")
    args = parser.parse_args()
    result = plan(args.action, args.approved, args.target, args.details)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["allowed"] else 3


if __name__ == "__main__":
    sys.exit(main())
