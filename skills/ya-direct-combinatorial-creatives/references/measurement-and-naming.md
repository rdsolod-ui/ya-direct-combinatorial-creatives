# Measurement and naming

Use filenames as stable analytical labels, not as the sole identity.

Recommended filename:

`{brand}_{offer}_{audience}_{concept}_{ratio}_{variant}_{yyyymmdd}.{ext}`

Example with generic data:

`brand_ticket_family_result_4x3_v01_20260907.jpg`

Keep an immutable `asset_id` in the manifest so a rename does not break the
link between source, concept, crop, delivery file, and performance report.

For each asset record:

- `asset_id`, filename, SHA-256, dimensions, ratio, and format;
- `concept_id`, hypothesis, audience signal, and offer;
- source/provenance and rights status;
- crop focal point and delivered ratios;
- enabled copy/CTA/landing IDs;
- upload channel and external object ID only after an approved upload;
- readback status and timestamp;
- performance grouping plan.

Measure at concept and asset levels. Avoid comparing creative variants when
audience, offer, landing, or delivery conditions changed at the same time
unless the analysis explicitly controls for those changes.
