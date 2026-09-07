# Aspect ratios and smart centers

## Preview set

Render local previews for 16:9, 4:3, 1:1, and 3:4. Treat them as crop-risk
diagnostics, not a pixel-perfect emulator of Yandex inventory.

For each image record a normalized focal point `(x, y)` from 0 to 1. Default to
the geometric center only when the brief does not identify a semantic center.
The focal point should preserve the primary object, face, product, and essential
brand cue in every permitted ratio.

Use:

```bash
python scripts/render_crop_previews.py image.jpg --output-dir previews
python scripts/render_crop_previews.py image.jpg --output-dir previews --focal-x 0.62 --focal-y 0.45
```

The script creates four crops and a contact sheet. Review the contact sheet at
thumbnail size and at 100% zoom.

## Editor contract observed 2026-09-07

After a main image is selected, the editor shows four preview cards labelled
16:9, 4:3, 1:1, and 3:4. Each opens “Настройка смарт-центра”. The dialog
contains the same four ratio tabs, a movable crop selection, `Сохранить`, and
`Отмена`.

Saving a smart center is an external mutation. Opening the dialog, switching
ratio tabs, and cancelling are inspect-only actions; saving requires exact
approval and readback.

## Review questions

- Is the main semantic area visible in all four previews?
- Are any face, hand, product, logo, disclaimer, or text lines cut?
- Does a crop create a materially different or misleading claim?
- Does empty space remain useful when native ad copy overlays the image?
- Does a separate composition solve the issue better than a focal-point tweak?
