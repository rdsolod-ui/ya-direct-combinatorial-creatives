# Combinatorial compatibility

A combinatorial ad may pair any enabled image with any enabled headline, text,
CTA, and landing variant. Validate the Cartesian product, not hand-picked
mockups.

## Matrix columns

Use `assets/compatibility-matrix.template.csv` with:

- `asset_id`
- `headline_id`
- `text_id`
- `cta_id`
- `landing_id`
- `status`: `compatible`, `incompatible`, or `unknown`
- `evidence`

Every expected combination must appear exactly once. A duplicate, missing row,
`unknown`, or `incompatible` cell prevents `READY_FOR_UPLOAD`. An incompatible
cell can be resolved by removing that combination from the enabled set or by
changing the creative/copy truthfully; do not relabel it without evidence.

## Review dimensions

For each row check:

1. same product/service and audience;
2. no contradictory price, date, availability, geography, or age condition;
3. CTA describes the real next action;
4. landing page contains and substantiates the promise;
5. visual does not imply a feature, place, person, or outcome absent from copy
   and landing;
6. legal and rights profile is compatible with the placement.

## Readiness invariant

`READY_FOR_UPLOAD` requires:

- all technical checks pass;
- rights are confirmed;
- no unresolved legal/moderation gap;
- full compatibility matrix is present and `compatible`;
- exact external action has been approved.

The validator can establish structural completeness. A human remains
responsible for semantic truth and supporting evidence.
