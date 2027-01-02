# Component Reference

All UI in django-mvp is built from [django-cotton](https://github.com/wrabit/django-cotton)
components. The shell, pages, forms and menus are this package's own. The basic
components, such as the button and the alert, come from
[daisy-cotton](https://github.com/django-mvp/daisy-cotton) (see
[Basic components from daisy-cotton](#basic-components-from-daisy-cotton)). Components
expose a deliberately small attribute API; when the attributes aren't enough,
**override the component's template** by placing a file at the same path in your project
(e.g. `templates/cotton/mvp/page/title.html` replaces `<c-mvp.page.title>`).

## Names and the `mvp.` prefix

The components this package owns live under `mvp/templates/cotton/mvp/`, so their tags
start with `mvp.`: `<c-mvp.page.list>`, `<c-mvp.page.list.empty>`. The icon, the app shell,
the card, the dialog and the bottom sheet are the exceptions. No other component this package keeps shares a name with one from [daisy-cotton](https://github.com/django-mvp/daisy-cotton).

- **The card and the dialog override daisy-cotton's.** `<c-card>` and `<c-modal>` are
  this package's, built from header, body and footer parts (`<c-card.header>`,
  `<c-card.body>`, `<c-card.footer>`, `<c-modal.header>`, `<c-modal.body>`,
  `<c-modal.footer>`). They sit at `cotton/card/` and `cotton/modal/` in this
  package, ahead of daisy-cotton's in `INSTALLED_APPS`, so every caller, daisy-cotton's own
  templates included, gets them. See
  [ADR 0047](adr/0047-the-card-and-the-modal-override-daisy-cottons.md).

- **The bottom sheet is `<c-bottom-sheet>`.** It and its parts, `<c-bottom-sheet.view>` and
  `<c-bottom-sheet.trigger>`, carry no `mvp.` prefix. Cotton snake-cases the name, so they
  live under `mvp/templates/cotton/bottom_sheet/`, and a project overrides one at
  `templates/cotton/bottom_sheet/…`.

- **The app shell's components are `<c-app.…>`.** `<c-app.sidebar>`,
  `<c-app.header>`, `<c-app.navbar>`, `<c-app.main>` and `<c-app.footer>`
  live under `mvp/templates/cotton/app/` and carry no `mvp.` prefix. A project overrides
  one at `templates/cotton/app/…`.

- **`<c-icon>` keeps its bare name for good.** daisy-cotton ships a plain icon and
  expects a project to replace it when it wants icons looked up by name. This package's
  icon is that replacement, so it has to sit at the same name to reach every caller,
  daisy-cotton's own components included.
- **The basic components use daisy-cotton's bare names.** `<c-button>`, `<c-alert>`
  and the rest of [the sixteen](#basic-components-from-daisy-cotton) are daisy-cotton's.
  This package ships no template for any of them.
- **A project overrides a component at the same path** under its own
  templates: `templates/cotton/mvp/page/title.html` for `<c-mvp.page.title>`.

Conventions:

- Directory = namespace: `cotton/mvp/page/list/empty.html` → `<c-mvp.page.list.empty>`.
- Hyphens in a tag become underscores in the filename: `<c-mvp.data-field>` resolves to
  `cotton/mvp/data_field.html`, `<c-mvp.actions.theme-controller>` to
  `cotton/mvp/actions/theme_controller.html`. A tag can never contain an underscore.
- `index.html` is the namespace root: `cotton/card/index.html` is `<c-card>`,
  and the files beside it (`header.html`) are `<c-card.header>`. Cotton tries
  `<name>.html` first and falls back to `<name>/index.html`.
- `class` adds CSS classes to the root element; other unrecognized attributes pass
  through to the root element (`href`, `id`, Alpine directives, ...) on components whose
  root spreads them. A few components that render fixed markup — `<c-mvp.section.hero>`,
  `<c-mvp.placeholder.card>` — deliberately accept only their declared attributes.
- Icon attributes take [easy-icons](getting-started.md#configure-icons) names.
- The widget list in [`MVP_CONFIG`](layout.md), `layout.navbar.end`, is a list of
  component names, not template paths:
  `"mvp.actions.theme-controller"` renders `<c-mvp.actions.theme-controller />`.

## Basic components from daisy-cotton

Sixteen basic components come from [daisy-cotton](https://github.com/django-mvp/daisy-cotton),
which is installed with django-mvp. This package ships no template for any of them, and its
own pages call them the way your pages do. daisy-cotton's README and its component gallery
(`python manage.py runserver` from a checkout) document each one, and every template in
daisy-cotton starts with a description of the attributes it takes.

| Tag | What it is | Documentation |
| --- | --- | --- |
| `<c-button>` | a button, or a link drawn as one | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-alert>` | a message banner; `variant` is `info`, `success`, `warning` or `error` | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-badge>` | a small label or count | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-avatar.group>` | a row of avatars; pass the overlap in `class`, for example `class="-space-x-6"` | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-breadcrumbs>` | a breadcrumb trail | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-breadcrumbs.item>` | one step of a trail | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-divider>` | a section break with an optional label | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-link>` | a styled link | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-dock>` | a bottom navigation bar | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-dock.item>` | one item of a dock | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-mockup.browser>` | a browser frame | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-mockup.code>` | a terminal-style code block | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-mockup.code.line>` | one line of a code block | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-mockup.phone>` | a phone frame | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-mockup.window>` | an application window frame | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |
| `<c-menu>` | a menu list | [daisy-cotton](https://github.com/django-mvp/daisy-cotton) |

daisy-cotton ships more components than these sixteen, and your pages can call them too.
This package's own templates call its other menu and form components (`<c-menu.item>`,
`<c-menu.title>`, `<c-menu.submenu>`, `<c-form.fieldset>`, `<c-form.label>`,
`<c-form.input>` and `<c-form.toggle>`), and `<c-join>`, `<c-toast>`, `<c-tooltip>`,
`<c-indicator>`, `<c-footer>`, `<c-loading>` and `<c-drawer.button>`.

This package's own `<c-mvp.avatar>` and the other `mvp.` components are described below.

### Isolating a call with `only`

Cotton fills an attribute you did not pass from the template the tag sits in, when the
component declares that attribute with no default. A template whose context holds a
variable named `text`, `icon`, `variant`, `items`, `class`, `href`, `size` or `label` can
therefore change what a component draws. Nothing raises; the value just renders somewhere
it doesn't belong. `only` on the tag stops this: the component sees nothing but what you
pass it. Content between the tags still sees the page's context.

This package's own templates pass `only` on every call to a daisy-cotton component, and on
every call to one of its own components that reads nothing beyond its attributes and slots:
`c-mvp.text`, `c-mvp.rule`, `c-mvp.group`, `c-mvp.grid`, `c-toolbar`,
`c-mvp.container`, `c-mvp.dropdown`, `c-mvp.page`,
`c-mvp.page.content`, `c-mvp.page.title`, `c-mvp.page.info`,
`c-mvp.pagination.wrapper`, `c-mvp.entrance` and the list page's search box, summary,
refinements and empty state. A project override of one of those templates therefore sees
only what the call passes it. The pages and examples in this documentation do not, because a page rarely holds a variable
with one of those names. You need `only` when a template's context may hold one, most
often inside a component of your own that declares `text` or `class` and draws a tag from
the sixteen, or one of this package's components such as `<c-card.header>`, which has an
`actions` slot:

```html
<c-vars text actions />
<c-button icon="info" aria-label="{% trans "About this page" %}" only />
<c-modal id="helpModal" only>
  <c-modal.header title="{{ title }}" />
  <c-modal.body><div>{{ text }}</div></c-modal.body>
</c-modal>
```

### Switching on Cotton's context isolation

`only` protects one call. django-cotton's `COTTON_ISOLATE_BY_DEFAULT` setting protects
them all: every component sees what its call passes and what the context processors supply
(`request`, `user`, `mvp_config` and the rest), and nothing else from the page.

```python
COTTON_ISOLATE_BY_DEFAULT = True
```

The pages this package ships draw the same with it on as with it off: the views' values
are passed to each component on the call. It is the way to keep a page variable out of the
components that cannot take `only` because they need the request, such as the log-in
button, the language switcher and the share menu in the navbar. A view that puts `variant`
or `size` in its context changes how those are drawn while the setting is off.

With the setting on, a template of your own that relies on a component reading the page
has to pass those values instead. The list components below are the ones that do.

### Overriding one of these tags

A project template at `cotton/button.html`, or at the path of any of the sixteen, still
wins over daisy-cotton's, as it did over this package's. It now answers more than your own
calls: it also answers when one of daisy-cotton's components draws that tag inside itself.
The dismiss button in an alert, the close button in daisy-cotton's modal, and the trigger
of its dropdown and floating action button are all `<c-button>` calls, and a trail draws
each of its steps as `<c-breadcrumbs.item>`. An override that declares fewer attributes
than daisy-cotton's template can break those components. Start from a copy of
daisy-cotton's template and keep every attribute it declares.

## Extending a component

1. **Pass attributes.** Everything a component supports on purpose is in the tables
   below.
2. **Add classes.** Every component that takes a `class` attribute appends it to what's
   already there rather than replacing it.
3. **Pass anything else.** Attributes a component doesn't declare are collected and, on
   components whose root spreads them, emitted verbatim on that root element — so `id`,
   `hx-*`, `x-data`, `aria-*` and event handlers reach the DOM without the component
   declaring them.
4. **Override the template.** For anything the attributes don't reach, put a template at
   the same path in your own project's `templates/cotton/` directory, which for a
   packaged component means under `templates/cotton/mvp/`. Yours wins. Read
   the packaged template first so you know what you're replacing.

Components read props they weren't given from the surrounding template context. See
[Isolating a call with `only`](#isolating-a-call-with-only) for when that matters and how to
stop it.

## Shared attribute vocabulary

A handful of attribute names mean the same thing everywhere they appear.

| Attribute | Meaning |
| --- | --- |
| `variant` | Semantic colour role: `primary`, `secondary`, `accent`, `neutral`, `info`, `success`, `warning`, `error`. Unset means the neutral default. An alert takes only `info`, `success`, `warning` and `error`. |
| `size` | A step on the component's own scale. The scales differ — a button runs `xs`–`xl`, an avatar `xs`–`xxl`, a modal `sm`–`full` — each is spelled out in the tables below or in daisy-cotton's documentation. |
| `icon` | An icon name resolved through the configured icon packs, the same names `<c-icon name="…">` takes. |
| `class` | Extra classes appended to the component's root element. |
| Breakpoint values | `sm`, `md`, `lg`, `xl`, `2xl` — except on `<c-mvp.grid>`, which spells the largest `xxl`. `row` on `<c-toolbar>` also accepts `True`, meaning "at every width". |

Boolean attributes are set by presence: `<c-alert dismissible>`, not `dismissible="True"`.

## App chrome

The application shell. Pre-configured and opinionated — configure via
[`MVP_CONFIG["layout"]`](layout.md) or replace via template override; these have almost
no attributes by design. The shell places them; a page never writes them by hand.

| Component | Notes |
| --- | --- |
| `c-layout` | django-mvp-layout's layout, which `mvp/base.html` draws once with the id `mvp-app`, arranged by [`layout.view`](layout.md#the-layout-code); its parts (`c-layout.header`, `c-layout.sidebar`, `c-layout.page`, `c-layout.footer`) hold the components below |
| `c-app.header` / `c-app.navbar` | header — site icon and [breadcrumb trail](layout.md#breadcrumbs) leading, actions trailing; `c-app.header` takes `class`, its background (from config), and `page`, which it hands to the navbar it draws; slots: default (the navbar row; left empty, the header draws `c-app.navbar` itself), `above`, `tray`, `below`. `c-app.navbar` takes `page`, the view's page metadata, and draws the trail from `page.breadcrumbs` (read from the page when not passed); slots: `start` (replaces the sidebar toggle, brand mark and trail), `center`, `end` (added before the widgets in `layout.navbar.end` and the buttons in `layout.navbar.actions`). Each slot is filled from a [shell block](layout.md#template-blocks) |
| `c-app.sidebar` | the layout's left sidebar: brand row + `AppMenu` + fixed footer; slots: `header`, `body`, `footer`, each replacing that region when filled; attrs: `collapse`, `bg`, `brand-url`, `menu`, `title`, `boost`. `boost` sets `hx-boost` on the sidebar root, so every link inside it — menu items, the brand link, the footer actions — navigates with htmx instead of a full page load, and enables htmx's head-support extension so the next page's `<head>` is merged in; off by default, because it changes how the page's own scripts see navigation |
| `c-app.sidebar.header` | the sidebar's top strip: the brand mark (`c-mvp.brand.mark`), the collapse toggle and, while the sidebar is a drawer, the header's actions; attrs: `link` (`/`), `bg`, `title` (from config) |
| `c-app.sidebar.footer` | the pinned strip at the sidebar's foot: user menu (or log-in button), theme control, language control; attr: `bg` (from the sidebar). Override the template to change it |
| `c-app.main`, `c-app.footer` | content area, and the containing block for [absolutely positioned page content](layout.md#positioning-inside-the-main-area); footer (`class`) |

`c-app.sidebar` renders its menu by name through django-flex-menus, so
changing what's in it is a menu change, not a template change.

### Playground panel

`mvp/base.html` draws these two when the view is a [playground](developer/playground.md). A
page never writes them by hand.

| Component | Notes |
| --- | --- |
| `c-mvp.playground` | the Configure panel: a modal dialog with a control for each setting, the code for the current settings and the Copy link and Reset buttons; attr: `playground`, the context variable `PlaygroundMixin` adds |
| `c-mvp.playground.trigger` | the Configure button, with a badge counting the changed settings; attr: `playground` |

## Layout primitives

Empty, unopinionated building blocks — you provide the content.

| Component | Attributes |
| --- | --- |
| `c-mvp.container` | `width` (`narrow`, `medium`, `wide`, `full`, `fill`; default `wide`), `fill`, `class` — width constraint wrapper |
| `c-mvp.grid` | `cols`, `sm`, `md`, `lg`, `xl`, `xxl` (column counts 1–6, 12), `gap` |
| `c-mvp.group` | `row`, `collapse`, `wrap`, `gap` — flex group |
| `c-mvp.toolbar` | Deprecated: use `<c-toolbar row="md">`, with its `end` slot in place of `actions`. See [Toolbars](#toolbars) |
| `c-mvp.scroller` | `gap` (`1` to `4`, default `2`), `class` — a row that scrolls sideways |
| `c-mvp.rule` | `class` — a hairline between items in one list, where a divider would be too loud |
| `c-mvp.backdrop` | `opacity` — absolute overlay (e.g. over hero images) |

`row` on `c-mvp.group` is a boolean (always a row); `collapse` turns into a row only at the
`lg` breakpoint.

`width` on `c-mvp.container` takes the same four names a view's
[`page_width`](views.md#page-width) does: `narrow` is a 672px column, `medium` an 896px
column, `wide` the standard container that steps with the screen up to 1536px, and `full`
the whole screen. `fill` takes the full width and height and ignores `width`.

```html
<c-mvp.container width="medium">
  ...
</c-mvp.container>
```

### A row that scrolls sideways

`c-mvp.scroller` holds buttons, chips or filters that must stay on one line. Its items keep
their own widths and are never wrapped. When they do not fit, the row scrolls sideways
with no scroll bar, and the end or ends with more to scroll to fade out, each by at most
1.25rem, following the scroll. A row whose items fit has no fade.

`gap` sets the space between the items on the spacing scale, `1` to `4`, and defaults to
`2`. `class` and any other attribute go on the row.

A menu or panel opened from an item inside the row is drawn whole, not cut off by the row,
when it opens in the top layer: a `<c-mvp.dropdown>` menu and a django-mvp-forms
`<c-toolbar-dropdown>` panel do.

A row whose items can take focus needs no tab stop of its own: tabbing to an item scrolls
it into view. A row with nothing focusable in it, such as plain text or chips, would leave
a keyboard user no way to scroll it, so it becomes a tab stop with `tabindex="0"`,
`role="region"` and a translatable `aria-label`, as
[ADR 0013](adr/0013-a-scrollable-region-is-focusable-and-named.md) asks of every
scrollable region. Name it by writing your own `aria-label`; it, a `tabindex` or a `role`
you write on the row is kept.

```html
<c-mvp.scroller gap="3" aria-label="Quick filters">
  <span class="badge">Open</span>
  <span class="badge">Assigned to me</span>
  <span class="badge">Updated this week</span>
</c-mvp.scroller>
```

## Page structure

| Component | Attributes / notes |
| --- | --- |
| `c-mvp.page` | `fill`, `gap` (`6`), `class` — page wrapper. Its width comes from the `c-mvp.container` inside it |
| `c-mvp.page.title` | `title`, `eyebrow`, `lead`, `info`, `info_actions`, `class`; slots `heading`, `info_trigger`, `actions` — a page's title area; any other attribute lands on its root element. See [The page title](#the-page-title) |
| `c-mvp.page.info` | `info`, `title`, `actions` — info icon beside the title, opening a dialog that explains the page; drawn by `c-mvp.page.title` from `page_info`, and nothing renders without `info.text`. `info` is the view's `page_info` dictionary: `text` is the explanation (a plain string is escaped; a safe string is written out as markup), `title` replaces the heading, `id` the dialog's id, and every other key goes onto the dialog's `c-modal`, such as `size` for its width |
| `c-mvp.page.content` | `gap` (`4`), `class` — flexible body region that absorbs leftover height |
| `c-mvp.page.layout` | `class`; slots `header`, `side` and the default slot — lays a page's title, content and side panel out together. With an empty `side` slot it draws the header and content and nothing else. `page_view.html` calls it; call it yourself from a template that does not extend the page template. See [Side panel](layout.md#side-panel) |
| `c-mvp.page.side` | `label` (required), `id` (`page-side`), `width` (`sm`/`md`/`lg`, default `md`), `breakpoint` (`lg`/`xl`/`2xl`/`:breakpoint="False"`, default `xl`), `collapse` (`drawer`/`stack`, default `drawer`), `align` (`title`/`content`, default `title`), `position` (`end`/`start`, default `end`), `sticky` (`True`), `class` — a column beside the page's content, in the `page.side` block or the layout's `side` slot. See [Side panel](layout.md#side-panel) |
| `c-mvp.page.side.toggle` | `for` (the panel's `id`, default `page-side`), `text` (required), `icon` (`sidebar-right`), `count`, `size`, `compact` (below `sm`, the icon and count alone, with the label still the button's name to a screen reader), `class` — the button that opens a side panel's drawer below its breakpoint. `count` draws a badge when above zero. It is hidden from the panel's breakpoint up and on a page with no drawer panel. See [Side panel](layout.md#on-a-narrow-screen) |
| `c-mvp.page.toolbar` | Deprecated: use `<c-toolbar>`, which also draws nothing when it has no children. See [Toolbars](#toolbars) |
| `c-mvp.page.list` | list-view wrapper used by `MVPListView` templates — see [below](#list-components-driven-by-view-context) |
| `c-mvp.page.list.empty` | `icon`, `heading`, `message` — empty state |
| `c-mvp.page.list.toolbar` | slots `search`, `summary` and the default slot for controls; `bare` draws the default slot as the row itself, laid out by the toolbar's own stylesheet rules (search, filter row and controls; one row from 48rem) — the row above a list's results |
| `c-mvp.page.list.filters.panel` | `fields`, `layout`, `form`, `clear_url`, `id` (`filters`), `region`; every other attribute goes to the `c-mvp.page.side` it draws — the filter panel holding the filterset fields it is given, with Apply and Clear in a foot at its bottom; draws nothing with no fields and no layout. A `layout` (with its `form`) is drawn in place of `fields`, arranged as the layout arranges it. See [The filter panel](views.md#the-filter-panel) |
| `c-mvp.page.list.filters.field` | `field` — one filterset field in the toolbar, in its compact form, from a dict `get_toolbar_field()` returns; must sit inside the filter form. `size` sets the size of its buttons and inputs |
| `c-mvp.page.list.summary` | `class` — the count of what the list holds |
| `c-mvp.page.list.refinements` | `class` — the applied search and filters as chips, each a control that removes it, with a "Clear all" once two are applied. The list page does not draw it; a project adds it back as [Adding the chips back](views.md#adding-the-chips-back) shows |
| `c-mvp.page.list.footer` | `page_obj`, `param`, `size`, `class` — the foot of a list page: the range shown and the pager. Its spacing comes from `class`, `size` sets the pager's button size and `param` the query parameter its links set |
| `c-mvp.page.list.actions` | `actions` — renders the action components below, default `['create']` |
| `c-mvp.page.list.actions.{create,share}` | individual list actions — see [below](#list-components-driven-by-view-context) for the context each one needs |
| `c-mvp.section` | `title`, `icon`, `level` (heading level 1–4); slot `actions` |
| `c-mvp.section.hero` | `bg-image`, `title`, `subtitle`, `opacity`, `height`, `class`; slots `top`, `actions`, `bottom` — daisyUI hero |
| `c-mvp.entrance` | `size` (`sm`/`md`/`lg`/`xl`/`2xl`/`3xl`/`4xl`/`full`, default `2xl`), `full-height` — the centered card for anonymous-facing pages; `small` is its deprecated predecessor |
| `c-mvp.entrance.background` | full-screen background the card sits on |

`<c-mvp.page fill>` marks a page that wants the shell's height instead of its
content's. The shell keys off it. `<c-mvp.entrance>` still accepts a deprecated
`small` attribute that predates `size` — pass one or the other, never both.

### The page title

The page templates draw their title with `<c-mvp.page.title>`, and a template that does not
extend them can call it itself:

```html
<c-mvp.page.title eyebrow="Reports"
                  title="Quarterly sales"
                  lead="Every region, every product line."
                  info="How the figures are counted." />
```

`title`, `eyebrow` and `lead` are plain text. The actions sit at the end of the heading's row
at every width, and the lead runs the full width below. An argument left out draws nothing, not
an empty element, and a bare call never reads a `title` or `lead` from the page around it.
The lead wraps at 80 characters, the line length WCAG 2.2 success criterion 1.4.8 allows.

Three slots hold what a plain attribute cannot. `heading` replaces `title` when it has
content, and `actions` holds the page's buttons. The `info` attribute is the dialog's text,
from which the trigger is drawn; the `info_trigger` slot replaces that whole trigger, so a
page that draws its own leaves `info` unset.

```html
<c-mvp.page.title title="Quarterly sales" info="How the figures are counted.">
  <c-slot name="actions"><c-button text="Export" size="sm" /></c-slot>
</c-mvp.page.title>
```

An attribute the component does not declare, such as `id`, is written onto the layout's
root element.

## Data display

| Component | Attributes |
| --- | --- |
| `c-card` | `size`, `border`, `dash`, `side`, `image-full`, `figure`, `view`, `height`, `href` (make the whole card a link, see [A card that is a link](#a-card-that-is-a-link)), `label` (the link's name), `class` — daisyUI's card, built from the parts the caller writes. See [Cards](#cards) |
| `c-card.header` | `title`, `icon`, `class`; slots: default (after the title), `end`. A `c-toolbar` row starting with a `c-title` |
| `c-toolbar` | `class`; slots: default (the start group), `end` — a row with a group at each end. See [Toolbars](#toolbars) |
| `c-title` | `title`, `icon`, `level` (`2`), `class`; slot: default (after the title) — an icon, the title and what follows it. See [Titles](#titles) |
| `c-card.body` | `tight` (remove the body's padding), `class` |
| `c-card.footer` | `class`; slots: default (the start group), `end`. A `c-toolbar` row |
| `c-icon` | `name` (required); every other attribute reaches the rendered icon element, so `class`, `height` and the rest are set on the tag |
| `c-mvp.text` | `text`, `size` (default `base`), `align` (`left`/`center`/`right`), `muted`, `tight`, `bold`, `upper`, `class` |
| `c-mvp.data-field` | `label`, `value`, `help_text` (a tooltip on the label), `missing` (default `–`) — key–value display; links the value when it has a URL |
| `c-mvp.messages` | Django messages list; `dismissible`, `delay` (auto-dismiss milliseconds, default 2000), `oob` (pass `oob="true"` on the copy an htmx response carries). A message can carry one action, see [A message with an action](#a-message-with-an-action) |
| `c-modal` | `id` (named by an opening button's `data-mvp-dialog-open`, see [Dialogs](#dialogs)), `size` (`sm`/`md`/`lg`/`xl`/`full`, default `md`), `placement` (`top`/`middle`/`bottom`/`start`/`end`), `closable` (show a close button, last in the header's end group, or in the top corner of a dialog with no header), `open`, `view`, `content_class` (added to the modal box), `class` (added to the dialog) — a dialog on daisyUI's own modal box, built from parts. See [Dialogs](#dialogs) |
| `c-modal.header` | `title` (the heading, and the dialog's accessible name), `icon`, `class`; slots: default (after the title), `end` (before the close button). A `c-toolbar` row starting with a `c-title` |
| `c-modal.body` | `class` |
| `c-modal.footer` | `class`; slots: default (the start group), `end`. A `c-toolbar` row |
| `c-bottom-sheet` | `id` and `title` (required; the title is the dialog's accessible name), `lead` (the line under the title; always drawn, in an element with the id `{id}-lead`, hidden while empty), `icon` (before the title), `full` (open at the full height), `fixed` (keep the resting height), `wide` (the wide size for the centred dialog), `class`; slots `art`, `description` and `actions` — a dialog that rises from the foot of a phone's screen and is centred from the `sm` breakpoint up. See [Sheets](developer/sheets.md) |
| `c-bottom-sheet.view` | `name` (required) — a panel of a sheet that shows while the sheet's view is its name; an element inside the sheet switches to it with `@click="show('name')"` |
| `c-bottom-sheet.trigger` | `for` (the sheet's id, required), `href` (the page that offers the same actions), `label` (what the item is called), `view`, `returns` (the id of the element focus returns to), `icon` (default `more`), `id`, `class` — opens a sheet; see [Sheets](developer/sheets.md) |
| `c-mvp.list.row` | `id` (required with actions; names the sheet `{id}-sheet`), `label` (the sheet's title and the control's name), `lead`, `face_class`, `class`; slots: default (the content), `art` (drawn in the head of the row's sheet) and `actions` — a list row that offers its actions once, as a dropdown menu and as a sheet. With no actions it is a plain `c-list.row`. See [List rows with actions](developer/list-rows.md) |
| `c-mvp.list.row.action` | `text` (required), `icon`, `href` (a link; without it a button), `danger` (draws it in the error colour), `main` (the action a long swipe runs; at most one per row), `leaves` (the row leaves the list), `label` (the accessible name), `type`, `class`; other attributes land on the link or button — one action of a list row, built on daisy-cotton's `c-menu.item`. See [List rows with actions](developer/list-rows.md) |
| `c-mvp.dropdown` | `valign` (`top/bottom/left/right`), `halign` (`start/center/end`), `full` (panel matches the trigger's width), `hover` (open on hover), `class`, `content_class`; slot `button` = trigger — see the placement note below |
| `c-mvp.avatar` | `for` (default `request.user`), `src`, `alt` (default `User avatar`), `size` (`xs`/`sm`/`md`/`lg`/`xl`/`xxl` or a Tailwind width class, default `md`), `shape` (default `rounded-full`), `variant` (initials background colour, default `primary`), `status` (`online`/`offline`), `placeholder` (initials shown when there's no image), `class` |
| `c-mvp.brand.logo` / `c-mvp.brand.icon` | `max-height`, `class` — brand images via the configured resolvers. Two `img` elements when a dark variant exists, one shown at a time |
| `c-mvp.placeholder.card` | `message` (default `Coming soon...`), `icon`, `height`, `class` — a card-shaped stand-in for a region that isn't built yet |

Without a `button` slot, `<c-mvp.dropdown>` forwards its undeclared attributes to an inner
`<c-button>` that becomes the trigger, so `text`, `icon`, `variant` and `size` configure
it directly. Supply the `button` slot instead and those attributes fall through to the
dropdown wrapper — then you own the trigger's focus behaviour.

### Alert content goes in one element

An alert lays its direct children out side by side — that is what puts the status icon
beside the message, and what lets a trailing button sit at the end of the row. So each
thing the alert says needs to be a single element:

```html
<c-alert variant="warning">
  <span>This cannot be undone.</span>
</c-alert>

<c-alert variant="info">
  <span>We use cookies to improve your experience.</span>
  <c-button text="Accept" variant="primary" size="sm" />
</c-alert>
```

Passing bare text works until the message contains markup. A sentence with a `<strong>`
in the middle of it is three children, so it is laid out as three columns and reads as
fragments spread across the alert's width:

```html
<!-- Don't: three columns, not one sentence -->
<c-alert variant="warning">
  You are about to <strong>permanently</strong> delete this.
</c-alert>
```

Anything richer than a sentence — a heading, a paragraph and a list — goes in a `<div>`
for the same reason.

### Titles

`<c-title>` draws a title the way the card, the dialog and the bottom sheet do: an optional
icon, the title text, then anything after it, such as a badge or a count. What follows the
title sits beside the heading, not inside it, so a screen reader does not read it as part of
the heading. `level` sets the heading level, `2` by default.

```html
<c-title title="Release 2.4" icon="star">
  <c-badge variant="success" size="sm">Stable</c-badge>
</c-title>
```

### Toolbars

`<c-toolbar>` is the package's one toolbar: a row with a group at the start and a group at
the end, and anything goes in either. The card's and the dialog's headers and footers, the
page's footer and a section's heading row are all built on it, so a row of your own that
should line up with them uses it too, and overriding `cotton/toolbar.html` reaches every one.
It draws nothing when both groups are empty.

```html
<c-toolbar>
  <span>3 selected</span>
  <c-slot name="end"><c-button size="sm" text="Archive" /></c-slot>
</c-toolbar>
```

Left as it is, the two groups share one row, which wraps when it runs out of room. `row`
stacks them instead below a breakpoint and lays them side by side, pushed apart, at and
above it: a breakpoint name (`sm`, `md`, `lg`, `xl`, `2xl`), or `True` for side by side at
every width. `gap` sets the space between them when `row` is set, default `2`. The page's
footer and a section's heading row use `row="md"`.

```html
<c-toolbar row="md">
  <h2>Orders</h2>
  <c-slot name="end"><c-button size="sm" text="New order" /></c-slot>
</c-toolbar>
```

`<c-mvp.toolbar>` and `<c-mvp.page.toolbar>` are deprecated and will be removed in a later
minor release. Each draws `<c-toolbar>`. Replace `<c-mvp.toolbar>` with
`<c-toolbar row="md">` and rename its `actions` slot to `end`; replace
`<c-mvp.page.toolbar>` with `<c-toolbar>`.

### Cards

A card is the parts the caller writes. Each is optional, and a card with none holds its
content straight on the card's surface.

```html
<c-card>
  <c-card.header title="Orders" icon="document">
    <c-badge size="sm">New</c-badge>
  </c-card.header>
  <c-card.body>150 new this week.</c-card.body>
  <c-card.footer>
    <span>Updated today</span>
    <c-slot name="end"><c-button size="sm" text="Open" /></c-slot>
  </c-card.footer>
</c-card>
```

The parts are stacked by [django-mvp-layout](https://github.com/django-mvp/django-mvp-layout)'s
`hbf` classes: the header on top, the footer at the bottom and the body between them.
Set `view` to a layout code and the card holds a layout. Place django-mvp-layout's
`<c-layout.sidebar>` and `<c-layout.page>` between the header and the footer, as the
application shell does. Without `height` the card is as tall as its content, and with it
the body scrolls inside the card.

### Dialogs

`<c-modal>` is built the same way, from `<c-modal.header>`, `<c-modal.body>` and
`<c-modal.footer>`. The header's title names the dialog. The box stays daisyUI's
`.modal-box`, capped at the height of the screen, and the body scrolls inside the cap while the
header and the footer stay in view. A closable dialog's close button is the last thing in its
header's end group, after anything the caller puts there.

```html
<c-modal id="delete-order" closable>
  <c-modal.header title="Delete this order?" />
  <c-modal.body>This can't be undone.</c-modal.body>
  <c-modal.footer>
    <c-slot name="end">
      <c-button type="button" text="Cancel" data-mvp-dialog-close />
    </c-slot>
  </c-modal.footer>
</c-modal>

<c-button type="button" text="Delete order" data-mvp-dialog-open="delete-order" />
```

A button with `data-mvp-dialog-open` set to a dialog's id opens it, and a `type="button"` button
with `data-mvp-dialog-close` closes the dialog it sits in. The package's script handles both, so
neither needs an `onclick`, and both keep working on a site whose Content-Security-Policy refuses
inline event handlers. A closing button stays `type="button"` rather than sitting in a
`<form method="dialog">`, so a dialog inside a form never submits it. A script can still call
`showModal()` and `close()` on the dialog.

With `view` the dialog takes sidebars like a card does, and Escape closes an open drawer
before it closes the dialog.

### A card that is a link

Give `c-card` an `href` and the whole card becomes one link: a click or tap anywhere on
the card opens the address, and a keyboard or screen-reader user reaches one link, named
by `label`. Buttons, menus, form controls and other links inside the card sit above it
and do their own thing.

```html
<c-card href="{% url 'project-detail' project.pk %}" label="Project Atlas">
  <c-card.header title="Project Atlas" icon="folder">
    <c-slot name="end"><c-button text="Archive" size="sm" ghost /></c-slot>
  </c-card.header>
  <c-card.body><c-mvp.text muted tight>Last changed yesterday.</c-mvp.text></c-card.body>
</c-card>
```

The link has no visible text of its own, so give it a `label`, usually the card's title.

### A message with an action

A Django message can carry one action, a link or a button, so a page can say what it did
and offer a way back. Pass the result of `mvp.utils.action_tags` as the message's
`extra_tags`:

```python
from django.contrib import messages
from django.urls import reverse
from mvp.utils import action_tags

messages.success(
    request,
    "Moved to the archive.",
    extra_tags=action_tags("Undo", reverse("restore", args=[pk]), method="post"),
)
```

`method="get"`, the default, draws a link to the address. `method="post"` draws a button in
a form that posts there with the CSRF token. Give a post action a `target`, a selector
its answer replaces, and `swap`, how it replaces it (default `outerHTML`), and the button
is sent with htmx and the page does not reload. `action_tags` returns the whole of the
message's `extra_tags`, so it replaces any others.

A message with an action stays until it is used or dismissed, and always has a dismiss
button. A message without one keeps the list's `delay`.

To show such a message in an htmx response, draw the list in the response with
`oob="true"`. htmx finds the list already in the page by its id and replaces it:

```html
{# The answer to an htmx request that removed a row #}
<c-mvp.messages :messages="messages" dismissible oob="true" />
```

Draw it where a request context is available, as `render(request, ...)` does, so
`messages` and the CSRF token are there. The shell's own list is drawn by `base.html`, and
a project that overrides the `app.messages` block keeps the id by drawing `c-mvp.messages`.
In a template of your own, `{{ message|message_action }}` (with `{% load mvp %}`) returns the
action a message carries, or `None`.

### A dropdown opens where it was told, unless it cannot

`valign` and `halign` say which side of the trigger the panel prefers, and that side is
used whenever there is room for it. When there is not, because the trigger is near the
foot of the window or hard against one edge, the panel takes the opposite side rather
than opening off-screen, and slides along the edge it is aligned to rather than
overhanging it. The panel is also drawn above the rest of the page, so a dropdown inside
a scrolling region or a card with clipped overflow is no longer cut off at the boundary:

```html
<!-- Prefers to open downwards, aligned to the trigger's end. Near the bottom
     of the window it opens upwards instead, with no change here. -->
<c-mvp.dropdown valign="bottom" halign="end" text="Options">
  <c-menu>
    <c-menu.item href="#" text="Edit" />
  </c-menu>
</c-mvp.dropdown>
```

The preference is honoured rather than second-guessed, so the same dropdown does not
swap sides while the page scrolls under it — it changes only when the side it asked for
genuinely will not fit.

The browser does the measuring, so this needs the package's JavaScript bundle, which
`mvp/base.html` already loads. Where the bundle never runs, a dropdown opens on the
declared side whether or not it fits, exactly as it always used to.

## Navigation

| Component | Notes |
| --- | --- |
| `c-mvp.pagination` | `page_obj`, `param` (the query parameter each link sets, default `page`), `page_window` (default `5`), `use_icons`, `show_first_and_last`, `size`, `label` (the `<nav>`'s accessible name, default `Navigation page results`) — renders nothing when there's only one page; `show_first_and_last` swaps the First/Last text controls for the first and last page numbers, and then a gap of exactly one page shows that page's number where an ellipsis would be |
| `c-mvp.pagination.compact` | `page_obj`, `param`, `size`, `label`, `class` — a pager for narrow screens: Previous, "Page 2 of 6", Next, spread across the full width. The page number is a select holding every page, so any page is one choice away; renders nothing when there's only one page |
| `c-mvp.pagination.link` / `c-mvp.pagination.wrapper` | building blocks for a hand-built pager: `page`, `param`, `text`, `active`, `disabled`, `size`, `class` on the link; `label`, `class` on the labelled wrapper it sits in |

Menus are normally rendered from Python via django-flex-menus — see
[Navigation](navigation.md). For a hand-built menu, write daisy-cotton's menu components
inside `<c-menu>`:

| Tag | Use |
| --- | --- |
| `<c-menu.item>` | one entry: a link when given `href`, a button otherwise. Takes `text`, `icon`, `active`, `disabled` and `class`. Any other attribute, such as `data-tip` or `hx-get`, lands on the link or button |
| `<c-menu.title>` | a static heading row |
| `<c-menu.submenu>` | a collapsible group of entries; `open` renders it expanded |
| `<c-menu.divider>` | a divider between entries, hidden from assistive technology |

```html
<c-menu aria-label="Library">
  <c-menu.title text="Catalogue" />
  <c-menu.item href="/books/" text="Books" icon="bookmark" active />
  <c-menu.submenu text="Reports">
    <c-menu.item href="/reports/loans/" text="Loans" />
  </c-menu.submenu>
  <c-menu.divider />
  <c-menu.item type="submit" form="logoutForm" text="Log out" />
</c-menu>
```

### Rows you add to the sidebar

The sidebar's icon rail hides each row's label so only the icon shows, and it does that
by hiding the `<span>` that holds the label. A row you add to the sidebar, or to the slot
of `<c-mvp.user.sidebar-menu>`, therefore writes its label in a `<span>` in the slot
instead of passing `text`:

```html
<c-menu.item icon="email"
             href="/inbox/"
             class="is-drawer-close:tooltip is-drawer-close:tooltip-right"
             data-tip="Inbox">
  <span>Inbox</span>
  <c-badge size="sm" text="3" />
</c-menu.item>
```

The two `is-drawer-close:` classes plus `data-tip` give the row a tooltip while the
sidebar is collapsed to the rail. Without them the row still works and shows no tooltip.
A badge is a `<c-badge>` in the row's slot. `<c-menu.submenu>` takes the same `<span>`
in its `text` slot: `<c-slot name="text"><span>Reports</span></c-slot>`.

`<c-menu>`, `<c-breadcrumbs>` and `<c-dock>` are daisy-cotton's. A `<c-menu>` has no
accessible name of its own, so give one you write by hand an `aria-label`, or put it inside
a `<nav>`. The header does not use `<c-breadcrumbs>`. It draws `<c-mvp.breadcrumbs>`, this
package's own trail, which folds the steps that do not fit into a "…" menu. It takes the
same `items` list, or `<c-mvp.breadcrumbs.item>` steps as its content, and an optional
`icon` on a step. Place it in a card, a sidebar or any other box and it fits that box. See
[Breadcrumbs](layout.md#breadcrumbs), which also lists what makes a good trail.
The shell draws no dock. To add
one, see [Adding a dock](navigation.md#adding-a-dock).

### Nav picker

A nav picker is a search box over a list of links that your server finds. It asks an address
as the person types, and once with no words when the page loads, and lists what comes back.
Use it in a dropdown, a card, a sidebar or a dialog. It is four components:

| Component | Props | Notes |
| --- | --- | --- |
| `c-nav-picker` | `url` (required), `param` (default `q`), `results` (default `results`), `next` (default `next`), `group`, `class` | the root. It holds the picker's state and wraps its content in one element that carries the settings: the three parts and any markup of your own |
| `c-nav-picker.search` | `placeholder` (default "Search", also the box's accessible name), `class` | the search box |
| `c-nav-picker.menu` | `empty` (default "Nothing matches"), `class` | the list of links, with a note while it loads, when nothing is found and when the request fails, announced to screen readers from a status region that is always in the page |
| `c-nav-picker.show-more` | `text` (default "Show more"), `class` (default `btn-ghost btn-xs`) | the button that loads the next page and lists its links after those already shown. It is shown only while the answer names a next page under `next`, and hidden while a request waits. A new search starts again from its first page |

The address is asked as `url?q=words`. Put fixed parameters in `url`, such as
`/api/projects/?page_size=5`, and they go with every search. `param` renames `q`.

The answer is JSON in the shape Django REST framework gives a paginated list: the links
under `results` and the address of the next page under `next`, or `null` on the last page.
`results` and `next` rename those two keys. Each link has a `url` and a `label`:

```json
{
  "results": [{"url": "/geo-lab/seismic/", "label": "geo-lab/seismic"}],
  "next": "/api/projects/?q=lab&page=2"
}
```

Set `group` to a dotted path into each result and the links are listed under headings, one
for each value found there. With `group="owner.name"` and a result such as
`{"url": "/geo-lab/seismic/", "label": "geo-lab/seismic", "owner": {"name": "geo-lab"}}`, the
link sits under the heading `geo-lab`. Headings come in the order their values first appear,
and links keep the order the server sent within each heading. A page loaded with Show more
adds its links to the headings already shown, and a value not seen before is headed after the
existing ones. A link with no value at the path is listed under no heading, at the place its
first such link appeared. Without `group` there are no headings.

```html
<c-nav-picker url="{% url 'project-search' %}?page_size=5" class="flex max-w-xs flex-col gap-2">
  <c-nav-picker.search class="w-full" />
  <c-nav-picker.menu />
  <c-nav-picker.show-more />
</c-nav-picker>
```

The parts work anywhere inside the picker, mixed with your own markup, so the picker can
wrap a whole card and each part sit in one of the card's slots: the search at the end of the
header, the list in the body and Show more in the footer.

```html
<c-nav-picker url="{% url 'project-search' %}?page_size=8">
  <c-card>
    <c-card.header title="Projects">
      <c-slot name="end"><c-nav-picker.search placeholder="Find" class="w-40" /></c-slot>
    </c-card.header>
    <c-card.body><c-nav-picker.menu /></c-card.body>
    <c-card.footer><c-nav-picker.show-more text="Show more projects" /></c-card.footer>
  </c-card>
</c-nav-picker>
```

Two pickers on one page are independent: each asks its own address and keeps its own list.
The demo project's Nav picker page shows the picker in a dropdown, a card and a dialog,
with a search view to copy in `demo/nav_picker.py`.

#### Draw each row yourself

The default row is the label as a link, cut short with an ellipsis. When your results
carry more than a label and an address, put an Alpine template for the whole row, its
link included, inside `c-nav-picker.menu`. The picker draws it once for every link it
lists, in place of the default row, under the headings when `group` is set and for the
links Show more adds. The template reads the result through `item`, one entry of the
answer's `results`, so every field your server sends is there:

```html
<c-nav-picker url="{% url 'project-search' %}?page_size=5">
  <c-nav-picker.search />
  <c-nav-picker.menu>
    <a :href="item.url" class="min-w-0">
      <span class="truncate" x-text="item.label"></span>
      <span class="text-xs text-base-content/60 truncate" x-text="item.description"></span>
    </a>
  </c-nav-picker.menu>
</c-nav-picker>
```

A row of your own keeps itself inside the list, with `truncate` for example, because a
long value would otherwise widen the list.

## Widgets you place by name

These are designed to be listed in `MVP_CONFIG`, at `layout.navbar.end`, rather than
written into a page. The sidebar footer is a
fixed composition rather than a configured list (see `c-app.sidebar.footer` above), but
several of the same components are what it's built from, and you'll still reach for them
by name if you fill the `app.sidebar.footer` block or override that template. Each renders nothing when its precondition is
unmet.

| Component | Notes |
| --- | --- |
| `c-mvp.actions.theme-controller` | light/dark theme toggle (`size`, `valign`, `halign`, `compact`). `compact` renders the two-theme switcher as one square icon button instead of the icon/checkbox/icon row, for narrow slots like the sidebar footer — it has no effect when `theme.choices` is configured, since that branch is already a square icon button |
| `c-mvp.actions.theme-cycle` | the header's default theme control: one square icon button that steps through `theme.default`, `theme.dark` and automatic, which follows the device's setting (`size`). Moves between the same two themes whether or not `theme.choices` is set. See [Theming](theming.md) |
| `c-mvp.actions.language-switcher` | i18n language dropdown (needs `set_language` URL); renders only when `LocaleMiddleware` is installed, `set_language` reverses **and** `LANGUAGES` holds more than one language. Its trigger shows the current language's code; `heading` replaces "Select a language" in its title and accessible name. Posts to `mvp-set-language` for a signed-in person, which also saves the choice as their preference |
| `c-mvp.actions.language-switcher-modal` | the same switcher as a modal, the header's default, better for narrow slots like the sidebar footer where a dropdown would be cramped — the variant the fixed sidebar footer uses (`id`, `size`, `heading`); same preconditions as the dropdown switcher |
| `c-mvp.actions.language-switcher.item` | one language as a menu entry inside `c-menu`: its code, its own name and its English name, checked when current; submits the switcher's form with `language=<code>` (`code`). Used by both switchers |
| `c-mvp.actions.search` | the site search for the navbar: `c-mvp.search.field` (a pill with the Ctrl K hint, wide screens), `c-mvp.search.button` (narrow screens, `mvp-mobile-only`) and `c-mvp.search.dialog` (id `mvp-search`, a `role="search"` form with a combobox input and a listbox of results). Needs the search mounted (`mvp.search.urls`): drawn without it, the page raises `NoReverseMatch` |
| `c-mvp.actions.login` | log-in button (needs `login` URL); renders only when anonymous and `account_login` or `login` reverses, and carries the current page as `next` so signing in returns the visitor there (not on the sign-in or sign-out page, or the account app's `account_signup` page) — used in the navbar and in the fixed sidebar footer (`variant`, `full`) |
| `c-mvp.user.sidebar-menu` | account dropdown; part of the fixed sidebar footer. Its default slot lands between the account-centre entry and log out, so extra `<c-menu.item>` children land in the middle of the menu |
| `c-mvp.user.display.compact` | avatar + name row |

## Forms

| Component | Attributes |
| --- | --- |
| `c-mvp.form` | the `<form>` element: CSRF token (only when `method` is `post`), multipart detection, and an optional rendered form. `form-obj` renders through `c-mvp.form.render`; `formset` and `inlines` only detect that a multipart encoding is needed and are not rendered by `c-mvp.form` itself. `method`, `action`, `id` and anything else pass straight to the `<form>` element |
| `c-mvp.form.render` | `form` — renders a Django form's fields, honouring its helper when it has one |
| `c-mvp.form.formset` | whole Django formset: `formset` (required), `title` (defaults to the model in plural; left out for the only set on a [rows-only page](formsets.md#the-rows-only-page) unless passed), `description`, `add-label`, `remove-label`, `class` — see [Formsets](formsets.md) |
| `c-mvp.form.formset.row` | one row of a formset: `form` (required), `label` (defaults to the object), `first`, `can-delete`, `can-order`, `keeps-order`, `remove-label`, `class` — placed by `c-mvp.form.formset`, which supplies `first`, `can-delete`, `can-order` and `keeps-order` from the set; write it by hand only for a custom set layout |

A form is drawn through `<c-mvp.form>`. For a single field you write by hand, outside a
Django form, compose daisy-cotton's form components. A fieldset with an `id` gives the
description and the errors the ids `<id>-description` and `<id>-errors`, and the control
names them in `aria-describedby`:

```html
<c-form.fieldset id="contact-email" errors="Enter a valid email address.">
  <c-form.label for="contact-email-input" text="Email" />
  <c-form.input id="contact-email-input"
                name="email"
                type="email"
                variant="error"
                aria-invalid="true"
                aria-describedby="contact-email-errors" />
</c-form.fieldset>
```

daisy-cotton also has `<c-form.textarea>`, `<c-form.select>`, `<c-form.checkbox>`,
`<c-form.radio>`, `<c-form.toggle>` and `<c-form.file_input>`. Leave out `variant`,
`aria-invalid` and `aria-describedby` when the field has no error.

## Reorderable lists

| Component | Attributes |
| --- | --- |
| `c-mvp.breadcrumbs` | a breadcrumb trail that fits its box and folds what does not fit into a "…" menu: `items` (the steps, each a dict of `text`, `href`, `icon`) or `c-mvp.breadcrumbs.item` steps as its content, `aria-label` (defaults to "Breadcrumbs"), `class` — see [Breadcrumbs](layout.md#breadcrumbs) |
| `c-mvp.breadcrumbs.item` | one step: `text`, `href` (without one the step is the current page), `icon` (the first step shrinks to it on a narrow trail), `class` |
| `c-mvp.reorder` | a list whose rows a person drags or moves with buttons: `id`, `label` (the list's accessible name), `name` (the order's field name, default `order`), `form` (a surrounding form submits the order), `url` (the order is posted there; needs an `id`), `hide_buttons` (draw no up and down buttons; the handle still moves its row from the keyboard), `mode` (`always`, or `on-demand` to reorder only between a start and an end control; needs an `id`), `class` — see [Reorder a list](reorder.md) |
| `c-mvp.reorder.row` | one row of that list: `value` (the item's identifier), `label` (the item's name, for the controls), `class` |
| `c-mvp.reorder.moves` | the up and down buttons and the handle of one row: `label`. `c-mvp.reorder.row` places it; write it by hand only for a custom row |

The demo site's Reorder page (`components/reorder/`) shows four lists at work.

## Add-ons

Components that sit alongside the core set rather than inside it.

| Component | Attributes | Needs |
| --- | --- | --- |
| `c-mvp.addons.share-dropdown` | `url` (default: current page URL), `title` (default: `page.title`), `size`, `id` (default: one made for each share sheet), `class` (on the button) — a Share button that opens the choices (social networks, email, copy link) in a bottom sheet | the bundle |

`c-mvp.addons.share-dropdown` shares `url` from every choice, Copy link included. Pass it
when the page should be shared under another address, such as its canonical one.

The choices open in a [bottom sheet](developer/sheets.md): rising from the foot of the screen on a
phone and centred on a wider one. The sheet closes by its grab bar, by dragging down, by tapping
outside and by Escape, and focus goes back to the Share button. Copy link copies `url` and says
"Link copied" for two seconds, in the row and to screen readers. Each share sheet gets an id of
its own, so two on one page do not clash; set `id` to open the sheet from a trigger of your own.
`c-mvp.page.list.actions.share` puts one on a list page unconditionally.

## Email

Pieces to write an email's message with, inside a template that extends `mvp/email/base.html`.
They are plain markup that holds in Gmail, Outlook and Apple Mail, drawn in the project's theme
colours. [Email](developer/email.md) explains the base template and how to use the pieces.

| Component | Attributes | Notes |
| --- | --- | --- |
| `c-mvp.email.text` | `mb` (`none`, `xs`, `sm`, `md` default, `lg`, `xl`), `size` (`sm`, `md` default, `lg`), `align` (`start` default, `center`) | a paragraph with its spacing written inline. An unknown value is the default |
| `c-mvp.email.button` | `href`, `text` | a link drawn as a button, its colour on the table cell so Outlook draws it |
| `c-mvp.email.note` | nothing | secondary text in the muted colour |
| `c-mvp.email.divider` | nothing | a rule between parts of the message |
| `c-mvp.email.code` | `code` | a one-time code in a monospace box |

```django
<c-mvp.email.text mb="lg">Choose a new password with the button below.</c-mvp.email.text>
<c-mvp.email.button :href="reset_url" text="Choose a new password" />
```

## List components driven by view context

These render from values a list view puts in its context. Each one is a no-op without its
key, so they are meant to sit on a page served by an MVP list view (or a view mixing in
the same mixins), not dropped into an arbitrary template.

Each key is also an attribute of the component. A call that leaves it out reads it from
the page, which is why the bare tags in the example below work. With
[Cotton's context isolation](#switching-on-cottons-context-isolation) switched on, a
component no longer sees the page, so pass the keys on the tag, the way `list_view.html`
does: `<c-mvp.page.list.summary :result_count="result_count"
:refinements="refinements" :model_info="model_info" />`.

| Component | Context key it reads | Attributes |
| --- | --- | --- |
| `c-mvp.page.list` | `list` | `card` names the template each row is rendered with, and `fallback` the one used instead when `card` does not exist (a list view passes `list_item_fallback_template`; unset, a missing `card` raises); undeclared attributes pass to the grid it renders, so column counts and gaps are set on the tag itself; `empty_state` takes a dict of attributes forwarded to `c-mvp.page.list.empty` when the result set is empty. The `empty` slot replaces the packaged empty state |
| `c-mvp.page.list.empty` | `directory` (its `create_url` gates the add button), `create_form`, `refinements` (switches it to the nothing-matches message with a link to `clear_refinements_url`), `model_info` | `icon` (default `search`), `heading`, `message`, `icon_class`, `class`; `create_modal` draws the create dialog with the add button, for a page where nothing else draws it, with `create_modal_title` as its heading and `request` so it returns to the page; `region`, the id of the list region, makes Clear all swap it in place with htmx, and `panel`, the id of the filter panel, has that swap refresh the panel too |
| `c-mvp.page.list.toolbar` | `result_count`, `refinements` (renders nothing when both are empty) | slots `search` and `summary`, default slot for the controls, `bare`, `class` |
| `c-mvp.page.list.filters.panel` | — | `fields` (the bound fields, each drawn once), `layout` and `form` (a crispy layout drawn against its form in place of `fields`), `clear_url` (the panel's Clear link), `id` (default `filters`), `region` (the list region the Clear link swaps, as the empty state's `region` does); the rest are forwarded to `c-mvp.page.side`, so `width`, `position`, `align`, `breakpoint` and `collapse` apply |
| `c-mvp.page.list.filters.field` | — | `field`, one entry of `toolbar_fields` or `toolbar_sort`, drawn by its `kind`. A multi-select list is drawn inside a `[data-mvp-toolbar-field]` wrapper whose value is the field's name, and a developer's widget in the panel of django-mvp-forms' `<c-toolbar-dropdown>`, a button of the toolbar's size. `size`, the size of its buttons and inputs, including the button a developer's widget opens from. Below `sm` the sort is drawn as its icon alone |
| `c-mvp.page.list.summary` | `result_count`, `refinements`, `model_info` | `class` |
| `c-mvp.page.list.refinements` | `refinements`, `clear_refinements_url` | `class` |
| `c-mvp.page.list.footer` | — | `page_obj`, `param`, `size`, `class` |
| `c-mvp.page.list.actions` | `directory`, `create_form`, `create_modal_title`, handed on to each action | `actions` (default `['create']`) |
| `c-mvp.page.list.actions.create` | `directory` (its `create_url`), optionally `create_form` and `create_modal_title` | `label` (default `Add`, the button's text), `icon` (default `add`), `size`, and `compact`, which draws the icon alone below `sm` with the label still its name to a screen reader |
| `c-mvp.page.list.actions.share` | — (always renders) | — |

The search, sort and filters come from the view's filterset. Every toolbar field sits
inside one form with the id `filterForm`, which a page draws only when the view has a
filterset. The filter panel's fields sit outside it and belong to it through the HTML
`form` attribute that the view sets on each widget, and Apply names the form the same way;
the panel draws no form of its own. The `c-mvp.page.side.toggle` that opens the panel may
sit anywhere. The count and the sort in use make the row under the toolbar, and a page may
add the refinements there as chips, as the example below does; the toolbar holds no count.
The package's own list page draws no chips, and a "Clear all" link to
`clear_refinements_url` in their place. A page that draws these
components itself needs nothing extra: the bundled `django-mvp.js` handles the filter form, as on
the package's own list page. It
keeps the fields nobody set out of the address, and submits the form when focus leaves a
`[data-mvp-toolbar-field]` wrapper with a different value than it found. The create action draws itself only when
`show_create_action` allows it. `share` takes no context and always renders, so it
appears only where a caller asks for it.

```html
<c-mvp.page>
  <c-mvp.page.title title="{{ page.title }}">
    <c-slot name="actions"><c-mvp.page.list.actions.create size="sm" /></c-slot>
  </c-mvp.page.title>
  <c-mvp.page.list.toolbar bare>
    {% if filter %}
      <form id="filterForm" method="get" action="." class="contents">
        {% for field in toolbar_fields %}
          <c-mvp.page.list.filters.field :field="field" />
        {% endfor %}
      </form>
    {% endif %}
    {% if toolbar_sort %}<c-mvp.page.list.filters.field :field="toolbar_sort" />{% endif %}
    {% if panel_fields %}
      <c-mvp.page.side.toggle :for="filter_panel_id" text="Filters" icon="filter"
                              :count="panel_applied_count" />
    {% endif %}
  </c-mvp.page.list.toolbar>
  <div class="flex flex-wrap items-center gap-x-4">
    <c-mvp.page.list.summary />
    {% if sort_label %}<p>{{ sort_label }}</p>{% endif %}
    <c-mvp.page.list.refinements />
  </div>
  <c-mvp.page.list :list="object_list" :card="list_item_template"
                   :fallback="list_item_fallback_template" md="2" lg="3" />
  {% if page_obj %}<c-mvp.page.list.footer :page_obj="page_obj" class="mt-5" />{% endif %}
</c-mvp.page>
```

Add goes at the end of the title's row, in the title's `actions` slot, after the page's own
actions, so a list with no filters or toolbar still has it. The toolbar draws nothing on a
list with no records, and there the empty state's own add button opens the dialog the title
drew. When the page draws no title, draw the empty state yourself in the list's `empty`
slot with `create_modal`, as `list_view.html` does, so the dialog is drawn once.

## Extending with your own components

Put templates under `templates/cotton/` in your own app — they're immediately usable as
`<c-your-component>` and can be referenced by name in
[`MVP_CONFIG["layout"]["navbar"]["end"]`](layout.md#navbar-widgets). If your components
use Tailwind classes the packaged stylesheet doesn't include, follow the
[Tier 2 build in the styling guide](styling.md#tier-2-build-your-own-stylesheet).
