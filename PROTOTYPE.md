# Prototype: page playgrounds

Branch `prototype-demo-configurator`. This branch is a reference and is never merged. The record
is https://github.com/django-mvp/django-mvp/issues/845 (label `prototype`).

## The idea

The demo had one page per configuration of a view: List Page, a list with toolbar filters only,
a list with the filter panel only, Multiple Row Sets, Complex Form, and so on. Each new example
added another sidebar entry. Instead there is now **one page per kind of view, with a Configure
panel**. The panel changes the view's settings, and the page redraws live under it. The
mechanics ship in django-mvp, so other packages can build demo pages for their own readers.
The docs warn against using them on a production site.

It follows the Configure dialog of django-mvp-tables' demo (`demo/views.py`, `TableDemoView`),
rebuilt as a reusable mixin.

## Principles and sources

1. **The controls come from the view's own settings, not a second copy of them.** Storybook
   Controls infers each control from the component's args (storybook.js.org/docs/essentials/controls).
   Here each field is named after a view attribute and starts at what the page draws.
2. **The form is what the page uses.** Every field starts filled with the page's real value. An
   emptied text field removes that part of the page rather than falling back to a default.
3. **Each type of setting gets its own control.** Storybook argTypes: a boolean gets a switch, a
   few options get joined buttons, a longer list gets a select, a number gets a number box, and
   text gets a text field.
4. **A configuration is a link.** Storybook keeps args in the URL. Here the address carries every
   value that differs from the view's own.
5. **Changes apply immediately.** NN/g, "Toggle-Switch Guidelines": a switch takes effect at
   once, with no Apply step.
6. **The panel floats over the page and never moves it.** It's a normal modal dialog: a light
   veil, and a click outside, Escape or the close button closes it. On a wide screen it's an
   off-canvas card at the end, and on a phone it's a bottom sheet (Material 3 side and bottom
   sheets).
7. **Show the code that gives the page you see.** Storybook's "Show code".
8. **The ARIA switch and radio group patterns** (WAI-ARIA Authoring Practices).

## Features

My reading of the work, for the split. Each entry is one new way to work with django-mvp.

### 1. Page playgrounds (new way)

**A developer gives any django-mvp view a live Configure panel for their docs or demo site.**

Stories:

- A developer adds `PlaygroundMixin` and a settings form to a view, and the page gets a
  Configure button and panel.
- A developer declares settings as `Choice`, `Toggle`, `Text` or `Number` fields. A field can
  target:
  - a view attribute (the default, or `attribute=`)
  - one key of a dict attribute (`key=`, `drops=`)
  - a preset of several attributes (`attributes=True`)
  - a context variable (`context=`)
  - demo-only data the view reads from `self.playground` (`attribute=False`)
- A developer extends `PageSettings` to get the settings every page has:
  - Page title: hide page title, eyebrow, title, lead, title layout, info button
  - Page: size
- A developer adds badges to choices with `get_playground_badges()`, such as a record count.
- A reader opens Configure, changes settings and sees the page redraw. The panel stays open
  and keeps the focus.
- A reader copies a link that reproduces the configuration.
- A reader copies the Python for the configured view from "In your view".
- A reader resets to the view's own settings.

Screens: every playground (see "Screens" below). Models: none. Depends on: nothing new.
Build first, because the demo change needs it.

### 2. A page that fills the screen (change to page width, resolve work)

**A developer makes any page fill the shell's width and height with
`page_width = PageWidth.FILL`.** Before this, it needed a hand-written template with
`<c-mvp.page fill>`, as the removed Full-page Map demo had.

Stories:

- A developer sets `page_width = PageWidth.FILL`, and the page's content stretches to the bottom
  of the screen.

Details:

- FILL is a fifth size after NARROW, MEDIUM, WIDE and FULL, because it can't be combined with
  any of them.
- `PageMixin` puts `page.fill` in the context (`mvp/views/base.py:146`, `:271`).
- `page_view.html` passes it to `<c-mvp.page>` and `<c-mvp.container>`.
- A filling container lays out as a column (`mvp/templates/cotton/mvp/container.html`).

Screen: `/playground/page/?set-page_width=fill`. Models: none. Depends on: nothing. Can be built
before or after 1.

### Changes to ways that exist (no new way)

These change what a developer or a reader already has:

- **Add sits at the end of the title's row on a list page, not in the toolbar**
  (`mvp/templates/list_view.html:11-32`, the title's `actions` slot). A list with no filters
  or toolbar still has it.
- **A page whose title is falsy draws no title element at all.** That covers `page_title = False`,
  `None` or an empty title, and the eyebrow, lead, info and actions go with it.
  `page_view.html:30`, `form_view.html:18` and `list_view.html:11` wrap the `page.title` block in
  `{% if page.title %}`. `<title>` draws nothing for `False`.
- **A hidden title still leaves a breadcrumb.** A list falls back to its model's plural name, a
  detail page to the object, and edit and delete pages to "Edit" and "Delete"
  (`mvp/views/list.py:838`, `detail.py:241`, `edit.py:404`, `edit.py:512`).
- **The page lead runs to 80 characters** (`max-w-[80ch]`) instead of `max-w-prose` (65), in the
  default, inline and centred title layouts. 80 is the WCAG 2.2 1.4.8 line-length limit, and
  the top of Bringhurst's (45 to 75) and Butterick's (45 to 90) ranges.
- **The demo is rebuilt on playgrounds.** It's the demo site only:
  - Five playgrounds (basic page, list, form, detail, delete) in `demo/playgrounds.py`.
  - The sidebar has a "Basic Pages" group (Basic page, List page, Form page, Delete page) and a
    "Built-in Pages" group (Install this app, Error Pages). The detail playground has no sidebar
    item. It stays reachable at its address and from the Page Title page.
  - Every product card opens its product's page, whether you click anywhere on the card or on
    View (`<c-card href>` in `demo/templates/cards/product_card.html`). The card's delete
    button still works.
  - The Full-page Map demo is removed.
  - The Page Title page's "other page types" links open the playgrounds at the chosen layout.
  - Depends on 1, and on 2 for the basic page's Fill size.
- **Two icon names** added to the shipped icon pack: `configure` and `code` (`mvp/utils.py:164-165`).

Related and separate: https://github.com/django-mvp/django-mvp/issues/846 proposes dropping the
title layouts. If it lands, the Title layout setting leaves `PageSettings`, and
`TITLE_LAYOUTS` goes with it.

## Screens

The dev server serves the branch on port 8002 (`http://devserver:8002`). No seeding is needed:
the demo's own data (33 products, 8 categories) is enough. Sign in as `super.user@example.com` /
`password` to see the detail page's edit and delete buttons, or stay signed out to see the page
without them. Check each screen at 390px and 1440px, with the panel closed and open.

| Screen | Address | States worth opening |
|---|---|---|
| Basic page | `/playground/page/` | `?set-page_width=fill`, `?set-hide_title=on`, `?set-page_eyebrow=` |
| List page | `/playground/list/` | `?set-filters=panel`, `?set-filters=none`, `?set-records=none`, `?set-grid_mobile=2&set-grid_desktop=4`, `?set-paginate_by=3` |
| Form page | `/playground/form/` | `?set-form=rows`, `?set-form=two_sets`, `?set-form=laid_out`, `?set-state=errors` |
| Detail page (no sidebar item) | `/playground/detail/` | `?set-record=long`, `?set-record=bare`, `?set-local_menu=` |
| Delete page | `/playground/delete/` | `?set-require_confirmation=on&set-show_related_objects=on` |
| Page Title page | `/layout/title/` | Its links to the playgrounds |

`?set-reset=1` on any of them returns to the view's own settings.

## Shared pieces

| Piece | Where | Becomes |
|---|---|---|
| `SettingMixin` and the fields `Choice`, `Toggle`, `Text`, `Number` | `mvp/playground.py:59-177` | Public API in `mvp.playground` |
| `PlaygroundForm` with `sections` | `mvp/playground.py:179` | Public API |
| `PageSettings`, `TITLE_LAYOUTS`, `PAGE_WIDTHS` | `mvp/playground.py:201-248` | Public API: what every page has |
| `python_source()` | `mvp/playground.py:251` | Private helper |
| `PlaygroundMixin` | `mvp/playground.py:276-567` | Public API |
| Panel | `mvp/templates/mvp/playground/panel.html` | A Cotton component, `<c-mvp.playground>`, drawn by `base.html` |
| Configure button | `mvp/templates/mvp/playground/button.html` | A Cotton component, `<c-mvp.playground.trigger>` |
| Panel script | inline in `panel.html:137-247` | `assets/js/playground.js`, bundled into `django-mvp.js` |
| Panel styles | `mvp/static/css/playground.css` | A layer in the Tailwind build (`assets/`) |
| `#mvp-playground-stage` wrapper and the two includes | `mvp/templates/mvp/base.html:124-125, 202, 243-245` | Kept: the swap needs the page's own `extra_js` inside it |

Existing components checked first:

- `<c-modal>` and `<c-bottom-sheet>` were considered for the panel. The panel needs to be a
  sheet on a phone and a card at the end on a wide screen, and to stay open across htmx swaps.
  Neither does both, so it's its own `<dialog>`.
- The fields render with daisyUI's `toggle`, `join`, `btn`, `input`, `select` and `textarea`
  classes.

## Duplication to remove

- `TitleLayoutFromQueryMixin` and `TITLE_LAYOUTS` in `demo/views.py`. The playgrounds' title
  layout setting replaces the `?title_layout=` query. The old views still use it.
- The Page Title page's hand-made form (`demo/templates/demo/layout/title.html`) could become a
  playground over `PageSettings`.
- The demo views the playgrounds replace (see "What it replaces").
- django-mvp-tables' `TableDemoView` session and settings code. Once this ships, it becomes a
  `PlaygroundMixin` with a settings form.

## The look

| File | Carried across by | Lands at |
|---|---|---|
| `mvp/templates/mvp/playground/panel.html` | 1 | `mvp/templates/cotton/mvp/playground/index.html` |
| `mvp/templates/mvp/playground/button.html` | 1 | `mvp/templates/cotton/mvp/playground/trigger.html` |
| `mvp/static/css/playground.css` | 1 | `assets/` (Tailwind layer) |
| inline script in `panel.html` | 1 | `assets/js/playground.js` |
| `mvp/templates/mvp/base.html` (stage wrapper, includes) | 1 | same file |
| `mvp/templates/page_view.html` (`:fill`) and `mvp/templates/cotton/mvp/container.html` (column) | 2 | same files |
| `mvp/templates/list_view.html` (Add in the title row, no title when falsy) | changes | same file |
| `mvp/templates/page_view.html`, `form_view.html` (no title when falsy) | changes | same files |
| `mvp/templates/cotton/mvp/page/title/{default,inline,centred}.html` (lead to 80ch) | changes | same files |
| `demo/playgrounds.py`, `demo/templates/demo/basic_page.html`, `demo/menus.py`, `demo/urls.py`, `demo/templates/cards/product_card.html` | demo | same files |

**Panel:**

- A modal `<dialog>` that floats over the page and never moves or narrows it.
- A light veil (18% black) covers the page.
- From 64rem it's a card 22rem wide, inset 0.5rem from the screen's top, bottom and end, with a
  shadow, and it slides in.
- Below 64rem it's a sheet at 58% of the screen height, with a grab bar. Dragging down closes it.
- Head: "Configure this page" and a close button. There's no lead line.
- Body: the sections, then "In your view" with a Copy button over the code.
- Foot: "n settings changed" or "The view's own settings", Copy link and Reset.
- Its open state persists across pages in `sessionStorage`.

**Configure button:**

- In the page area at its top end, just under the header's search and actions, in a 2.75rem
  strip of its own so it never covers a title's actions.
- Accent-coloured (the brand blue), `btn-sm`, with the sliders icon and a badge counting the
  changed settings.
- It scrolls with the page.

**Controls:**

- Switches are daisyUI `toggle-primary toggle-sm`.
- Choices are joined `btn-sm` labels around hidden radios. The chosen one is drawn in the
  neutral colour, and a choice can carry a `badge-xs`. Joined buttons are used for up to five
  options when their labels total 32 characters or fewer, and a `select` otherwise.
- Text uses `input-sm`, the lead uses `textarea-sm`, and numbers use `input-sm type=number`.
- Section headings are small uppercase legends.

**Sections on each playground:**

- Every page: **Page title** (hide page title, eyebrow, title, lead, title layout, info button)
  and **Page** (size: Narrow, Medium, Wide, Full, Fill).
- Basic page: adds Actions to Page title.
- List page:
  - Page title also has Add button and Add in a dialog.
  - **Toolbar**: filters (Both, Toolbar, Panel, None).
  - **List results**: mobile columns 1 to 2, desktop columns 1 to 4 from 1024px, and items per
    page.
  - **Records**: limit records (All with the count, Five, Empty), and the empty state's
    heading and message.
- Form page:
  - **Form**: the form preset (fields, fields and a row set, two row sets, laid out with a
    helper), back to the list, and the success message.
  - **State**: blank or with errors.
- Detail page:
  - **Actions**: back to the list, edit, delete, share.
  - **Navigation**: tabs under the header.
  - **Record**: typical, long text, bare, with orders.
- Delete page:
  - **Delete**: list what goes with it, type the name to confirm, the confirmation label, back
    to the list.
  - **Record**.

## Data model

None. A configuration is kept in the address (`?set-<field>=`) and in the session under
`mvp.playground:<path>`, as the values that differ from the view's own.

## How the mixin works

- `setup()` reads the values sent:
  - the `set-` query when present, otherwise the session
  - `?set-reset` clears them
- Each sent value is checked by its field and applied to the view before anything reads it.
  Text overrides the getter (`get_page_title`) as well as the attribute, because a getter
  falls back to the view's own text when the attribute is empty. `False` does the same, which
  is how a hidden title stays hidden.
- `get_context_data()` works out each field's own value by asking the view's getters with the
  panel's values lifted off it. From that it records the changes, the session, the code and
  the panel's context.
- `render_to_response()` sends `HX-Push-Url` with the address of the changes, when the panel
  asked for the page.
- The panel's form asks with htmx on every input (250ms delay). It swaps
  `#mvp-playground-stage` and refreshes the summary and the code out of band. When the new page
  needs a script or stylesheet the current page hasn't loaded (row sets), it loads the page in
  full instead.

## Decisions

Decided while building:

- The address prefix is `set-`, so settings never collide with `page`, `q` or a filter.
- The address and the session both keep the choice. The address makes a link shareable. The
  session survives the page's own filter form, which drops the query.
- A setting the reader hasn't sent is left to the view. Its own value is only read, so a title
  from the model or a layout from `MVP_CONFIG` stays as it is.
- Playground forms and delete pages validate and then write nothing.
- "A row set alone" is left out of the form playground, because django-mvp refuses an empty
  `fields` on a create page.
- The Configure button gets its own strip, so it doesn't cover the detail page's Share action.
- The two column settings write one `grid = {...}` line in the code.
- "Fill the screen" became a real view setting rather than something only the demo can do.
- A hidden title still leaves a breadcrumb, which would otherwise read "False".

Sam, 2026-12-10:

- The Configure button sits at the top right of the page, under the header's search and
  actions, in a more obvious colour.
- The panel floats over the page as an off-canvas element. Pushing the page in is rejected.
- The panel is a normal modal dialog, so a click outside closes it.
- The settings start filled with the page's own values, and the form is always what the page
  uses. Emptying a field removes that part.
- The list page's title layouts start with Inline and have no separate Default. Other pages
  keep Default, because it's a different layout and it's their own.
- The shell layout setting is rejected. It configures the whole app, not the page.
- Add belongs to the page, so it sits at the end of the title's row by default.
- The list page's settings:
  - mobile and desktop columns
  - "Items per page" as a number box
  - "Limit records" with All (with the count), Five and Empty
  - "List results" and "Records" as the section names
  - no "demo" tag
- Dropping the title layouts is proposed in https://github.com/django-mvp/django-mvp/issues/846.
- The panel's header has no lead line. The title fields read eyebrow, title, lead.
- A basic page playground over `MVPTemplateView` comes first. The groups are "Basic Pages" and
  "Built-in Pages". The Full-page Map demo is removed.
- Fill is a page size, not a separate toggle.
- The lead wrapped too early. It's now capped at 80 characters.
- The first section is "Page title" on every page. It has "Hide page title" (`page_title =
  False`) and the Info button, and on the list page the Add settings too.
- A page whose title is falsy draws no title element at all.
- The detail page has no sidebar item, because it shows nothing the basic page doesn't. A
  product's own page stays, and the list's cards open it.
- The prototype is accepted, to be orchestrated.

## Faked or skipped

| What | Who does it properly |
|---|---|
| No tests for the playground. It needs tests for value mapping, own values from getters, keyed and preset fields, context fields, the address and session round trip, reset, `HX-Push-Url`, the code output, hidden titles and the full-reload path | 1 |
| The test suite isn't updated for the package changes. See "Tests that fail on the branch" | 2 and changes |
| The panel's styles and script live outside the Tailwind and esbuild build | 1 |
| `mvp/static/css/django-mvp.css` is rebuilt for `max-w-[80ch]`, but its `.br` copy isn't | changes |
| `python_source()` writes lazy text as a plain string and writes no import lines | 1 |
| No production guard, only the docs warning. Decide whether a setting refuses playgrounds when `DEBUG` is off | 1 |
| Context settings (the detail page's tabs) appear in the code as a comment | 1 |
| `PageSettings.page_info` turns on a generic sentence, not the view's own text, when the view has none | 1 |
| `docs/playground.md` is a draft. It isn't linked from `docs/index.md`, and it says nothing about `PageWidth.FILL` or hidden titles | 1, 2, changes |
| The old demo views keep their URLs because tests use them | demo |
| `<c-mvp.container>`'s `width` prop doesn't list `fill` | 2 |
| The product card shows lorem ipsum when a product has a description and the description when it has none (`{% if not product.description %}`, an existing inversion) | demo |
| Accessibility: the panel's radio groups are labelled, but there is no live announcement when the page redraws, beyond the changed count | 1 |

## Tests that fail on the branch

The suite was run on the branch on 2026-12-10, before the last round (product cards and the
Detail page sidebar item): 26 failed, 6 errors, 2869 passed. Every failure is an expected
change, grouped by cause:

| Cause | Tests | Who updates them |
|---|---|---|
| Add moved from the toolbar to the title row | `tests/test_views/test_list.py`: `TestListPageToolbar` (4), `TestListPageOneToolbar` (1), `TestListPageEmptyState::test_no_records_opens_the_create_dialog_when_the_page_has_one`. `tests/test_templates.py`: `TestPageTitleArgumentsOnEveryPage` (2, `[list]`) | changes (Add in the title row) |
| The title is wrapped in `{% if page.title %}` | `tests/test_templates.py::TestPageViewSideBlock` (3) | changes (no title when falsy) |
| Breadcrumb fallbacks | `tests/test_views/test_detail.py::TestPageObjectMixin` (3), `tests/test_views/test_edit.py::TestUpdateViewRendering::test_US4_update_delete_link_absent_when_not_configured` | changes (breadcrumb) |
| The container's fill branch became a column | `tests/test_components/test_container.py::TestContainerWidth` (2), `tests/test_components/test_print_e2e.py::TestPrintingAPage::test_a_filled_page_with_nothing_to_flow_prints_at_its_bounded_height` | 2 |
| The Full-page Map page (`/layout/full-page/`) is removed | `tests/test_full_page_fill_e2e.py` (7), `tests/test_demo/test_full_page_footer.py` (1), and the 6 errors in `tests/test_components/test_app_sidebar_e2e.py`, whose page is `/layout/full-page/` | 2 (move them to a page with `PageWidth.FILL`) and demo |


## What it replaces

- **Sidebar entries:** List Page, List with Toolbar Filters Only, List with Filter Panel Only,
  Multiple Row Sets, Complex Form, Full-page Map, Detail page.
- **Demo views** that can go once the playgrounds are tested: `ProductQuickListView`,
  `ProductPanelOnlyListView`, `ProductManyPagesListView`, `ProductNoneListView`,
  `ProductPlainListView`, `ProjectCreateView`, `ComplexFormDemoView`, and their URLs and tests.
  Removing them drops no data.
- **Already removed on the branch:** `full_page_map_demo`, `demo/templates/demo/full_page_map.html`
  and its URL.
- **The `?title_layout=` query** on the old product views (`TitleLayoutFromQueryMixin`).

## The build

Accepted by Sam on 2026-12-10. The work is split as follows.

**One feature, with its own specification: page playgrounds** (section 1). Stories:

1. A developer gives a view a Configure panel: `PlaygroundMixin`, a settings form, the four
   field types, `PageSettings`, choice badges.
2. A reader configures the page and watches it redraw, and resets it to the view's own settings.
3. A reader takes a configuration away: a link that reproduces it, or the Python for the view.

It builds every shared piece in "Shared pieces", the panel's script and styles in the asset
build, and the `configure` and `code` icons.

**Resolve work, first pull request (starts at once):**

- `PageWidth.FILL` as a fifth page size. Page width is specified in FS-003 (Page layout), so
  this adds a story to FS-003. The names stay `page_width`, `PageWidth` and `get_page_width()`:
  no rename. The Full-page Map demo moves onto `PageWidth.FILL`, with its tests.
- Add at the end of the title's row on a list page (FS-005, List pages).
- A falsy title draws no title element, and a hidden title still leaves a breadcrumb (FS-003).
- The page lead runs to 80 characters (FS-003).

**Resolve work, second pull request (after the feature merges):** the demo rebuilt on the five
playgrounds, as in "Changes to ways that exist". It removes the Full-page Map demo and moves its
tests to the basic playground at Fill, removes the old demo views, their URLs and tests and
`TitleLayoutFromQueryMixin`, and fixes the product card's inverted description test.

**Not in this build:**

- The Page Title page keeps its hand-made form.
- django-mvp-tables' `TableDemoView` moving onto `PlaygroundMixin` belongs to that repository.
- Dropping the title layouts stays with https://github.com/django-mvp/django-mvp/issues/846.
