# Live editor map

Observed read-only in the authenticated Yandex Direct editor on 2026-09-07.
Routes, availability, labels, and test IDs can change; refresh before browser
automation. Never package advertiser login, campaign/group IDs, creative URLs,
keywords, counts, or filenames.

## Editor sections

The current “Создание объявлений” page offers ad types “Комбинаторное”,
“Графическое”, “Товарное”, “Страницы каталога”, and “Нейрообъявление”. The
combinatorial form contains URL, URL parameters, texts, images, video,
carousel, button, contacts, price, clarifications, sitelinks, ERIR description,
quality/recommendations, preview, and display conditions.

## Main images

“Добавить” opens sources:

- `Загрузка`: drag/drop or file picker; JPG/PNG/GIF; up to 10 MB; from
  450×450; up to five selected images;
- `Добавить по ссылке`: URL textbox and `Загрузить`;
- `Ваши кампании`: previously uploaded image grid and selected counter;
- `ИИ-редактор креативов`.

AI modes are `Создание`, `Редактирование`, and `Изменение пропорций`. Creation
has a 1500-character prompt and ratios 1:1, 16:9, 4:3, 3:4. Editing requires an
image and change prompt. Ratio change requires an image and target ratio.

Selected-image menu: `Кадрировать`, `Задать смарт-центры`, `Заменить`,
`Удалить`, `Редактировать изображение`, `Изменить пропорции`, and `Создать
видео из изображения`.

## Preview and display conditions

The preview selector observed options `Мобильный поиск Яндекса`, `Десктопный
поиск Яндекса`, and `Яндекс Карты`, with previous/next controls and an iframe.
The display-conditions tab exposes group key phrases, a textbox, sort control,
an edit link to the group, and an `Автотаргетинг` section. Treat contents as
account-dependent and the edit link as a separate scope.

## Stable hooks observed

Prefer accessible role/name. Secondary test IDs include:

- `ImageEditorContent.AddButton`
- `UnifiedCampaignImageSuggestionsModal.ImageSourcePanel.UPLOAD_BY_LINK`
- `UnifiedCampaignImageSuggestionsModal.ImageSourcePanel.USER`
- `UnifiedCampaignImageSuggestionsModal.ImageSourcePanel.AI_GENERATED`
- `ImageEditor.Preview.Item0.MenuIcon`
- `MultiRatioPreview.Content.*.16:9` (pattern; refresh exact node)
- `ImageSmartCenterForm.RatioVerticalTabMenu.4:3`
- `ImageSmartCenterForm.Cancel`
- `MultiBanner.UploadImageBtn`
- `BannerSummary.Tabs.preview`
- `BannerSummary.Tabs.displayConditions`
- `DefaultPreviewGallery.Title`
- `DefaultPreviewGallery.LeftButton`
- `DefaultPreviewGallery.RightButton`

Do not depend on generated CSS classes, coordinates, account-specific URLs, or
stale accessibility refs.
