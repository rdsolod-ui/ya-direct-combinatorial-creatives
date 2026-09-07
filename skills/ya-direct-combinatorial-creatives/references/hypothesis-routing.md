# Hypothesis routing

## Route before creative production

Use exactly one primary upstream route for each creative package.

| Evidence state | Primary skill | Permitted claim |
|---|---|---|
| Historical delivery data has a complete reporting contract and enough exposure for the proposed decision | `$ya-direct-hypothesis-planning` | `DATA_BACKED` |
| No delivery history exists | `$ya-direct-create-new-hypothesis` | `EXPLORATORY` |
| Data exists but goals, attribution, period, denominators, or thresholds are missing or inconsistent | Resolve `DATA_GAP`; otherwise use the no-data route only as an explicitly exploratory fallback | `EXPLORATORY` only |

Historical data is not automatically sufficient merely because a report has
rows. The upstream skill must record period, timezone, currency/VAT treatment,
attribution, goal semantics, dimensions, filters, and sample denominators.

Use `$ya-direct-statistics` to define or inspect that reporting contract. A
local analysis of data already supplied by the user is read-only. Downloading
or exporting advertiser data is a separate, approval-gated action.

## Shared handoff

Both upstream skills produce `hypothesis-handoff.json` using
`../assets/hypothesis-handoff.schema.json`. Required ownership boundaries:

- upstream owns the hypothesis, evidence class, segment, offer, test variable,
  primary metric, guardrails, budget cap, and decision rule;
- this skill owns creative-system translation, asset families, technical
  validation, compatibility, moderation preflight, and delivery packaging;
- Yandex Direct or another external system remains unchanged until the exact
  upload/save/launch action is approved and verified by readback.

One experiment should isolate one principal variable. If a handoff changes
audience, offer, landing, copy, and image simultaneously, return it as
`CONFOUNDED` and split it before creative production.

## Fail-closed rules

- Never convert `ASSUMPTION` into `OBSERVED` or `CALCULATED`.
- Never invent a target CPA, ROAS, MDE, sample size, or test budget.
- Never use a generic fixed percentage allocation as if Yandex requires it.
- Never infer causality from a before/after report without a valid control.
- Never claim that platform optimization guarantees a winning combination.
