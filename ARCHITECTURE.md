# Yandex Direct hypothesis and creative skill suite

## Routing

```text
request
  |
  v
historical delivery data available?
  | yes                         | no
  v                             v
report contract complete?       ya-direct-create-new-hypothesis
  | yes        | no             product -> evidence -> segments
  v            v                -> exploratory hypotheses/budget
ya-direct-     DATA_GAP         |
hypothesis-    or explicitly    |
planning       exploratory      |
  |                             |
  +-------------+---------------+
                v
       hypothesis-handoff.json
                |
                v
 ya-direct-combinatorial-creatives
 hypothesis -> creative system -> technical/moderation/compatibility QA
                |
                v
 action preview -> exact approval -> external write -> readback
```

## Ownership boundaries

| Layer | Owner | Produces | Must not do |
|---|---|---|---|
| Reporting | `$ya-direct-statistics` | exact dimensions, metrics, filters, period, attribution and goal contract | export without approval or interpret missing data as zero |
| Historical planning | `$ya-direct-hypothesis-planning` | baseline, sufficiency, hypotheses, test feasibility and budget proposal | claim causality from weak data or mutate the account |
| No-history discovery | `$ya-direct-create-new-hypothesis` | product/offer audit, evidence register, segment matrix, exploratory hypotheses and budget | invent benchmarks, audiences, claims or performance |
| Creative system | `$ya-direct-combinatorial-creatives` | concept families, asset package, crop/technical/moderation/compatibility reports | silently change upstream strategy or upload without approval |

## Shared contract

`hypothesis-handoff.json` version `1.0` is the boundary. It carries:

- source route: `DATA_BACKED` or `EXPLORATORY`;
- one hypothesis and one principal test variable;
- segment and offer with evidence status;
- evidence records with classes and provenance;
- primary metric, guardrails, decision rule, budget cap, and currency;
- creative message, desired action, landing, and constraints;
- approval state.

Schema changes must be backward-compatible within a minor release or receive a
new `schema_version`. Upstream and downstream validators must be tested against
the same valid/invalid fixtures before publication.

## State model

```text
DRAFT
  -> DATA_GAP | DISCOVERY_ONLY
  -> SUFFICIENT_FOR_DIRECTIONAL
  -> SUFFICIENT_FOR_TEST / READY_FOR_CREATIVE
  -> READY_FOR_APPROVAL
  -> READY_FOR_UPLOAD
  -> UPLOADED_UNVERIFIED
  -> VERIFIED | PARTIAL | FAILED
```

No state implies authorization for the next state. Export, transmission,
upload, save, budget change, experiment activation, and launch are separately
scoped actions.

## Measurement rules

- Preserve raw counts and stable entity/asset IDs.
- Calculate ratios from summed numerators and denominators, not averages of row
  ratios.
- Attach period, timezone, currency/VAT, attribution, goals, filters, and
  tracking health to every conclusion.
- Use element-level groupings for conclusions about combinatorial elements.
- Treat A/B results according to the predeclared primary metric, guardrails,
  MDE/decision threshold, and uncertainty.
- Retire no-history assumptions after adequate delivery data accrues and route
  the next iteration through historical planning.
