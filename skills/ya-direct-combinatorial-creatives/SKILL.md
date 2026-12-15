---
name: ya-direct-combinatorial-creatives
description: Prepare, audit, adapt, and package images as systems for Yandex Direct combinatorial ads. Use for creative briefs, image requirements, aspect-ratio families, smart-center crop previews, moderation preflight, image-copy-landing compatibility, asset naming, manifests, or a controlled upload plan. Keep external advertising changes behind explicit approval.
---

# Yandex Direct Combinatorial Creatives

Build an evidence-backed creative system, not a single isolated banner. Route
the strategic hypothesis before producing concepts.

## Default workflow

1. Separate confirmed facts, assumptions, and missing inputs. Never invent an
   offer, price, date, audience, right, legal disclaimer, or landing claim.
2. Apply the data route in
   [hypothesis-routing.md](references/hypothesis-routing.md):
   - usable historical delivery data -> `$ya-direct-hypothesis-planning`;
   - no usable delivery data -> `$ya-direct-create-new-hypothesis`;
   - partial or ambiguous data -> `DATA_GAP`; request the missing contract or
     label the no-data route `EXPLORATORY`, never `DATA_BACKED`.
   Use `$ya-direct-statistics` when an exact read-only Yandex Direct report
   contract must be defined. Exporting advertiser data still requires exact
   approval.
3. Validate the resulting `hypothesis-handoff.json` against
   [hypothesis-handoff.schema.json](assets/hypothesis-handoff.schema.json).
   Do not silently replace its audience, offer, evidence, metric, budget cap,
   or test variable. Return an incompatible handoff to its source skill.
4. Choose one context: `general_epc`, `carousel`, `product_gallery`, or
   `mobile_app`. Read [official-requirements.md](references/official-requirements.md)
   and the matching context section before applying limits.
5. Plan 3–5 genuinely different visual concepts when the brief and traffic
   justify them. Read [banner-design-system.md](references/banner-design-system.md).
6. Treat every possible image/headline/text/CTA/landing combination as a
   claim. Read [combinatorial-compatibility.md](references/combinatorial-compatibility.md).
7. Inspect final exports with `scripts/inspect_images.py`; generate approximate
   1:1, 4:3, 3:4, and 16:9 crop previews with
   `scripts/render_crop_previews.py`.
8. Record source, rights, concept, ratio, and stable asset ID in `manifest.json`.
   Use `scripts/build_manifest.py` as a starting point, then complete the
   human-owned fields.
9. Validate the whole bundle with `scripts/validate_asset_bundle.py`. An
   unknown compatibility cell, unconfirmed rights status, regulated-category
   gap, or technical error blocks `READY_FOR_UPLOAD`.
10. Produce `action-preview.md` before any external action. Use
   `scripts/plan_action.py` to classify the step and request action-time
   approval for uploads, AI generation, saves, moderation, launch, or delete.
11. After an approved external write, perform readback and report the actual
   result. Never equate a click with a verified change.

## Rule classes

- `HARD_TECH`: deterministic platform limit; block the package.
- `MODERATION`: published content rule; block or require human review.
- `YANDEX_REC`: recommendation; warn, never present as a guaranteed rejection.
- `DESIGN_INFERENCE`: banner-system guidance derived from placement mechanics.
- `CONTEXT`: apply only to the selected campaign/placement profile.
- `GAP`: missing evidence or unreliable automation; fail closed.
- `MUTATION`: external state change; stop for exact approval.

Keep `verified_at`, source URL, context, and severity attached to changeable
rules. Do not claim that crop previews reproduce the exact rendering of every
Yandex placement.

## Output contract

Prefer this package:

```text
output/
├── brief.normalized.yaml
├── hypothesis-handoff.json
├── concepts.md
├── assets/originals/
├── assets/delivery/
├── previews/
├── manifest.json
├── compatibility.csv
├── technical-report.json
├── moderation-risk-report.md
├── measurement-plan.md
└── action-preview.md
```

Statuses progress through `DRAFT`, `TECHNICALLY_VALID`,
`HUMAN_REVIEW_REQUIRED`, `READY_FOR_APPROVAL`, `READY_FOR_UPLOAD`,
`UPLOADED_UNVERIFIED`, and `VERIFIED`. Do not skip states.

## References by task

- Platform limits and context routing:
  [official-requirements.md](references/official-requirements.md)
- Data/no-data routing and handoff ownership:
  [hypothesis-routing.md](references/hypothesis-routing.md)
- Composition, hierarchy, safe zones, concept families:
  [banner-design-system.md](references/banner-design-system.md)
- Four aspect ratios and smart centers:
  [aspect-ratios-and-smart-centers.md](references/aspect-ratios-and-smart-centers.md)
- Moderation, provenance, and human-review gaps:
  [moderation-and-legal.md](references/moderation-and-legal.md)
- Cartesian compatibility and fail-closed readiness:
  [combinatorial-compatibility.md](references/combinatorial-compatibility.md)
- Naming and measurement:
  [measurement-and-naming.md](references/measurement-and-naming.md)
- Current editor controls and selectors:
  [live-ui-map.md](references/live-ui-map.md)
- Browser and publication gates:
  [browser-and-publication-safety.md](references/browser-and-publication-safety.md)

## Non-goals

Do not autonomously change campaigns, targeting, bids, budgets, strategies,
goals, ads, moderation state, or publication state. Do not upload files or send
prompts/images to a third-party AI service unless that exact transmission is
authorized. Do not use legacy `TextAd` update for a multi-variant responsive
ad; native `ResponsiveAd` contracts and readback are mandatory.

## Креативы из наблюдаемых проблем

1. Для каждой проблемы сохрани источник, дату, тип покупателя, контекст и обезличенный пересказ. Отдели наблюдаемую жалобу от гипотезы. Не выдавай один отзыв за распространённость проблемы.

2. Собери матрицу боль × механизм решения × доказательство × действие. Для цеха пример — мешает оборудование у стены → подобрать геометрию → показать чертёж с габаритами → запросить расчёт. Не обещай экономию без расчёта.

3. Сохраняй variant_id и parent_id при адаптации под поиск, баннер и видео. Удали смысловые дубли. Проверь читаемость на минимальном размере, подтверждение обещания на посадочной и уникальность UTM. В A/B меняй одну переменную, фиксируй целевой показатель до старта.
