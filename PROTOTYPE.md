# Prototype: page playgrounds

Branch `prototype-demo-configurator`. A reference that is never merged. The record is the
GitHub issue labelled `prototype` that links here.

## The idea

Instead of one demo page per configuration (List Page, List with toolbar filters only, List
with the filter panel only, Multiple Row Sets, Complex Form, and so on), have one page per
kind of view, with a Configure panel. The panel changes the view's settings, and the page
redraws live under it. The mechanics ship in django-mvp so other packages can use them in
their own demo sites and docs, with a warning against using them in production.

Modelled on the Configure dialog of django-mvp-tables' demo (`demo/views.py`,
`TableDemoView`), rebuilt as a reusable mixin.

## Principles and sources

1. **Controls come from the view's own settings, not a second copy of them.** This is how
   Storybook Controls works: it infers each control from the component's args.
   (storybook.js.org/docs/essentials/controls). Here each field is named after a view
   attribute, and the view's class value is its default.
2. **Each type of setting gets its own control.** Storybook argTypes: a boolean gets a switch,
   a few options get a radio group, a longer list gets a select, and text gets a text field.
3. **A configuration is a link.** Storybook keeps args in the URL so a story's state can be
   shared. Here the address carries every value that differs from the view's own.
4. **Changes apply immediately, with no Apply button.** NN/g, "Toggle-Switch Guidelines":
   a switch takes effect at once.
5. **The panel sits beside the page, not over it, wherever the screen allows.** Material 3
   side sheets: a standard side sheet sits beside the content on a large screen. A compact
   screen gets a bottom sheet instead. A modal with a backdrop hides the page the reader is
   judging.
6. **Show the code that gives the page you see.** Storybook's "Show code" panel.
7. **The ARIA patterns for the controls.** WAI-ARIA APG: switch (`role="switch"`) and radio
   group (`role="radiogroup"` with a label).

## Features

One new way to work with django-mvp: **a developer gives any django-mvp view a live
Configure panel for their docs or demo site.**

Stories:

- A developer adds `PlaygroundMixin` and a settings form to a view, and the page gets a
  Configure button and panel.
- A developer declares settings as `Choice`, `Toggle` or `Text` fields mapped to view
  attributes, presets (`attributes=True`), context variables (`context=`) or demo data
  (`attribute=False`).
- A developer extends `PageSettings` to get the title and width settings every page has.
- A reader changes settings and sees the page redraw. The panel stays open and keeps the focus.
- A reader copies a link that reproduces the configuration.
- A reader copies the Python for the configured view.
- A reader resets to the view's own settings.

Work that adds no new way: **replace the demo's one-page-per-configuration views with five
playgrounds** (basic page, list, form, detail, delete) and point the Page Title page's links at
them. The sidebar has two groups:

- **Basic Pages**: Basic page, List page, Form page, Detail page and Delete page.
- **Built-in Pages**: Install this app, and Error Pages.

The Full-page Map demo is removed. The basic page's Fill size shows the same thing.

A second new way, small enough to ride with the playground feature: **a developer makes any
page fill the screen with `page_width = PageWidth.FILL`.** Before this, it needed a
hand-written template with `<c-mvp.page fill>`. FILL is a fifth page size after NARROW,
MEDIUM, WIDE and FULL, because it can't be combined with any of them. `page.fill` is true
for it, and `page_view.html` passes it to `<c-mvp.page>` and `<c-mvp.container>`. A filling
container now lays out as a column, so the page content stretches. The rebuild should
rename `page_width`/`PageWidth`/`get_page_width()` to `page_size`/`PageSize`/`get_page_size()`,
since FILL sets the height as well, and keep the old names as deprecated aliases.

The page lead is capped at 80 characters (`max-w-[80ch]`) instead of `max-w-prose` (65), in the
default, inline and centred title layouts. `mvp/static/css/django-mvp.css` is rebuilt for it.
The `.br` copy is not, so the release build has to regenerate it.

Screens (the dev server serves the branch on port 8002):

| Screen | Address | State |
|---|---|---|
| Basic page playground | `/playground/page/` | `?set-page_width=fill` for a page that fills the screen |
| List playground | `/playground/list/` | Open the panel. Try `?set-records=none` for the empty state and `?set-filters=panel` |
| Form playground | `/playground/form/` | `?set-form=two_sets`, `?set-form=laid_out`, `?set-state=errors` |
| Detail playground | `/playground/detail/` | `?set-record=long`. Sign in as staff to see the edit and delete buttons |
| Delete playground | `/playground/delete/` | `?set-require_confirmation=on&set-show_related_objects=on` |

Check each at 390px and 1440px, with the panel open and closed.

## Shared pieces

| Piece | Where | Becomes |
|---|---|---|
| Settings fields `Choice`, `Toggle`, `Text`, `Number` | `mvp/playground.py` | Public API in `mvp.playground` |
| `PlaygroundForm` with `sections` | `mvp/playground.py` | Public API |
| `PageSettings` | `mvp/playground.py` | Public API. Every MVP page's title and width |
| `PlaygroundMixin` | `mvp/playground.py` | Public API |
| `python_source()` | `mvp/playground.py` | Private helper, or a template filter |
| Panel | `mvp/templates/mvp/playground/panel.html` | A Cotton component, `<c-mvp.playground>`, drawn by `base.html` |
| Panel styles | `mvp/static/css/playground.css` | Moved into the Tailwind build (`assets/`) |
| Panel script | inline in `panel.html` | `assets/js/`, bundled into `django-mvp.js` |
| `#mvp-playground-stage` wrapper | `mvp/templates/mvp/base.html` | Kept: the swap needs the page's own `extra_js` scripts inside it |

Checked against existing components first. The panel could be `<c-bottom-sheet>` on a phone,
but that is modal and covers the page, so it was not used. Nothing existing does the
desktop side column without a backdrop.

## Duplication to remove

- `TitleLayoutFromQueryMixin` in `demo/views.py`. The playgrounds' title layout setting
  replaces it.
- The Page Title page's own hand-made form (`demo/templates/demo/layout/title.html`) could
  become a playground over `PageSettings`. Not done in the prototype.
- django-mvp-tables' `TableDemoView` session and config code. Once this ships, it becomes
  a `PlaygroundMixin` with a settings form.

## The look

| File | Carried across by | Lands at |
|---|---|---|
| `mvp/templates/mvp/playground/panel.html`, `button.html` | the playground feature | `mvp/templates/cotton/mvp/playground/…` |
| `mvp/static/css/playground.css` | the playground feature | `assets/` (Tailwind layer) |
| inline script in `panel.html` | the playground feature | `assets/js/playground.js` |
| `mvp/templates/mvp/base.html` (stage wrapper and include) | the playground feature | same file |
| `demo/playgrounds.py`, `demo/menus.py`, `demo/urls.py` | the demo change | same files |

Panel layout: the panel is a modal `<dialog>` that floats over the page and never moves or
narrows it. A light veil covers the page, and a click on it, Escape or the close button
closes the panel. From 64rem it is an off-canvas card, 22rem wide, inset 0.5rem from the
end of the screen, with a shadow, and it slides in. Below 64rem it is a sheet at 58% of the
screen height with a grab bar. The Configure button (`mvp/templates/mvp/playground/button.html`,
drawn by `base.html` inside the layout's page area) sits at the page's top end, just under the
header's search and actions. It is accent-coloured, shows a count of changed settings, and
scrolls with the page. The page area gets a 2.75rem strip at its top for it, so it never
covers a title's actions. The panel's open state persists across pages in `sessionStorage`.

List page: Add sits at the end of the title's row (`mvp/templates/list_view.html`, the title's
`actions` slot), with the page's own actions, rather than in the toolbar. A list with no
filters or toolbar still has it. This is a package change, not a demo one.

Settings form: a choice is a label around a hidden radio, so it can carry a badge, such as
the record count beside "All" (`get_playground_badges()`). Several fields can each set one
key of a dict attribute (`key=`, `drops=`). Mobile and desktop columns both set `grid`, and
the code shows one `grid = {...}` line. Every field starts at what the page draws without the panel. For text, that is
what the view's getter returns (`get_page_title()` and the rest). Whatever the form holds is
what the page uses. An emptied title, eyebrow or lead leaves that part out, because the
playground overrides the getter rather than the attribute. Otherwise the getter's fallback
would bring the text back.

## Data model

None. The choice is kept in the address and in the session under `mvp.playground:<path>`.

## Decisions

- 2026-12-10: the address prefix is `set-` (`?set-page_width=narrow`), so settings
  never collide with the page's own `page`, `q` and filter parameters.
- 2026-12-10: the configuration lives in the address and in the session. The tables
  demo used only the session, and redirected the address away. The address makes a link
  shareable. The session survives the page's own filter form, which drops the query.
- 2026-12-10: an unchanged setting is never applied. A view works some values out
  for itself (a title from the model, a title layout from `MVP_CONFIG`), and those stay.
- 2026-12-10: playground forms and delete pages never write. They validate, then
  show a message and return to the page.
- 2026-12-10: the swap replaces `#mvp-playground-stage` (the shell plus the page's
  `extra_js`), so the page's own scripts run again. When a setting brings in scripts
  the page has not loaded (row sets), the page reloads in full instead.
- 2026-12-10: "A row set alone" was left out of the form playground. django-mvp
  refuses an empty `fields` on a create page, so it belongs on an update page.

- 2026-12-10, Sam: the Configure button sits at the top right of the page, under the header's
  search and actions, in a more obvious colour. The panel floats over the page as an
  off-canvas element, as in django-mvp-tables. It must never push the page in.
- 2026-12-10: the button gets its own strip above the page content, so it doesn't cover the
  detail page's Share action. The accent colour is the brand's blue.

- 2026-12-10, Sam: the title fields start filled with the page's actual text, and whatever is
  in the form is what the page uses. Emptying a field removes that part of the title, so a
  reader can turn parts off as well as change them.
- 2026-12-10, Sam: the title layouts on the list page start with Inline, selected, and have no
  separate Default. Other pages keep Default: it is a different layout (its actions move
  under the title on a phone), and it is the form, detail and delete pages' own. Each page
  selects the layout it actually draws.
- 2026-12-10, Sam: the panel is a normal modal dialog, so a click outside it closes it.
- 2026-12-10, Sam: rejected the shell layout setting (`layout_view`). It configures the whole
  app, not the page. Removed.

- 2026-12-10, Sam: Add belongs to the page, so it sits at the end of the title's row by default
  instead of in the toolbar.
- 2026-12-10, Sam: the list settings are now:
  - **List results**: mobile columns and desktop columns (from 1024px), and "Items per page" as
    a number box, where empty means one page.
  - **Records**: "Limit records" with All (and the count as a badge), Five and Empty.
  - The "demo" tag is gone.
- 2026-12-10, Sam: proposed dropping the title layouts as a view attribute and a setting. Filed
  as https://github.com/django-mvp/django-mvp/issues/846. Until it lands, the playgrounds keep
  the title layout setting.
- 2026-12-10: the sections that held example data are named for what they hold: State on the
  form page, Record on the detail and delete pages.

- 2026-12-10, Sam: the panel's header has no lead line. The title fields read eyebrow, title,
  lead, in the order the page draws them.
- 2026-12-10, Sam: a basic page playground over `MVPTemplateView` comes first. The group is
  named "Basic Pages", and the error pages and the install page move into "Built-in Pages".
  The Full-page Map demo is removed.
- 2026-12-10, Sam: Fill is a page size, not a separate toggle, because it rules out the other
  four sizes. The setting is labelled Size.
- 2026-12-10, Sam: the lead wrapped too early. It is now capped at 80 characters, the limit
  in WCAG 2.2 1.4.8 and the top of the 45 to 75 (Bringhurst) and 45 to 90 (Butterick)
  ranges, instead of 65.

- 2026-12-10, Sam: the panel's first section is named "Page title" on every page. It opens with
  "Hide page title", which sets `page_title = False`, and it holds the Info button on every
  page. On the list page it also holds the Add settings.
- 2026-12-10, Sam: a page whose title is falsy (`False`, `None` or empty) draws no title
  element at all. `page_view.html`, `form_view.html` and `list_view.html` wrap their
  `page.title` block in `{% if page.title %}`.
- 2026-12-10: a hidden title still leaves a breadcrumb. A list falls back to its model's
  plural name, a detail page to the object, and edit and delete pages to "Edit" and
  "Delete". `<title>` draws nothing for `False`.

## Faked or skipped

- Styles and script live outside the Tailwind and esbuild build. The feature moves them in.
- No tests. The rebuild needs tests for value mapping, defaults from class attributes,
  presets, context fields, the session and address round trip, reset, HX-Push-Url, the code
  output, and the full-reload path.
- `python_source()` covers enums, classes, strings, lists, tuples, dicts and lazy text. The
  rebuild should decide how to write lazy-translated text (`_("…")`) and the import lines.
- No production guard. Only the docs warning. The rebuild decides whether to add a
  setting that refuses playgrounds when `DEBUG` is off.
- Context settings (the detail page's tabs) appear in the code as a comment, because they
  are not a view attribute.
- The old demo views (`ProductQuickListView`, `ProductPanelOnlyListView`,
  `ProductManyPagesListView`, `ProductNoneListView`, `ProjectCreateView`,
  `ComplexFormDemoView`) keep their URLs because tests use them. They are gone from the
  sidebar only.
- `docs/playground.md` is a draft written so the production warning exists. It is not
  linked from `docs/index.md`.

## What it replaces

- Sidebar entries: List Page, List with Toolbar Filters Only, List with Filter Panel Only,
  Multiple Row Sets, Complex Form.
- The views and tests behind them, once the playgrounds have tests of their own. Removing
  them drops no data.
