#!/usr/bin/env python3
"""Validate the public skill package and repository hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NAME = "ya-direct-combinatorial-creatives"
NAME_RE = re.compile(r"^[a-z0-9-]{1,64}$")
SECRET_PATTERNS = (
    re.compile(r"(?i)(access[_-]?token|api[_-]?key|password|secret)\s*[:=]\s*[A-Za-z0-9_./+-]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----"),
    re.compile(r"(?i)Authorization:\s*(?:Bearer|OAuth)\s+[A-Za-z0-9._~+/-]{12,}"),
    re.compile(r"(?i)(?:sessionid|yandexuid|csrf)[=:][A-Za-z0-9._~+/-]{12,}"),
)
FORBIDDEN_PARTS = {"__pycache__", "browser-profile", "cookies", "exports", "private", "production-data", "reports"}
TEXT_NAMES = {".gitignore", ".gitattributes", "LICENSE"}
TEXT_SUFFIXES = {".csv", ".json", ".md", ".py", ".txt", ".yaml", ".yml"}


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("SKILL.md frontmatter is not closed")
    result: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip().strip("\"'")
    return result


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return [f"missing {skill_file}"]
    text = skill_file.read_text(encoding="utf-8")
    try:
        metadata = parse_frontmatter(text)
    except ValueError as exc:
        return [str(exc)]
    if set(metadata) != {"name", "description"}:
        errors.append("SKILL.md frontmatter may contain only name and description")
    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if not NAME_RE.fullmatch(name) or name != skill_dir.name or name != NAME:
        errors.append("frontmatter name must match the skill directory")
    if not description or len(description) > 1024:
        errors.append("description is required and must be at most 1024 characters")
    for term in ("yandex direct", "combinatorial", "images", "smart-center", "compatibility"):
        if term not in description.lower():
            errors.append(f"description missing discovery term: {term}")

    required = {
        "agents/openai.yaml",
        "assets/asset-manifest.schema.json",
        "assets/compatibility-matrix.template.csv",
        "assets/creative-brief.template.md",
        "assets/hypothesis-handoff.schema.json",
        "assets/moderation-checklist.template.md",
        "references/aspect-ratios-and-smart-centers.md",
        "references/banner-design-system.md",
        "references/browser-and-publication-safety.md",
        "references/combinatorial-compatibility.md",
        "references/live-ui-map.md",
        "references/hypothesis-routing.md",
        "references/measurement-and-naming.md",
        "references/moderation-and-legal.md",
        "references/official-requirements.md",
        "scripts/build_manifest.py",
        "scripts/check_official_docs.py",
        "scripts/inspect_images.py",
        "scripts/plan_action.py",
        "scripts/render_crop_previews.py",
        "scripts/validate_asset_bundle.py",
    }
    for relative in sorted(required):
        if not (skill_dir / relative).is_file():
            errors.append(f"missing skill resource: {relative}")

    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        if "://" in link or link.startswith("#"):
            continue
        target = (skill_dir / link).resolve()
        try:
            target.relative_to(skill_dir.resolve())
        except ValueError:
            errors.append(f"reference escapes skill directory: {link}")
            continue
        if not target.exists():
            errors.append(f"missing referenced file: {link}")

    yaml_path = skill_dir / "agents" / "openai.yaml"
    if yaml_path.is_file() and f"${NAME}" not in yaml_path.read_text(encoding="utf-8"):
        errors.append(f"openai.yaml prompt must name ${NAME}")
    for path in skill_dir.rglob("*"):
        if path.is_dir() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(skill_dir)
        if path.name.lower() == "readme.md":
            errors.append("README.md must not be inside the skill directory")
        if any(part.lower() in FORBIDDEN_PARTS for part in relative.parts):
            errors.append(f"forbidden runtime path in skill: {relative}")
        if path.suffix.lower() in TEXT_SUFFIXES and "TODO" in path.read_text(encoding="utf-8", errors="ignore"):
            errors.append(f"unfinished TODO in {relative}")
    return errors


def validate_repository(root: Path) -> list[str]:
    errors: list[str] = []
    try:
        config = json.loads((root / "skills.sh.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid skills.sh.json: {exc}")
    else:
        groups = config.get("groupings")
        if not isinstance(groups, list) or not groups or NAME not in groups[0].get("skills", []):
            errors.append(f"skills.sh.json must list {NAME}")

    for required in (
        "README.md",
        "LICENSE",
        "SECURITY.md",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "requirements.txt",
        ".github/workflows/validate.yml",
        "tools/package_release.py",
        "tests/fixtures/ui_contracts.json",
    ):
        if not (root / required).is_file():
            errors.append(f"missing repository file: {required}")

    for path in root.rglob("*"):
        if path.is_dir() or ".git" in path.parts or "__pycache__" in path.parts or "dist" in path.parts:
            continue
        relative = path.relative_to(root)
        if any(part.lower() in FORBIDDEN_PARTS for part in relative.parts):
            errors.append(f"forbidden public path: {relative}")
        if path.name not in TEXT_NAMES and path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"non-UTF-8 text file: {relative}")
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(content):
                errors.append(f"possible secret in {relative}")
                break
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: validate_skill.py PATH_TO_SKILL", file=sys.stderr)
        return 2
    skill_dir = Path(argv[1]).resolve()
    errors = validate_skill(skill_dir) + validate_repository(skill_dir.parents[1])
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"Skill and repository are valid: {skill_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
