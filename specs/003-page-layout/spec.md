# FS-003: Page layout

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

Inside the shell (FS-001), every page drawn by a django-mvp view has the same structure: a
container of the page's width, a title area, an optional side panel, the content and a footer
toolbar. A developer configures that page from the view class through `PageMixin` (title and its
parts, title layout, width, breadcrumbs, an explanation of the page) and changes any region from a
template through the `page.*` blocks of `page_view.html`. `MVPTemplateView` is the plain page view
built on it. A user of the site meets the same arrangement on every page, opens the page's
explanation, and reaches its side panel on any screen.

## User stories

### US-1 — A developer configures a page from its view — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer sets class attributes, or overrides the matching `get_*()` method, to give the page
its title, eyebrow, lead, actions, explanation, breadcrumb trail, title layout and width. For a page
that is only a template, they subclass `MVPTemplateView`.

**Acceptance scenarios**

1. **Given** a view with `page_title`, `page_eyebrow`, `page_lead` and `page_actions`, **When** the
   page is drawn, **Then** the title area draws each in the page's title layout, and draws nothing
   for an empty one.
2. **Given** a view with `page_title = False`, or a `get_page_title()` that returns `None` or an
   empty string, **When** the page is drawn, **Then** there is no title area at all: no `<h1>`,
   eyebrow, lead, info trigger or actions, and the browser tab's title draws nothing for it.
   **Given** a detail, update or delete view in that state, **Then** the breadcrumb trail
   still ends with a step: the object, "Edit" or "Delete". **Given** a list view, **Then** it
   draws no trail unless its view declares one.
   **Given** a template whose own `page.heading` block is empty, **Then** there is no `<h1>` and
   the info trigger is still drawn when there is `page_info`.
3. **Given** a `page_info` dictionary with a `text`, **When** the page is drawn, **Then** an info icon
   sits beside the title and opens a dialog with that text and the `page_info_actions` buttons.
   **Given** every other key of the dictionary, **Then** it is passed on to the dialog, so a view
   can widen it with `size`. **Given** no `text`, **Then** no icon is drawn, whatever
   `page_info_actions` holds.
4. **Given** a view that sets no `page_title_layout`, **When** the page is drawn, **Then** the title
   uses `MVP_CONFIG["page_title"]["layout"]` for the view's `page_type`. **Given**
   `page_title_layout`, **Then** that layout wins.
5. **Given** a title layout name that is neither shipped nor a Cotton component of the project,
   **When** the page is drawn, **Then** `ImproperlyConfigured` names the value and the view.
   **Given** such a name in settings, **Then** system check `mvp.E003` reports it at startup.
6. **Given** `page_width = PageWidth.MEDIUM`, **When** the page is drawn, **Then** the page sits in
   an 896px centred column. **Given** a value outside `PageWidth`, **Then** `ValueError` is raised.
9. **Given** a page lead longer than one line, **When** it is drawn in the default, inline or
   centred title layout, **Then** it wraps at 80 characters, the line length WCAG 2.2 success
   criterion 1.4.8 allows.
7. **Given** `breadcrumbs` or `get_breadcrumbs()`, **When** the page is drawn, **Then** the trail is
   drawn in the shell's header (FS-001).
8. **Given** a subclass of `MVPTemplateView` with no `template_name`, **When** its URL is visited,
   **Then** a placeholder page saying the page has no template yet is drawn, not an error. Under
   `DEBUG` it also names the view class and the path.

### US-2 — A developer lays out one page in a template — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer extends a page template and fills a `page.*` block to replace one region or one
part of the title, adds a side panel, writes a title layout of their own, or makes the page fill
the shell's height.

**Acceptance scenarios**

1. **Given** a template extending `page_view.html` (or any view template) that fills
   `page.content`, **When** it is drawn, **Then** that content sits under the title in the page's
   container, and the shell, title and footer are unchanged.
2. **Given** a template that fills `page.eyebrow`, `page.heading`, `page.lead` or `page.info`,
   **When** it is drawn, **Then** that part alone is replaced, in whatever layout the page uses.
   **Given** the block filled with nothing, **Then** that part is removed and no empty element is
   drawn.
3. **Given** a template that fills `page.actions`, **When** it is drawn, **Then** it replaces every
   action the block held, and `{{ block.super }}` keeps them.
4. **Given** a template that fills `page.side` with `<c-mvp.page.side label="…">`, **When** the
   page is drawn on a wide screen, **Then** the panel is a column beside the title and content,
   sticking under the header. **Given** `page.side` empty, **Then** the page is drawn with no
   extra wrapper.
5. **Given** a Cotton component of the project's own named as a title layout, **When** a page is
   drawn, **Then** it receives the `eyebrow`, `heading`, `lead`, `info` and `actions` slots and
   every `page.*` title block reaches it.
6. **Given** `<c-mvp.page fill>`, **When** the page is drawn, **Then** it fills the height the
   shell gives it, and content with `h-full` can scroll inside it.
7. **Given** a template that does not extend a page template, **When** it calls
   `<c-mvp.page.layout>`, `<c-mvp.page.title>` or `<c-mvp.container width="…">`, **Then** it draws
   what a page view draws for the same arguments.

### US-3 — A user reads a page and reaches its side panel on any screen — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

A visitor finds the title, the page's actions and its content in the same places on every page,
reads the page's explanation, and opens the side panel on a narrow screen.

**Acceptance scenarios**

1. **Given** a page with an info icon, **When** the visitor activates it, **Then** a dialog explains
   the page, with any buttons the view set at its foot.
2. **Given** a side panel with `collapse="drawer"` below its breakpoint, **When** the visitor
   activates `<c-mvp.page.side.toggle>`, **Then** the panel opens from its edge, the rest of the page
   is dimmed and `inert`, and focus moves to its close button and stays inside it.
3. **Given** an open drawer, **When** the visitor presses Escape, the close button or the dimmed
   page, **Then** it closes and focus returns to the toggle. Following a link to a place on the same
   page closes it and moves focus there.
4. **Given** a sticky panel taller than the space under the header, **When** the visitor scrolls,
   **Then** the panel moves with the page until its end is in view and holds there, with no
   scrollbar of its own.
5. **Given** a narrow screen and `collapse="stack"`, **When** the page is drawn, **Then** the panel
   is a full-width block before or after the content, with no button.

### US-4 — A developer makes a page fill the screen — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/840

The developer sets `page_width = PageWidth.FILL` on a view, for a page given over to one widget
such as a map, a chart or an editor, without writing a template that marks the page by hand.

**Acceptance scenarios**

1. **Given** a view with `page_width = PageWidth.FILL` and the default template, **When** the page
   is drawn, **Then** the page's content stretches to the bottom of the shell and content with
   `h-full` can scroll inside it, as it does for `<c-mvp.page fill>` in US-2.
2. **Given** `PageWidth.FILL`, **When** the page context is built, **Then** `page.fill` is true,
   and it is false for every other width.
3. **Given** `<c-mvp.container width="fill">`, **When** it is drawn, **Then** it draws what
   `<c-mvp.container fill>` draws: the whole width and height, laid out as a column.

## Behaviour

### `PageMixin` (`mvp.views.base`)

| Attribute | Method | Default | Meaning |
|---|---|---|---|
| `page_title` | `get_page_title()` | `""` | Heading text; also the browser tab title. `False` draws no title area |
| `page_eyebrow` | `get_page_eyebrow()` | `""` | Short line above the title |
| `page_lead` | `get_page_lead()` | `""` | A sentence or two under the title |
| `page_actions` | `get_page_actions()` | `[]` | Dicts spread onto daisy-cotton's `c-button` |
| `page_info` | `get_page_info()` | `{}` | The info dialog: `text` is the explanation (a safe string is written as markup), `title` and `id` replace its heading and id, and every other key goes onto the dialog |
| `page_info_actions` | `get_page_info_actions()` | `[]` | Buttons at the dialog's foot |
| `page_title_layout` | `get_page_title_layout()` | `None` | Layout name; `None` reads the setting for `page_type` |
| `page_type` | — | `"page"` | `page`, `form`, `detail`, `delete`, `list` or `table` |
| `page_class` | `get_page_class()` | `""` | Appended to `mvp-page` |
| `page_width` | `get_page_width()` | `PageWidth.WIDE` | `PageWidth` value |
| `breadcrumbs` | `get_breadcrumbs()` | `[]` | Steps `{text, href?, icon?}`, drawn by the shell header |

`get_page_title_args()` gathers eyebrow, title, lead, actions, info and info actions into one dict.
`get_page_context()` puts `page` in the context with keys `title`, `title_args`, `title_layout`,
`class`, `breadcrumbs`, `info`, `info_actions`, `width` and `fill`. `page_actions` keys are written into
the button's attributes, so they must never hold user data.

`PageWidth` (`mvp.views.PageWidth`): `NARROW` 672px (`max-w-2xl`), `MEDIUM` 896px (`max-w-4xl`),
`WIDE` the standard container up to 1536px, `FULL` the whole screen. All centred. `FILL` is the
whole screen and the shell's full height, laid out as a column; it cannot be combined with another
width, because it sets the height as well. Form, create,
update and delete views default to `NARROW` (FS-004); no packaged template widens a page because of
its contents.

`BaseTemplateNameMixin` appends `base_template_name` to the view's template candidates and raises
`ImproperlyConfigured` when it is unset, so a project template like `myapp/product_detail.html`
wins and the packaged template is the fallback.

`MVPTemplateView(PageMixin, TemplateView)`: `template_name` defaults to
`mvp/placeholder_view.html`; under `DEBUG` the context gets `placeholder_source` naming the view and
path. `page_type` is `page`.

### Title layouts

`MVP_CONFIG["page_title"]["layout"]` is one name for every page or a dict by page type. Default:
`page`, `form`, `detail`, `delete`: `default`; `list`: `inline`; `table`: `compact`. A page type not
in the dict draws `default`.

| Layout | Arrangement |
|---|---|
| `default` | Eyebrow, title and lead in one column; actions beside them from `md`, under them below |
| `inline` | Actions at the end of the title's row at every width; lead below |
| `centred` | Everything centred, actions under the lead |
| `compact` | One row: eyebrow, title, info trigger; lead where there is room; actions at the end |

`mvp.utils.title_layout_component(name)` (also a filter in `{% load mvp %}`) returns
`mvp.page.title.<name>` for a shipped name, the name itself for an existing project component, and
raises `ImproperlyConfigured` otherwise. `mvp.utils.TITLE_LAYOUTS` lists the shipped names. On list
pages the Add button follows the view's actions at the end of the title's row (FS-005); on detail
pages the view's actions come before Edit and Delete. The lead's width is capped at 80 characters
in `default`, `inline` and `centred`.

### `page_view.html` and its blocks

`page_view.html` extends `page_base_template` from the context, else `base.html`, and fills
`content` with `<c-mvp.page>` → `<c-mvp.container :width="page.width">` → blocks:

| Block | Region |
|---|---|
| `page.header` | Above the title; empty |
| `page.content-wrapper` | The content region, title included (`pt-4 md:pt-8`) |
| `page.side` | The side panel; empty draws none |
| `page.title` | The whole title area, drawn by `<c-mvp.page.title :layout="page.title_layout">` |
| `page.eyebrow`, `page.heading`, `page.lead`, `page.info`, `page.actions` | One part of the title each, filled from `page.title_args` |
| `page.content` | The page body; the usual override |
| `page.footer` | The bottom toolbar (`<c-mvp.toolbar bottom>`) |

Overriding `content` in a template that extends a view template discards all of this; a template
overrides a `page.*` block instead. `list_view.html`, `detail_view.html`, `form_view.html`,
`delete_view.html`, `mvp/dashboard.html`, `mvp/landing.html` and `mvp/placeholder_view.html` all
build on `page_view.html`.

### Components

| Component | Props | Notes |
|---|---|---|
| `<c-mvp.page>` | `fill`, `gap` (6), `class` | `fill` adds `mvp-page-fill h-full`, which the shell keys off to give the page the shell's height; without it the page has `mb-16` |
| `<c-mvp.container>` | `width` (`narrow`/`medium`/`wide`/`full`/`fill`), `fill`, `class` | Same widths as `PageWidth`. A filling container is a flex column |
| `<c-mvp.page.content>` | `gap` (4), `class` | `flex-1 min-h-0` body region; other attributes reach its root |
| `<c-mvp.page.layout>` | `class`; slots `header`, `side`, default | Arranges title, content and panel; draws no wrapper without a panel. Reads the panel's side from `data-mvp-side-position` |
| `<c-mvp.page.title>` | `layout`, `title`, `eyebrow`, `lead`, `info`, `info_actions`, `inline_actions`, `class`; slots `heading`, `info_trigger`, `actions` | `inline_actions` with no `layout` draws `inline` |
| `<c-mvp.page.info>` | `info`, `title`, `actions` | Nothing drawn without `info.text` |
| `<c-mvp.page.side>` | `label` (required), `id` (`page-side`), `width` (`sm` 14rem / `md` 16rem / `lg` 20rem), `breakpoint` (`lg`/`xl`/`2xl`, default `xl`; `False` never a column), `collapse` (`drawer`/`stack`), `align` (`title`/`content`), `position` (`end`/`start`), `sticky` (`True`), `class` | A named landmark; its `<aside>` is `{id}-panel`. While moving, the root carries `--mvp-page-side-top`. On a filled page it is full height, not sticky, and scrolls inside itself |
| `<c-mvp.page.side.toggle>` | `for` (`page-side`), `text` (required), `icon`, `count`, `size`, `compact`, `class` | Reports `aria-expanded`; hidden from the panel's breakpoint up, when no drawer panel exists, and under `stack` |

Side panel edge cases: widening past the breakpoint with the drawer open closes it and releases
`inert`; a drawer with no toggle on the page is not shown and nothing in it takes focus; an htmx
swap that replaces an open panel releases `inert` without moving focus; one panel per page.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- Page configuration lives on the view as an attribute with a `get_*()` hook, gathered under one
  `page` context key, so a subclass changes one value in one line and templates see where each
  value came from.
- The width is always the view's choice, never inferred from the page's contents.
- Title layouts are named Cotton components; a project's own is named the same way, and an unknown
  name fails loudly rather than falling back (docs/adr/0037-page-title-layouts-are-named-cotton-components.md).
- A page whose title is falsy draws no title area, because an empty `<h1>` is announced with no
  name and the eyebrow, lead, info trigger and actions mean nothing without it. A view that
  derives a title (a list, detail or form view) is hidden with `page_title = False`, because an
  empty string there means "use the derived one".
- A filled page is bounded to the shell's height, not merely at least as tall
  (docs/adr/0015-a-filled-page-is-bounded-not-merely-at-least-as-tall.md).
- The side panel's default breakpoint is `xl`: at `lg` with the app sidebar open the content column
  would be too narrow to read.
- A tall sticky panel moves with the page instead of scrolling inside itself, so there is no second
  scrollbar and its last controls stay reachable
  (docs/adr/0036-a-tall-side-panel-moves-with-the-page.md).
- Side panel behaviour lives in registered Alpine components
  (docs/adr/0035-behaviour-lives-in-registered-alpine-components.md).
- `MVPTemplateView` renders a placeholder rather than a 500 so a project can wire menus and URLs
  before writing every template.

## Out of scope

- The shell around the page, the header's breadcrumb trail and the right sidebar: FS-001.
- What form, list and detail pages put into these blocks: FS-004, FS-005, FS-008.
- The home, dashboard and landing pages: FS-012.

## Code

- `mvp/views/base.py` (`PageMixin`, `PageWidth`, `BaseTemplateNameMixin`), `mvp/views/extra.py` (`MVPTemplateView`)
- `mvp/utils.py` (`title_layout_component`, `TITLE_LAYOUTS`), `mvp/checks.py` (`page_title_layout_messages`)
- `mvp/templates/page_view.html`, `mvp/templates/mvp/placeholder_view.html`
- `mvp/templates/cotton/mvp/page/` (`index.html`, `content.html`, `layout.html`, `info.html`, `title/`, `side/`), `mvp/templates/cotton/mvp/container.html`
- `assets/js/page_side.js`, `assets/js/page_side_column.js`
- Docs: `docs/views.md` (Page basics, Page width, Placeholder default), `docs/layout.md` (Side panel, Page title, Template blocks, Full-page content), `docs/components.md`
