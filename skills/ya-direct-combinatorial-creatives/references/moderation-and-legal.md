# Moderation, provenance, and legal review

Verified against Yandex guidance on 2026-09-07. Moderation remains a platform
decision; this skill reports risk and never guarantees acceptance.

## Published-rule checks

- Image, copy, and landing page must describe the same product or service.
- Use a clear image without material compression artifacts.
- Keep the background opaque.
- Do not use misleading play, close, form, or interface elements.
- Do not imitate Yandex UI or use competitor products/symbols as the subject.
- Do not include prohibited, shocking, ambiguous, or intimate content.
- QR codes are prohibited in this profile.
- Text, logos, and watermarks are recommended to stay within 20% of image
  area. Treat this as `YANDEX_REC`, not an automatic hard rejection threshold.
- Contrasting frames are discouraged; report them as a warning.

Source: [Ad formatting rules](https://www.yandex.ru/support/direct/ru/moderation/ad-rules).

## Required provenance

Every asset needs:

- source or generation record;
- rights owner or license basis;
- consent status for identifiable people;
- edit history or derivation pointer;
- reviewer and review date;
- allowed channels/territories/term when restricted.

Set `rights_status` to `confirmed` only with evidence. `unknown`, `pending`, or
missing provenance blocks upload readiness.

## Human-review gaps

Automation may flag but cannot reliably decide:

- truthfulness and substantiation of claims;
- permissions and model releases;
- regulated-category disclaimers and documents;
- competitor/logo context;
- ambiguous unsafe content;
- landing-page consistency;
- whether image text counts as a contact, disclaimer, or misleading UI.

Record each gap in `moderation-risk-report.md`; never close it by assumption.
