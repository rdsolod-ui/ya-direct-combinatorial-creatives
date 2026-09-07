# ya-direct-combinatorial-creatives

Local source for a Codex skill that prepares and audits image systems for
Yandex Direct combinatorial ads.

Current MVP includes:

- contextual technical image validation;
- approximate 16:9, 4:3, 1:1, and 3:4 crop previews;
- conservative asset manifest generation;
- fail-closed Cartesian compatibility validation;
- external-action gates;
- current editor UI map and moderation/design references.

The source does not upload images, save ads, launch campaigns, or guarantee
moderation. GitHub publication and global installation are intentionally out of
scope until separately approved.

## Validate

```bash
python3 -m pip install -r requirements.txt
python3 -m py_compile skills/ya-direct-combinatorial-creatives/scripts/*.py
python3 -m unittest discover -s tests -v
python3 /path/to/skill-creator/scripts/quick_validate.py skills/ya-direct-combinatorial-creatives
```

Skill entrypoint:
`skills/ya-direct-combinatorial-creatives/SKILL.md`.
