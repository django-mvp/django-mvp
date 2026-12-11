# Prototype: page fixes

The visible half of one batch of fixes, shown in the demo before any of it is built properly.
This branch is a reference and is never merged.

## The issues it shows

| Issue | What changes on screen |
|---|---|
| https://github.com/django-mvp/django-mvp/issues/798 | The share button opens its choices in a bottom sheet instead of a dropdown. |
| https://github.com/django-mvp/django-mvp/issues/592 | `page_info` is a dict; its keys besides `text` go onto the dialog, so a view can widen it. |
| https://github.com/django-mvp/django-mvp/issues/804 | A list page draws no breadcrumb trail by default. |
| https://github.com/django-mvp/django-mvp/issues/789 | A tabular formset row whose form helper sets a layout keeps the column grid. |
| https://github.com/django-mvp/django-mvp/issues/499 | The sidebar's and the user menu's dividers are daisy-cotton's `<c-menu.divider>`. They look the same and are now hidden from assistive technology. |

Not shown here, because nothing changes on screen or it was shown elsewhere:
https://github.com/django-mvp/django-mvp/issues/747 (formset controls after a boosted link),
https://github.com/django-mvp/django-mvp/issues/868 (docs),
https://github.com/django-mvp/django-mvp/issues/860 (test setup), and
https://github.com/django-mvp/django-mvp/issues/752 (on the `prototype-layout` branch).

## Screens

| Screen | Address | Widths |
|---|---|---|
| Share sheet | `/components/sheet/`, first section, press Share | 390, 1400 |
| Wide info dialog, no trail | `/products/`, press the info icon beside the title | 390, 1400 |
| Info toggle in the playground | `/playground/page/` and `/playground/list/`, Configure, Info button | 1400 |
| Tabular rows with a helper layout | `/components/formset/`, last section | 390, 1400 |
| Menu dividers | `/`, sidebar and the account menu | 390, 1400 |

## The look

| File | Lands in `main` as |
|---|---|
| `mvp/templates/cotton/mvp/addons/share_dropdown.html` | the same file |
| `mvp/templates/cotton/mvp/page/info.html` | the same file |
| `mvp/templates/cotton/mvp/form/formset/row.html` | the same file |
| `mvp/templates/cotton/mvp/user/sidebar_menu.html`, `mvp/templates/menus/sidebar/parent.html` | the same files |

## Decided on my own

- The share sheet's title is "Share this page", with the page's title as the line under it.
- Copy link says "Link copied" in its own row for two seconds, and the same words go to a status region for screen readers.
- The width key for the info dialog is `size` (`sm`, `md`, `lg`, `xl`, `full`), which django-mvp's `<c-modal>` already takes. `content_class` works too.
- In a tabular row drawn through a helper layout, the layout's labels are hidden from `sm` up, as a plain tabular row's are, because the set's heading row names the columns.
- Only `MVPListView` loses its default trail. The demo's own static pages keep theirs; the issue is about list pages.

## Faked or skipped

- The share sheet's copy behaviour is an inline Alpine expression. The rebuild registers it as a component, as the package's other behaviour is.
- The share sheet's id is fixed (`mvp-share-sheet`), so two on one page would clash. The rebuild gives each its own.
- The helper-layout grid assumes the layout draws one top-level element per field, which holds for `PrependedText`, `AppendedText` and plain field names. A layout that groups fields in one `Div` would put the group in one column.
- No tests, docs or changelog.
