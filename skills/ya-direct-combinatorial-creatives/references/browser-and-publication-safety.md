# Browser and publication safety

## Action classes

Read-only inspection includes opening the editor, switching tabs, opening
source panels, viewing menus, previewing ratios, and cancelling dialogs.

Local-only preparation includes generating files, manifests, reports, and crop
previews in the workspace.

External mutations include:

- uploading an image or loading it from a URL;
- sending an image or prompt to the Yandex AI editor;
- applying AI edits or outpainting;
- saving crop/smart-center changes;
- saving, adding, moderating, launching, pausing, archiving, or deleting an ad;
- changing group keywords, autotargeting, campaign, budget, bid, or strategy.

Before a mutation show account/organization, campaign/group/ad, exact fields,
file hashes or prompt, and expected effect. Obtain action-time approval. After
the action, read the relevant page or API object back and report observed state.

## Sensitive data

Do not publish advertiser login, account IDs, campaign/group/ad IDs, keywords,
performance values, image URLs, cookies, tokens, exports, personal data, or
licensed creative files. Fixtures must be synthetic and generic.

## Publication is separate authority

Local skill creation does not authorize GitHub publication, release creation,
global installation, image upload, ad save, moderation, or campaign launch.
Each requires a separate user decision. Public release validation must include
sanitization, source/tree validation, tests, archive integrity, checksum,
public re-download, and installation smoke checks.
