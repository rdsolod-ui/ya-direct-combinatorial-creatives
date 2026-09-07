# ya-direct-combinatorial-creatives

An installable Codex skill that prepares and audits image systems for Yandex
Direct combinatorial ads.

Repository:
<https://github.com/rdsolod-ui/ya-direct-combinatorial-creatives>

Current MVP includes:

- explicit routing to data-backed or no-history hypothesis planning;
- a versioned shared hypothesis-to-creative handoff contract;
- contextual technical image validation;
- approximate 16:9, 4:3, 1:1, and 3:4 crop previews;
- conservative asset manifest generation;
- fail-closed Cartesian compatibility validation;
- external-action gates;
- current editor UI map and moderation/design references.

The skill does not autonomously upload images, save ads, launch campaigns, or
guarantee moderation. External transmissions and advertising mutations require
exact action-time approval and readback.

## Install

```bash
npx --yes skills add rdsolod-ui/ya-direct-combinatorial-creatives \
  --skill ya-direct-combinatorial-creatives --agent codex --global --copy --yes
```

## Validate

```bash
python3 -m pip install -r requirements.txt
python3 tools/validate_skill.py skills/ya-direct-combinatorial-creatives
python3 -m py_compile skills/ya-direct-combinatorial-creatives/scripts/*.py
python3 -m unittest discover -s tests -v
python3 skills/ya-direct-combinatorial-creatives/scripts/check_official_docs.py
```

Skill entrypoint:
`skills/ya-direct-combinatorial-creatives/SKILL.md`.

The source tree currently contains unreleased post-`v1.0.0` improvements.
Publication and global installation are separate operations.

Suite architecture: [ARCHITECTURE.md](ARCHITECTURE.md).
