# Official requirements baseline

Verified: 2026-09-07. Recheck official documentation before external delivery.

## General EPK image profile

| Rule | Class | Requirement | Automated response |
|---|---|---|---|
| `IMG-FMT-001` | `HARD_TECH` | JPEG, PNG, or GIF | Validate decoder format and file signature |
| `IMG-GIF-001` | `HARD_TECH` | Only the first GIF frame is used | Warn when GIF has multiple frames |
| `IMG-SIZE-001` | `HARD_TECH` | At most 10 MiB | Block above 10 × 1024² bytes |
| `IMG-RATIO-001` | `HARD_TECH` | Standard range from 3:4 through 1:1 to 4:3 | Block outside 0.75–1.333 unless valid 16:9 |
| `IMG-DIM-001` | `HARD_TECH` | Standard image sides 450–5000 px | Block outside range |
| `IMG-RATIO-002` | `HARD_TECH` | Wide profile is 16:9 | Use a small pixel-rounding tolerance |
| `IMG-DIM-002` | `HARD_TECH` | 16:9 from 1080×607 through 5000×2812 px | Block outside bounds |
| `IMG-RES-001` | `YANDEX_REC` | Prefer 1080–5000 px | Warn when accepted but below 1080 px |
| `IMG-FAMILY-001` | `YANDEX_REC` | Supply standard and wide versions; 4:3 is recommended for one image | Warn on incomplete family |

Sources:

- [Combinatorial ad](https://www.yandex.ru/support/direct/ru/unified-performance-campaign/create-comb-ad)
- [Images in ads](https://www.yandex.ru/support/direct/ru/efficiency/images)

## Current editor evidence

The editor observed on 2026-09-07 accepts up to five main images and recommends
horizontal, vertical, and square assets. Its upload panel states JPG, PNG, or
GIF; up to 10 MB; dimensions from 450×450. The interface exposes smart-center
previews for 16:9, 4:3, 1:1, and 3:4.

The carousel is RСЯ-only in the observed UI, accepts 2–10 images, states at
least 450×450 px and at most 10 MB per image, and opens a direct file chooser.
Do not generalize carousel wording to every other image profile.

## Product gallery

Use a separate `product_gallery` context. Published guidance calls for a clear
product on a white background without text, watermark, or visual effects. The
link must resolve to that product and the separately supplied price must be
current. These are not universal rules for every EPK creative.

Source: [Product gallery guidance](https://yandex.ru/support/direct/ru/product-gallery/goods).

## Mobile app

Use a separate `mobile_app` context and recheck its dedicated documentation.
Do not silently import a mobile-app ratio into the general EPK profile.

Source: [Mobile app ad recommendations](https://yandex.ru/support/direct/ru/products-mobile-apps-ads/recommendations).

## Combination limits and export risk

The combinatorial format supports multiple headlines, texts, images, and
videos. Verify current limits before publication. API automation must use the
native responsive-ad object. Updating a multi-variant ad through legacy
`TextAd` can discard variants, so block that path and require readback.

Sources:

- [Update to combinatorial ads](https://yandex.ru/dev/direct/doc/ru/update-tga)
- [AdImage object](https://yandex.ru/dev/direct/doc/ru/objects/adimage)
- [Images in Direct Commander](https://yandex.ru/support/direct-commander-new/ru/ads/adimages)
