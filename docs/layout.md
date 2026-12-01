# Layout

django-mvp renders a complete application shell around your content. The shell is one
[django-mvp-layout](https://pypi.org/project/django-mvp-layout/) layout, with the id `mvp-app`:

```
{% block announcement %}      empty by default, outside the shell (scrolls away)
<c-layout id="mvp-app">        arranged by the layout code
├── <c-layout.header>          the header: <c-app.header> and <c-app.navbar>
├── <c-app.sidebar>            the left sidebar: brand row, AppMenu, footer
├── <c-layout.page>            your {% block content %} + flash messages (<c-app.main>)
└── <c-layout.footer>          <c-app.footer>
<c-app.dock>                   mobile bottom navigation, beside the layout
```

The shell is driven by `settings.MVP_CONFIG["layout"]` — similar in spirit to
pydata-sphinx-theme's layout options. See [Configuration](configuration.md) for
every key, its default, and how a value resolves. This page covers what each
setting changes on screen and how to override the shell for one page.

## The layout code

`layout.view` arranges the shell. It is three groups of three letters: the top row, the
middle row and the bottom row, each read left, centre and right. The letters name the
areas: `h` the header, `l` the left sidebar, `p` the page, `r` the right sidebar and
`f` the footer. An upper-case letter keeps that area in place while the page scrolls, and a
lower-case letter lets it scroll away.

```python
MVP_CONFIG = {
    "layout": {
        "view": "lHh LpR lff",
    },
}
```

The default, `lHh LpR lff`, keeps the header, the left sidebar and the right sidebar in place,
and draws the left sidebar the full height of the window, beside the header. `hHh` in the first group
would draw the header across the top instead, over both sidebars. A page changes the code for
itself with `layout_view` in its template context. See [Overriding the layout per
page](#overriding-the-layout-per-page).

The shell's wrapper, a `<div class="contents">` in `mvp/base.html`, carries `data-mvp-breakpoint`
and `data-mvp-collapse`, the left sidebar's settings, so the package's own responsive classes
follow them (see [Responsive visibility](#responsive-visibility)). Keep the wrapper if you
override the `app` block.

## The sidebars' settings

`layout.sidebar` configures the left sidebar and `layout.secondary_sidebar` the right one. Both
take the same four options:

| Key | Values | Meaning |
| --- | --- | --- |
| `behavior` | `auto` (default), `docked`, `overlay` | `auto` and `docked` put the sidebar beside the page from the breakpoint up. `overlay` keeps it a drawer at every width |
| `breakpoint` | `sm`, `md`, `lg`, `xl`, `2xl` | The width from which the sidebar sits beside the page. Below it the sidebar is a drawer |
| `collapse` | `offcanvas`, `icons`, `none` | What the sidebar does when it is closed from the breakpoint up |
| `width` | a CSS length | The width of the open sidebar |

The left sidebar defaults to `lg`, `offcanvas` and `16.25rem`. The right sidebar defaults to `xl`,
`offcanvas` and `18rem`, with `label` naming it for assistive technology. Each is also remembered
between visits, with a cookie that the server reads, so a page is drawn open or closed from its
first paint.

Django tells you at start-up when a value is refused, so it never fails on a page. `mvp.E010` is
an error for a `layout.view` that is empty or not a layout code, and `mvp.E011` is an error for a
`behavior`, `breakpoint` or `collapse` of either sidebar that is not one of the values above. A
project upgrading with `breakpoint: "never"` meets `mvp.E011`: set `behavior` to `"overlay"`
instead.

## The right sidebar

A page gets a right sidebar by filling the `app.secondary_sidebar` block. The shell draws the
sidebar from `layout.secondary_sidebar` and remembers its state under `mvp-secondary-sidebar`:

```html
{% extends "mvp/base.html" %}
{% block app.secondary_sidebar %}
  <h2 class="font-semibold">Related records</h2>
  <p>Anything the page wants beside its content.</p>
{% endblock app.secondary_sidebar %}
```

A page that leaves the block empty draws no right sidebar at all. The header carries a button for
it, labelled by `layout.secondary_sidebar.label`. It is drawn hidden, and django-mvp-layout's
script shows it only on a page that has a right sidebar, so a page without one never shows a
button that does nothing.

The right sidebar is separate from the page's [side panel](#side-panel): `<c-mvp.page.side>` sits
inside the page's content, while the right sidebar is part of the shell and takes the full height
beside it. A page can use either or both.

## Local navigation

A page whose view puts `local_menu` in its context draws that menu as one row of tabs in the
header's tray, under the navbar. Without it the header draws no tray. To fill the tray with
something else, such as a search field, override `{% block app.header.tray %}`. Declaring the
menu and registering its renderer are covered in
[Local navigation](navigation.md#local-navigation).

## Following the shell's state

django-mvp-layout keeps its state on the markup, so a project's own CSS and script follow the
shell without a store of their own:

- `data-mvpl-state` on a sidebar is `open` or `closed`, the state it holds beside the page.
- `data-mvpl-mode` on a sidebar is `docked` while it sits beside the page and `overlay` while it
  is a drawer over it.
- `mvpl:change` is an event on the layout's root, `#mvp-app`. It bubbles, and its `detail` holds
  `left` and `right`, each `{ present: false }` or the sidebar's `mode`, `state`, `collapse`,
  `rail` and `visible`. It fires on open, close and resize, and only when something changed.

```js
document.getElementById("mvp-app").addEventListener("mvpl:change", (event) => {
  const { left } = event.detail;
  document.body.classList.toggle("left-sidebar-visible", left.present && left.visible);
});
```

To style by state, select on the attribute, such as
`.mvp-sidebar[data-mvpl-state="closed"]`. The left sidebar's panel carries `HbF`, the layout's
stacking class that keeps the sidebar's footer in view while its menu scrolls.

## Sidebar breakpoint

`layout.sidebar.breakpoint` sets the viewport width at which the sidebar becomes a
persistent panel. Below the breakpoint it is a drawer over the page, opened by the
dock's sidebar item (or the navbar hamburger, if [you turn it on](#the-navbar-toggle-on-mobile))
and closed by tapping outside it. `layout.sidebar.behavior = "overlay"` keeps it a drawer at every
width.

| Value | Persistent from |
| --- | --- |
| `sm` | 640px |
| `md` | 768px |
| `lg` | 1024px (default) |
| `xl` | 1280px |
| `2xl` | 1536px |

Per-page override — see [Overriding the layout per page](#overriding-the-layout-per-page).

## Sidebar collapse mode

At or above the breakpoint, the toggle in the sidebar's brand row collapses the sidebar, and
the header's toggle opens it again.
`layout.sidebar.collapse` picks the behavior:

- **`"offcanvas"`** (default) — the sidebar slides fully away and content takes the
  full width.
- **`"icons"`** — the sidebar collapses to a 4rem icon rail: menu labels, badges and
  section titles hide, icons center, and hovering an item shows its label as a tooltip.
  The brand logo swaps for the brand icon. A collapsible menu group becomes a hover
  fly-out instead of an indented inline list — the disclosure caret has nowhere to
  point at rail width, so the group's items open as a popover beside the icon instead,
  whether or not the group was expanded in the open sidebar.
  A rail taller than the window scrolls on its own, with no scrollbar, and the page stays
  the window's height. Its tooltips and fly-outs are drawn over the page, beside the
  item, wherever the rail is scrolled to.
- **`"none"`** — the sidebar does not collapse at or above the breakpoint. The toggle in
  the sidebar header and the navbar's toggle are not drawn there, and the saved
  open/closed state is not consulted, so a visitor who collapsed the sidebar under
  another mode still finds it open. Widening the window past the breakpoint opens it.
  Below the breakpoint it is the same drawer as in the other modes, with the same
  toggles. Under `behavior="overlay"` the value has no effect: there is no width at which
  the sidebar is persistent.

In your own sidebar content, hide an element while the rail is collapsed with the class
`mvpl-rail-hide`, which django-mvp-layout provides, or show one only there with
`mvpl-rail-only`. The sidebar menu hides the label, badge and section title of each
top-level entry this way and keeps an `aria-label` on each link and each group's
`<summary>`, so the rail's icons still have names. Entries inside a collapsible group keep
their labels for the group's fly-out. See [the rail's classes](utility-classes.md).

Per-page override — see [Overriding the layout per page](#overriding-the-layout-per-page).

The open/closed state persists across page loads in the `mvpl-mvp-sidebar` cookie, except under
`"none"`, which is always open. On first visit it defaults to open at/above the breakpoint and
closed below it.

## Sidebar size below the breakpoint

Below the breakpoint the sidebar is an overlay drawer, which is how a phone or tablet
meets it. There it is sized for touch:

- its width is django-mvp-layout's `--mvpl-drawer-w`;
- menu items, section titles, the sidebar title and the footer controls use `1rem` text;
- every menu row and button is at least `2.75rem` tall.

At and above the breakpoint the sidebar keeps its usual `16.25rem` width and compact
rows. Under `behavior="overlay"` there is no breakpoint to follow, so the touch
sizing applies below 640px.

The two values are custom properties on the shell's wrapper. Restate them in your own
stylesheet to change the sizing, at whatever width suits your project:

```css
@media (max-width: 1023px) {
  [data-mvp-breakpoint] {
    --mvp-sidebar-text: 1.125rem;
    --mvp-sidebar-target: 3rem;
  }
}
```

| Property | Sets | Value below the breakpoint |
|---|---|---|
| `--mvp-sidebar-text` | Text size of menu items, section titles, the sidebar title and small footer buttons | `1rem` |
| `--mvp-sidebar-target` | Minimum height of menu rows, and the size of buttons | `2.75rem` |

## Sidebar title

`layout.sidebar.title` renders a short text label beside the brand icon in the sidebar
header. Falsey (the default `None`) falls back to the project's `site_name`, then the current
site's name. In the `"icons"` collapse mode the
title hides along with the rail's other labels, leaving just the icon.

```python
MVP_CONFIG = {
    "layout": {
        "sidebar": {
            "title": "Acme Admin",
        },
    },
}
```

Per-page override:

```html
{% block app.sidebar %}
  <c-app.sidebar title="Acme Admin" />
{% endblock %}
```

## Sidebar footer

The sidebar footer is a fixed composition, not a configured widget list: it holds
one control that fills the sidebar's width. A signed-in visitor sees the account button,
labelled "Account menu", with their avatar, name and email, and it opens the user menu. Anyone
else sees a medium-sized log-in button. The theme and language controls are in the header's
actions, not here.

To change what the footer shows on your pages, fill the `app.sidebar.footer` block in
your base template. Its content replaces the packaged footer:

```html
{% block app.sidebar.footer %}
  <div class="mvpl-footer mvp-sidebar-footer w-full border-t border-line p-2">
    <c-mvp.user.sidebar-menu />
    <c-mvp.actions.login size="md" full />
    <myapp.support-link />
  </div>
{% endblock app.sidebar.footer %}
```

`app.sidebar.header` and `app.sidebar.body` work the same way for the brand strip and
the menu. See [Template blocks](#template-blocks). To change the footer everywhere
`<c-app.sidebar>` is used, including in templates that do not extend `mvp/base.html`,
override the component template at `templates/cotton/app/sidebar/footer.html`.

## Boosted sidebar navigation

`layout.sidebar.boost` adds htmx's `hx-boost` to the sidebar. Clicking a menu item then
fetches the next page and swaps it into the document you are already on, instead of
loading a new one. Pages stop flashing white between clicks and the back button still
works, because htmx updates the URL as it goes. htmx already ships with the package, so
the attribute is the whole change.

```python
MVP_CONFIG = {
    "layout": {
        "sidebar": {
            "boost": True,
        },
    },
}
```

It is off by default, because a swapped page is not quite a loaded one:

- Scripts in `{% block extra_js %}` do not re-run, and anything that binds listeners
  once at startup finds its elements gone. The controls django-mvp ships deal with this
  themselves. Your own, and any third-party widget, may not.
- `<head>` is not swapped, so a stylesheet or meta tag a page adds in `{% block head %}`
  never arrives when that page is reached by a boosted link.
- Only sidebar links are boosted. Links elsewhere on the page, and form submissions,
  navigate normally. To boost the rest of the app, put `hx-boost` on your own `<body>`
  in your base template.

Below the sidebar breakpoint, a boosted link closes the mobile drawer on its way out,
so the sidebar never sits over the page it just opened. At desktop widths the sidebar
is persistent and stays exactly as you left it.

Per-page override:

```html
{% block app.sidebar %}
  <c-app.sidebar boost />
{% endblock %}
```

## Loading indicator

The header shows a small spinner at the start of its actions while any htmx request is in
flight: a boosted sidebar link, or anything of your own that carries `hx-*` attributes. It
is shown at every width, and invisible the rest of the time.

htmx marks whichever element is making a request with the `htmx-request` class, and the
spinner shows while any element on the page carries it. The rule lives in the package's
stylesheet (and in the Tailwind preset, for a project that builds its own). Nothing is added
to your elements, so an `hx-indicator` or an in-element `.htmx-indicator` of your own keeps
working as htmx documents it, and shows alongside the header's spinner.

To hide the header spinner, override the header's markup or add
`#mvp-htmx-indicator { display: none; }` to your own stylesheet.

## Breadcrumbs

The breadcrumb trail is drawn in the header, beside the site icon, at the leading
edge of the row. It reads the `breadcrumbs` list an [MVP view](views.md) puts in the
page context, so a view declares its trail the same way it always has:

```python
class ProductDetailView(MVPDetailView):
    model = Product

    def get_breadcrumbs(self):
        return [{"text": "Products", "href": "/products/"}, {"text": str(self.object)}]
```

A page with no trail, such as the entrance or the error pages, renders no navigation
landmark at all, rather than an empty one for a screen reader to announce.

### What a good trail says

| | Guideline |
|---|---|
| 1 | **Start at the first level below home.** The header's site icon already links home, and one Home link is enough. Don't put a `Home` step in the trail. |
| 2 | **Show where the page sits in the site's hierarchy**, never the visitor's history. |
| 3 | **A page with several parents shows one fixed path**, the same for every visitor. |
| 4 | **End with the current page, as text, not a link.** The component does this for a step with no `href`. |
| 5 | **Every other step is a real page** a visitor can go to. A category that only groups items in a menu has no page, so it has no step. |
| 6 | **Skip breadcrumbs on a site only one or two levels deep**, or one read in a fixed order. |
| 7 | **Breadcrumbs add to the sidebar and menus**, never replace them. |
| 8 | **There is no maximum number of steps.** The trail folds whatever doesn't fit into the "…" menu, keeping the parent and the current page. (Fixed-count libraries default to 8, per MUI and Atlassian. The trail doesn't need one.) |
| 9 | **Keep labels short.** Use the page's own short name. Long labels are cut short on narrow screens. |

Source: Nielsen Norman Group, ["Breadcrumbs: 11 Design Guidelines for Desktop and Mobile"](https://www.nngroup.com/articles/breadcrumbs/), except 8's fixed-count note, which is from the MUI and Atlassian breadcrumb documentation.

### How the trail fits

`<c-mvp.breadcrumbs>` measures the box it sits in, not the window, so the same trail fits
the header, a sidebar, a card or a panel. The server draws every step. From the widest
layout to the narrowest, the trail shows the first one that fits:

1. Every step.
2. The middle steps folded into a "…" menu, from the middle outwards. The first step, the parent
   and the current page stay.
3. The first step shrunk to its icon, when it has one.
4. The first step folded too: menu, parent and current page.
5. The parent cut short, and the current page allowed down to 8rem.
6. The menu and the current page only.

The current page keeps up to 16rem before any step above it folds. A step above it is capped at
14rem and cut short with an ellipsis, with its full name in a tooltip. The "…" menu lists the
folded steps in order, opens on a press, takes focus and closes on Escape. Its labels are
translatable. Without JavaScript every step shows and each shrinks with an ellipsis.

Under 36rem of header width the trail takes its own row below the site icon and the buttons,
because beside them a phone leaves it too little room to name the current page.

| Step key | Meaning |
|---|---|
| `text` | the label (required) |
| `href` | the address. A step without one is the current page |
| `icon` | an icon name shown before the label. On a narrow trail the first step shrinks to it |

```html
<c-mvp.breadcrumbs :items="steps" />
```

The same `items` list works in a card, a sidebar or any other box:

```html
<c-card>
  <c-card.header title="Where you are" />
  <c-card.body><c-mvp.breadcrumbs :items="page.breadcrumbs" /></c-card.body>
</c-card>
```

The site icon beside it, and the sidebar toggle, show whenever the left sidebar is closed,
an icon rail included, and give way while it is open beside the page. So the brand appears
once, and on a desktop page with the sidebar open the header's leading edge is the trail
alone. With `collapse` set to `"none"` the sidebar is always open from the breakpoint up, so
there the header draws neither.

### The brand mark

The sidebar's brand row and the header both draw `<c-mvp.brand.mark>`: the site's icon beside
its name. The name is `layout.sidebar.title`, or the project's `site_name` when that is not
set, or the current site's name when neither is. Override the component at
`templates/cotton/mvp/brand/mark.html` to draw your own mark everywhere it appears. The name
carries `mvpl-rail-hide`, so a collapsed rail keeps the icon alone.

### The navbar toggle on mobile

Below the breakpoint the header does not draw its own sidebar toggle. The mobile dock
ships an item that opens the sidebar, and header space on a phone is worth more to the
trail. A project without a dock, or one that has emptied it, turns the header's toggle
back on:

```python
MVP_CONFIG = {
    "layout": {"navbar": {"mobile": {"sidebar_toggle": True}}},
}
```

At and above the breakpoint the toggle behaves as before, so an off-canvas sidebar that
has been collapsed can always be reopened. Under `behavior="overlay"` there is no wide
layout, and the toggle is always drawn.

Putting the trail in the header rather than above the page body gives every page back
a row of vertical space, and puts "where am I" where a person already looks for it.
To draw a trail somewhere else instead, place `<c-mvp.breadcrumbs :items="page.breadcrumbs" />`
wherever you want it and override the `app.header` block with your own header.

### A trail from a template

A page whose view is not an MVP view has no `breadcrumbs` list to read. That is the usual
case when your templates wrap another package's views. Fill the `app.breadcrumbs` block
with the steps instead, one `<c-mvp.breadcrumbs.item>` each. A step with an `href` is a link,
and the one without is the current page:

```html
{% extends "base.html" %}

{% block app.breadcrumbs %}
  <c-mvp.breadcrumbs.item text="Account Center" href="{% url 'account-center' %}" />
  <c-mvp.breadcrumbs.item text="Email addresses" />
{% endblock app.breadcrumbs %}
```

The block holds the steps only. The header draws the `<nav>` around them, in the same
place and with the same folding behaviour as a trail from a view.

- A filled block replaces the trail the view declared. The two are not joined.
- A block left empty, or holding only whitespace, falls back to the view's trail.
- `{{ block.super }}` gives the steps of the template you extend, so a child template can
  add a step to its parent's trail. It does not give the view's trail.
- A template that fills `app.navbar.start` has replaced the whole leading region, trail
  included, so `app.breadcrumbs` draws nothing there.

## Navbar widgets

The header draws two lists of **Cotton component names** at its right end, both in order and
both through `<c-component :is="...">`:

- `layout.navbar.end` — the widgets that need room, such as a search field. Empty by default.
- `layout.navbar.actions` — a row of small square buttons after them. The default is the
  theme control and the language switcher.

```python
MVP_CONFIG = {
    "layout": {
        "navbar": {
            "end": ["mvp.actions.search", "myapp.notifications-bell"],
            "actions": [
                "mvp.actions.theme-controller",     # light/dark toggle
                "mvp.actions.language-switcher",    # i18n language menu
            ],
        },
    },
}
```

A name is written in full, as it would follow `c-` in a tag, and nothing is added
to it for your project. A packaged widget carries the `mvp.` prefix:
`"mvp.actions.theme-controller"` → `templates/cotton/mvp/actions/theme_controller.html`.
Your own component is listed by its own name: `"myapp.notifications-bell"` →
`templates/cotton/myapp/notifications_bell.html`. Any component in your project's
cotton directory works, so app-specific widgets need no configuration beyond the name.

While the left sidebar is a drawer, which is how a phone meets it, the header has no room for
the actions, so they are drawn in a row under the sidebar's brand instead. Only one of the two
rows shows at a time. A log-in button listed in `end` is always the header's last item.

**Each list is drawn once, at every width.** The navbar hides nothing else on your behalf.
Below the [sidebar breakpoint](#sidebar-breakpoint) the row also holds the site icon and the
[breadcrumb trail](#breadcrumbs), so what gives way on a phone is your project's
decision:

- List fewer widgets.
- Write a widget that hides itself. A component whose root carries
  [`mvp-desktop-only`](#responsive-visibility) is shown from the sidebar
  breakpoint up and hidden below it.

### Language switcher: dropdown or modal

Two i18n language pickers ship as widgets — use whichever fits the slot:

- **`mvp.actions.language-switcher`** — a compact dropdown menu. Best in the navbar, where
  it opens in place.
- **`mvp.actions.language-switcher-modal`** — a globe button that opens a centered modal with
  a responsive, tappable grid of languages (one column on phones, two from `sm` up), the
  active language highlighted. Better for touch and for narrow slots like the
  narrow slots such as a toolbar, where a dropdown would be cramped. It's the variant the
  header's actions ship with by default, for that reason.

Both post to Django's `set_language` view and preserve the current path, so they are
interchangeable. For a signed-in person they post to django-mvp's `mvp-set-language` view
instead (`/account/preferences/language/`), which stores the language they pick as their
[preference](account-center.md#the-preferences-page) and then hands the request to
Django's `set_language`, so the cookie and the `next` redirect behave the same. A visitor's
switcher is unchanged and stores nothing. Placing either in the header is a `MVP_CONFIG` setting (above); placing
one in the sidebar footer instead of the packaged one means filling the
`app.sidebar.footer` block — see [Sidebar footer](#sidebar-footer).

If you place the modal switcher in more than one slot on the same page, give the extra
instances a distinct dialog id so they don't collide — this needs a wrapper component,
since `MVP_CONFIG` names take no attributes:

```html
{# templates/cotton/myapp/footer_language.html #}
<c-mvp.actions.language-switcher-modal id="footerLanguageModal" />
```

For one-off, page-specific widgets, the template block still works and renders before
the configured list:

```html
{% block app.navbar.end %}
  <c-my-page-widget />
{% endblock %}
```

## Header position

The layout code decides whether the header stays in view. An upper-case `H` in the code, as in
the default `lHh LpR lff`, pins the header while the page scrolls, and a lower-case `h` lets it
scroll away with the page. Set it for the whole site in `layout.view`, or for one page with
`layout_view`.

## Header height

The header's height is not a constant: a tray, a wrapped breadcrumb trail or your own `above`
and `below` content change it. django-mvp measures the header and publishes the result as the
custom property `--mvp-header-height` on `:root`, updating it whenever the header's size changes.
A header that scrolls away (a lower-case `h` in the layout code) and a page with no `.mvp-header`
publish `0px`. Until the script has run the property is `4rem`.

The stylesheet already uses it to pad the document's scroll, so a link to an anchor and a field
focused by keyboard land below a pinned header instead of under it.

To keep an element of your own clear of the header, read the property. A sticky sidebar of your
own sits just under the header like this:

```css
.my-sticky-column {
  position: sticky;
  top: calc(var(--mvp-header-height) + 1rem);
}
```

To use a different fallback, set the property in your own stylesheet; the packaged `4rem` has no
specificity, so your `:root` rule wins until the script writes the measured value.

## Header and dock background

The header and the mobile dock are solid by default, in the page's own background colour. An app
installed on a phone draws the status bar and the home indicator over the top and bottom edges of
the page, and a solid background keeps the header and the dock readable underneath them.

Their default classes, `mvp-header-bg` and `mvp-dock-bg`, read the colour from the applied theme,
so a theme can give either one a colour of its own. The sidebar's `mvp-sidebar-bg` does the same.
See [Coloring the header, the dock and the sidebar](theming.md#coloring-the-header-the-dock-and-the-sidebar).

`layout.navbar.class` sets the header's background classes and `layout.dock.class` sets the
dock's. Each replaces the default rather than adding to it, so a region given a class here no
longer follows the theme. For the translucent, blurred look both used to have:

```python
MVP_CONFIG = {
    "layout": {
        "navbar": {"class": "backdrop-blur"},
        "dock": {"class": "bg-transparent backdrop-blur"},
    },
}
```

The packaged stylesheet only has the classes it was built with. `bg-base-100` through
`bg-base-300`, `bg-transparent` and `backdrop-blur` are in it. For anything else, build your own
stylesheet with `python manage.py mvp_tailwind`.

The setting's classes go on the layout's header area, `<c-layout.header>`. To change one
page's header, restate the `app.header` block with your own classes there. The block holds the
whole area, so write `<c-layout.header>` with the `mvp-header` class yourself (see [Header slots
versus header blocks](#header-slots-versus-header-blocks) for the blocks to carry along):

```html
{% block app.header %}
  <c-layout.header class="mvp-header bg-base-100">
    <c-app.header :page="page" />
  </c-layout.header>
{% endblock %}
```

The dock is daisy-cotton's `<c-dock>`, which has no default class of its own. The shell's
dock template passes it `layout.dock.class`; a `<c-dock>` you write yourself takes the class
you give it. [The mobile dock](navigation.md#the-mobile-dock) shows how to declare one.

## Announcement banner

`{% block announcement %}` sits outside the app shell entirely — before the
layout, not inside it. Content placed there renders in
normal document flow above the shell, so it scrolls away with the page while
the header inside `app.header` keeps its own position unaffected. It
ships empty: declaring the slot is the whole feature, and what goes in it —
a promotion, a release note, a one-time offer — is entirely your call, the
same way `app.header.tray` decides nothing on your behalf.

```html
{% block announcement %}
  <div class="alert alert-info rounded-none justify-center">
    New in this release: dark mode. <a href="/changelog/" class="link">See what's new</a>.
  </div>
{% endblock %}
```

## Positioning inside the main area

`<c-app.main>` is `relative`, so it is the containing block for anything your
page positions absolutely. An element with `absolute` anchors to the content
area rather than to the browser window, which keeps it clear of the sidebar and
the header:

```html
{% block content %}
  <button class="btn btn-circle btn-primary absolute top-0 right-0 m-4">+</button>
  ...
{% endblock %}
```

The content area is as tall as its content, so `bottom-0` means the bottom of
the content, not the bottom of the window. For something pinned to a window
edge, use `fixed` as before.

## Full-page content

By default, page content scrolls with the window: `<c-app.main>` grows as tall as
its content and the browser handles scrolling. Some content — a full-bleed map, most
JavaScript-driven widgets — instead wants to fill the space the shell gives it and
handle its own scrolling.

Put `fill` on `<c-mvp.page>`. That is the whole opt-in:

```html
{% block content %}
  <c-mvp.page fill>
    <c-mvp.page.content>
      <div id="map" class="h-full w-full"></div>
    </c-mvp.page.content>
  </c-mvp.page>
{% endblock %}
```

There is nothing to configure above the page, and no setting for it. `fill` marks
the page, and the shell responds to the mark: its wrapper becomes a flex column with a viewport-height
floor and the layout's page area stretches to fill it, `<c-app.main>` is already `flex-1`, and
`<c-mvp.page.content>` is already `flex-1 min-h-0`. Your content can then take
`h-full` and scroll internally.

The demo runs a Leaflet map this way at `/layout/full-page/`.

In the layout, the marked page is drawn inside the page area (`.mvpl-page`), and the
styles key off the mark there.

Pages without `fill` are untouched. The shell's markup is identical either way —
the rule is scoped to pages carrying the mark, so on every other page it does not
apply at all.

The floor is stated rather than inherited because the sidebar only supplies a
height at some widths. At or above `layout.sidebar.breakpoint` the sidebar sits beside the page
and the page area stretches to match it. Below the breakpoint the sidebar is a drawer,
positioned out of the document flow, and contributes no height at all. A page that relied on
inheriting one worked on a desktop and rendered into nothing on a phone.

The mobile dock moves into the flow on a filled page, so it sits below your
content instead of over it. Everywhere else the dock is fixed to the bottom of
the viewport, and the page ends a dock's height higher below the sidebar's
breakpoint, so its last inch is still reachable. A filled page does not scroll, so a fixed dock would
permanently cover the bottom 4rem — on the demo map, Leaflet's zoom controls and
attribution. Nothing to configure: `fill` carries this too.

### Dropping the footer

A page given over to one widget often has nothing for a footer to say, and every
row it takes is a row the content does not get. Override the block with nothing:

```html
{% block app.footer %}
{% endblock %}
```

The demo map page does exactly this.

### Dropping the dock

The dock is the only navigation below the sidebar breakpoint, so leave it alone
unless navigation is genuinely unwanted on that page. A landing page that also
drops the sidebar is the usual case: the dock's menu button would open a sidebar
that is not there. Override the block with nothing:

```html
{% block app.dock %}
{% endblock %}
```

## Side panel

A page can have a column beside its title and content: a table of contents, filters, related
links. Fill the `page.side` block of `page_view.html` with a `<c-mvp.page.side>`:

```html
{% extends "page_view.html" %}

{% block page.side %}
  <c-mvp.page.side label="On this page"
                   id="toc"
                   width="sm"
                   breakpoint="xl"
                   collapse="drawer"
                   align="content"
                   position="end"
                   :sticky="True"
                   class="my-panel">
    <ul class="menu menu-sm">
      <li><a href="#install">Installing</a></li>
      <li><a href="#settings">Settings</a></li>
    </ul>
  </c-mvp.page.side>
{% endblock page.side %}
```

Left empty, the block changes nothing: the page is drawn exactly as it was, with no extra wrapper.
The demo's Layout > Side Panel page has a form that switches every option below.

| Attribute | Values | What it does |
| --- | --- | --- |
| `label` | text, required | The panel's heading and the accessible name of its landmark |
| `id` | text, default `page-side` | The id of the panel's root element. The `<aside>` inside it is `{id}-panel` |
| `width` | `sm`, `md` (default), `lg` | The column's width: 14rem, 16rem or 20rem |
| `breakpoint` | `lg`, `xl` (default), `2xl`, `:breakpoint="False"` | The screen width from which the panel is a column. `:breakpoint="False"` keeps it a drawer or a stacked block at every width |
| `collapse` | `drawer` (default), `stack` | Below the breakpoint: an off-canvas drawer, or a block stacked with the content. A drawer is not shown until the page gives the reader a way to open it: a [`<c-mvp.page.side.toggle>`](components.md#page-structure) |
| `align` | `title` (default), `content` | Whether the column starts level with the page title or with the content under it |
| `position` | `end` (default), `start` | Which side of the content the panel sits on. In a right-to-left page `start` is the right |
| `sticky` | `True` (default), `False` | Whether the column sticks under the header while the page scrolls |
| `class` | text | Extra classes on the panel's root element |

From its breakpoint the column sticks just under the header, at the header's current height (see
[Header height](#header-height)). A panel taller than the space under the header has no scrollbar
of its own. It moves with the page in the direction the reader scrolls until its foot, or its top
on the way back, is in view, and holds there. A control reached by keyboard is brought clear of the
header and of the foot of the screen. On a page that [fills the shell](#full-page-content) the
panel is as tall as the page, does not stick, and scrolls inside itself; its `<aside>` is then a
tab stop so a keyboard reader can scroll it.

The panel's root carries the offset as `--mvp-page-side-top` while it is moving, and has no such
property when the panel fits, below the breakpoint and on a filled page. A style of your own can
read it, but should not set it: the script rewrites it on every scroll.

The panel is a landmark named by its heading. In the page it comes after the title, then before
the content when `position` is `start` and after it when `end`, so the reading and tab order
match what the reader sees.

### On a narrow screen

Below its breakpoint a panel has no room for a column, and `collapse` decides what it becomes.

With `collapse="drawer"`, the default, the panel is off-canvas and opens from its own edge when
the reader activates a `<c-mvp.page.side.toggle>`. Place the button where the reader will look
for it, such as the page's `page.actions` block or a list toolbar:

```html
{% block page.actions %}
  <c-mvp.page.side.toggle for="toc" text="Contents" />
{% endblock page.actions %}
```

`for` is the `id` of the panel and defaults to `page-side`. The button reports whether the
drawer is open through `aria-expanded` and is hidden from the panel's breakpoint up, on a page with
no drawer panel, and when `collapse` is `stack`. While the drawer is open:

- the page behind it is dimmed and everything outside the panel is `inert`, so neither a click nor
  Tab reaches it;
- focus moves to the panel's close button, and Tab and Shift+Tab stay inside the panel;
- Escape, the close button and a click on the dimmed page each close it and return focus to the
  button that opened it;
- following a link in the panel to a place on the same page, such as an "On this page" list,
  closes it and moves focus to that place instead of back to the button.

Widening the window past the breakpoint with the drawer open closes it and leaves nothing
`inert`. A drawer with no button on the page is not shown at all and nothing in it can take
focus, which suits a table of contents that only repeats the headings the reader is scrolling
past.

With `collapse="stack"` the panel is drawn full width with the content, before it when
`position` is `start` and after it when `end`, and needs no button.

`:breakpoint="False"` keeps the panel a drawer, or a stacked block, at every width, so the button
stays on screen at every width too.

When something replaces an open panel, such as an htmx swap of the element with the panel's `id`,
the drawer releases `inert` as it goes. Focus is not moved.

### A side panel in a template of your own

`<c-mvp.page.layout>` does the arranging, and `page_view.html` calls it. A template that does not
extend the page template calls it itself, with the title in the `header` slot, the panel in the
`side` slot and the content as the default slot:

```html
<c-mvp.page.layout class="mt-4">
  <c-slot name="header"><h1 class="text-3xl font-bold">Release notes</h1></c-slot>
  <c-slot name="side">
    <c-mvp.page.side label="Versions" position="start">
      <ul class="menu menu-sm"><li><a href="#v2">2.0</a></li></ul>
    </c-mvp.page.side>
  </c-slot>
  <p>The notes themselves.</p>
</c-mvp.page.layout>
```

With the `side` slot empty or missing, the layout draws the header and the content and nothing
else, so the same template serves a page with a panel and a page without. The layout reads the
panel's `position` from the markup the panel renders, so a replacement panel template keeps
the `data-mvp-side-position` attribute on its root element. `class` reaches the layout's wrapper,
which is drawn only when there is a panel.

## Printing

A printed page carries the content alone. The sidebar, the navbar and the dock are left off, and
the content takes the full width of the paper, whatever the sidebar's state on screen.

Print uses a white page and black text in every theme, including a dark one. Brand colours such
as `primary` keep their theme values. To print a page differently, add your own `@media print`
rules marked `!important`, as the package's are.

A [full-page](#full-page-content) view with a table prints every row of the page being viewed,
running across as many sheets as it needs, with the heading and footer rows repeated on each. Any
other full-page view, such as a map, keeps its bounded height and prints as one sheet.

A table fits the width of the paper with all of its columns. Its text and padding get smaller, and
every cell wraps, inside a word if it has to, including a column that names `mvp-col-nowrap`. A
table with many columns reads better printed in landscape. To leave a column off the printout, name
`print:hidden` on each of its cells:

```python
class ProductTable(tables.Table):
    barcode = tables.Column(
        attrs={
            "th": {"class": "print:hidden"},
            "td": {"class": "print:hidden"},
            "tf": {"class": "print:hidden"},
        }
    )
```

## Overriding the layout per page

`layout.view` is the default code for every page. To arrange one page differently, set
`layout_view` in the template context. Wrapping `{{ block.super }}` keeps the shipped shell:

```html
{% block app %}
  {% with layout_view="hHh lpr fFf" %}{{ block.super }}{% endwith %}
{% endblock %}
```

The same variable can be supplied from the view's context (`{"layout_view": "hHh lpr fFf"}`) when
the choice belongs to the view. Only `layout_view` is read from the context: the sidebar's
breakpoint, behavior and collapse come from `MVP_CONFIG` alone.

## Responsive visibility

The shell's wrapper carries the left sidebar's settings as two attributes: `data-mvp-breakpoint`
(`sm`, `md`, `lg`, `xl`, `2xl`, or `never` when the sidebar's behavior is `overlay`) and
`data-mvp-collapse` (`offcanvas`, `icons` or `none`). `mvp/tailwind/base.css` selects on
both to decide what shows at which width, and three classes are available for your own
markup to reuse the same rules instead of writing new media queries:

"Desktop" and "mobile" here mean what they mean everywhere else in this package: mobile is
where the sidebar is a drawer over the page, desktop is where it sits beside it.
The configured breakpoint is the line between them.

| Class | Shown | Hidden |
| --- | --- | --- |
| `mvp-desktop-only` | desktop — at and above the configured breakpoint | on mobile. With `behavior="overlay"` there is no desktop, so it is shown at every width rather than hidden at every width |
| `mvp-mobile-only` | mobile — below the configured breakpoint | on desktop, and at every width with `behavior="overlay"`, so it never doubles up with the unconditionally shown `mvp-desktop-only` region |
| `mvp-dock-only` | mobile — below the configured breakpoint | on desktop. With `behavior="overlay"` it keeps showing at every width, unlike `mvp-mobile-only`: it has no unconditionally-shown desktop counterpart to avoid doubling up with, and the sidebar is a drawer at every width in that mode |

**They set `display: flex` when shown.** An element that needs a different display box should wrap one of them rather than combine it with a display utility: the package's rules sit outside Tailwind's utility layer and win against it whatever the specificity, so `class="mvp-mobile-only hidden"` resolves to `flex`.

Any descendant of the wrapper can carry one — the header's widget lists, its own copy of the
sidebar-toggle button and site icon, and the mobile dock are all built from these.

## Template blocks

`mvp/base.html` is the shell, and every view template chains from it, directly
or by way of `page_view.html`:

| Template | Extends | Role |
| --- | --- | --- |
| `mvp/base.html` | — | The shell. Owns every `app.*` block. |
| `base.html` (packaged) | `mvp/base.html` | A forwarder that defines nothing. Because view templates extend the unqualified name `base.html`, a `templates/base.html` of your own is picked up automatically and replaces this one everywhere — the file to put project-wide `app.*` overrides in. |
| `page_view.html` | `base.html` | Standard page chrome. Owns every `page.*` block. |
| `list_view.html`, `detail_view.html`, `form_view.html`, `mvp/dashboard.html`, `mvp/landing.html`, `mvp/placeholder_view.html` | `page_view.html` | Fill some of those blocks |
| `table_view.html` | `list_view.html` | Re-declares the `page.*` blocks in its own markup — see [Table pages are laid out differently](#table-pages-are-laid-out-differently) |
| `delete_view.html` | `form_view.html` | Fills the form blocks |
| `mvp/entrance.html`, `mvp/error_base.html` | `mvp/base.html` | Replace the shell with a centred card |

The [Account Center](account-center.md) has its own layout, `mvp/account/base.html`, which
extends `base.html` rather than `page_view.html` and fills `app.main` with a container the
width of a form page, around the page's `content` block. It draws no navigation of its own;
the sidebar carries the area's menu.

### Layer 1 — shell blocks, from `mvp/base.html`

| Block | Replaces |
| --- | --- |
| `head`, `title`, `extra_js` | document head / scripts |
| `announcement` | a banner slot outside the app shell (empty by default) |
| `app` | the entire app shell, the layout and its wrapper |
| `app.sidebar` | the sidebar (default: `<c-app.sidebar />`; it reads the current [mounted app](mounted-apps.md) from the context on its own) |
| `app.sidebar.header` | the sidebar's top strip: brand icon, title, collapse toggle |
| `app.sidebar.body` | the sidebar's menu, and the back link inside a mounted app |
| `app.sidebar.footer` | the sidebar's [fixed footer](#sidebar-footer) |
| `app.header` | the header: the navbar, then the tray |
| `app.navbar` | the navbar row. The tray is left alone |
| `app.navbar.start` | the navbar's leading region: sidebar toggle, site icon, breadcrumbs |
| `app.breadcrumbs` | the steps of the [breadcrumb trail](#a-trail-from-a-template). Left empty, the trail the view declared |
| `app.navbar.center` | nothing by default. Its content sits in the middle of the row |
| `app.navbar.end` | nothing by default. Its content is added before the [configured widgets](#navbar-widgets) |
| `app.header.tray` | the header's tray: the [local navigation](#local-navigation) of a view that sets `local_menu`, otherwise nothing. A full-width row below the navbar |
| `app.main` / `content` | the main area / page content |
| `app.secondary_sidebar` | the content of the [right sidebar](#the-right-sidebar). Empty by default, which draws no right sidebar |
| `app.messages` | the message toasts, drawn after `content` |
| `app.footer` | the footer |
| `app.dock` | the mobile dock |

**Which blocks hold their area.** The layout draws its header, page and footer areas around
the blocks that fill them, and a left sidebar around `app.sidebar`. `app.main` sits inside the
page area, so a page that fills it, such as the account pages, is still drawn in the page area.
`app.header`, `app.sidebar` and `app.footer` hold their own area: empty one of them and no such
area is drawn at all, which is how a page drops the footer.

**A region block left empty draws the packaged default.** `app.sidebar.header`,
`app.sidebar.body`, `app.sidebar.footer` and `app.navbar.start` each replace their
region when they have content and stand aside when they have none. The default belongs
to the component, so `{{ block.super }}` is empty inside them: a template that wants
the packaged region plus something of its own writes the region out.

```html
{% extends "mvp/base.html" %}

{% block app.navbar.center %}
  <label class="input input-sm">
    <c-icon name="search" />
    <input type="search" placeholder="Search projects" aria-label="Search projects" />
  </label>
{% endblock app.navbar.center %}

{% block app.header.tray %}
  <div role="tablist" class="tabs tabs-lift px-3">
    <a role="tab" class="tab tab-active" aria-selected="true">Overview</a>
    <a role="tab" class="tab">Members</a>
  </div>
{% endblock app.header.tray %}
```

`app.navbar.end` adds to the configured widgets and does not replace them. To drop a
widget, change [`layout.navbar.end`](#navbar-widgets). Nothing in the navbar is hidden
on a narrow window for you, so content placed in `center` or `end` has to fit a phone
or hide itself.

The demo project's Layout pages draw each region and list the blocks inside it.

To change a region wherever its component is used, override the component template
itself (for example `templates/cotton/app/sidebar/footer.html`).

### Layer 2 — `page.*` blocks

**If your page is backed by an MVP view, `{% block content %}` is already spent.**
`page_view.html` fills it with the page chrome — the container, the title bar,
the content region and the footer toolbar. Overriding `content` in a template
that extends an MVP view template throws all of that away and leaves you with
a bare region inside the shell. Override a `page.*` block instead.

| Block | Declared in | Region |
| --- | --- | --- |
| `page.header` | `page_view.html` | Above the title. Empty by default — the breadcrumb trail moved to the app header |
| `page.content-wrapper` | `page_view.html` | The content region, title bar included |
| `page.side` | `page_view.html` | A [side panel](#side-panel) beside the title and content. Empty by default; left empty, the page is drawn as it always was |
| `page.title` | `page_view.html` | The title area: eyebrow, heading, lead, info trigger and actions, drawn in the page's [title layout](#page-title) |
| `page.eyebrow`, `page.heading`, `page.lead`, `page.info` | `page_view.html` | One argument of the title each, inside `page.title`. See [Replacing one part of a page's title](#replacing-one-part-of-a-pages-title) |
| `page.actions` | `page_view.html` | The view's action buttons, in the title area. On list and table pages they are in the toolbar |
| `page.content` | `page_view.html` | **The page body. This is the usual override.** |
| `page.footer` | `page_view.html` | The toolbar below the content |
| `page.hero` | `mvp/landing.html` | A full-width band above the content region |
| `entrance` | `mvp/entrance.html` | The centred card itself, restated when you want a different width |
| `before_form` | `form_view.html` | Above the form, inside `page.content` |
| `formset` | `form_view.html` | The formset rows inside the form |
| `actions` | `form_view.html` | The form's submit and delete buttons |
| `after_form` | `form_view.html` | Below the form, inside `page.content` |

What the shipped views already put in these:

- `list_view.html` fills `page.content` with the toolbar (search, the result count,
  sort, filter and add, in that order), the list and the pagination. Its
  `page.actions` holds the view's actions, then the add button, and sits at the end of
  the toolbar, not in the title area.
- `detail_view.html` fills `page.actions` with the view's actions, then edit and delete links, and leaves
  `page.content` deliberately empty — that empty block is where your own
  detail template goes.
- `form_view.html` fills `page.content` with the form, and extends `head` and
  `extra_js` with the form's own media. Its views ask for a narrower column — see
  [Form pages sit in a narrower column](#form-pages-sit-in-a-narrower-column).
- `mvp/landing.html` overrides `content` wholesale, so it has `page.hero`,
  `page.content-wrapper`, `page.content` and `page.footer` but **not**
  `page.header`, `page.title` or `page.actions`.
- `mvp/error_base.html` replaces the `app` block with a centred card and
  exposes `error_code`, `heading`, `description` and `actions` instead of any
  `page.*` block.

### Page title

Every page draws its title area with `<c-mvp.page.title>` from six arguments: an eyebrow, the
title, a lead, actions, and the info text and info actions. A view sets them (see
[Page basics](views.md#page-basics)), and the title arranges them in one of four layouts:

| Layout | Arrangement |
| --- | --- |
| `default` | The eyebrow, title and lead in one column, with the actions beside them from `md` up and under them below it |
| `inline` | The actions at the end of the title's own row at every width, the lead across the full width below |
| `centred` | Every argument centred in one column, the actions under the lead |
| `compact` | One row holding the eyebrow, the title and the info trigger, with the lead shown only where there is room and the actions at the end |

Every layout draws each argument it is given and nothing for one it is not. The title is the
page's one `<h1>`, and the info trigger sits beside it, never inside it. A page with an empty
title draws no `<h1>` and still draws the info trigger when there is info text.

A page draws the layout [`MVP_CONFIG["page_title"]["layout"]`](configuration.md#page_titlelayout)
gives its page type: `default` on page, form, detail and delete pages, `inline` on list pages
and `compact` on table pages. One setting changes the title of every page in a project, and a
view chooses its own with [`page_title_layout`](views.md#page-basics), which wins over the
setting. A name that is not a shipped layout or [a Cotton component of your own](#a-layout-of-your-own) raises
`ImproperlyConfigured`: when the page renders, for a view's name, and at startup, for the
setting.

A table page draws the compact layout inside its toolbar's bar. In any other layout the
title is drawn above the bar, and the bar keeps its controls and its result count.

A template that picks a layout by name resolves it with `title_layout_component`, which is
a function in `mvp.utils` and a filter in the `mvp` template library. A shipped name returns
its component, `mvp.page.title.centred` for `centred`. Any other name must be a Cotton
component of your own, and it is returned unchanged when it exists. A name that is neither
raises `ImproperlyConfigured`. `mvp.utils.TITLE_LAYOUTS` lists the four shipped names.

```django
{% load mvp %}
<c-component is="{{ 'centred'|title_layout_component }}" only>
  <c-slot name="heading">Welcome</c-slot>
</c-component>
```

### Replacing one part of a page's title

Each argument of the title has a block in every page template, so a project template that
extends one can replace that argument alone and leave the rest to the view:

| Block | Replaces | Holds by default |
| --- | --- | --- |
| `page.eyebrow` | The eyebrow | The view's `page_eyebrow` |
| `page.heading` | The heading's text | The view's `page_title` |
| `page.lead` | The lead | The view's `page_lead` |
| `page.info` | The whole info trigger | The trigger drawn from `page_info` and `page_info_actions` |
| `page.actions` | The page's actions | The view's `page_actions`, drawn as buttons. A detail page adds Edit and Delete after them. On list and table pages they are in the toolbar, before the add button |
| `page.title` | The whole title area | All of the above, in the page's layout |

```django
{% extends "detail_view.html" %}
{% block page.lead %}
  Placed by <a href="{{ object.customer.get_absolute_url }}">{{ object.customer }}</a>
{% endblock page.lead %}
```

A block holds markup, so a lead can carry a link. Every layout draws what a block gives it.

- A block filled with nothing removes that argument, though the view sets it, and the title
  draws no empty element in its place.
- Emptying `page.heading` removes the `<h1>` and keeps the info trigger. Emptying `page.info`
  removes the trigger and keeps the heading.
- A block you fill leaves the others alone: the lead you write sits under the heading the
  view set.
- A template that fills `page.actions` replaces everything the block held, Edit and Delete on a
  detail page and the add button on a list or table page included. Write `{{ block.super }}`
  in it to keep them.
- `page.title` replaces the whole area, and its own blocks go with it, so a template that fills
  it draws the title itself, with `<c-mvp.page.title>` or plain markup.

A template that is not one of the page templates calls `<c-mvp.page.title>` itself, with the
arguments as attributes and the actions in its `actions` slot. It draws what a page view draws
for the same arguments, in the layout it names, and in `inline` when it sets `inline_actions`
and names none. See [The page title](components.md#the-page-title).

### A layout of your own

When none of the four layouts is the arrangement you want, write one as a Cotton component
of your own and name it where you would name a shipped layout. It draws the same arguments, so
every page type and every block works with it unchanged.

1. Write the component in your project's `cotton/` directory, as `<name>.html` or
   `<name>/index.html`. It declares the five slots it receives, and draws each only when it
   has content:

   | Slot | Holds |
   | --- | --- |
   | `eyebrow` | The eyebrow's text |
   | `heading` | The heading's text. The layout draws the `<h1>` |
   | `lead` | The lead's text |
   | `info` | The info trigger and its dialog, ready to draw |
   | `actions` | The page's buttons. Empty on list and table pages, which draw theirs in the toolbar |

   ```django
   {# templates/cotton/myapp/banner_title.html #}
   {% load mvp %}
   <c-vars eyebrow heading lead info actions class />
   <header class="border-b border-line pb-4 {{ class }}" {{ attrs }}>
     {% if eyebrow|slot_is_empty is False %}<p class="text-sm uppercase">{{ eyebrow }}</p>{% endif %}
     <div class="flex items-center gap-2">
       {% if heading|slot_is_empty is False %}<h1 class="text-2xl font-bold">{{ heading }}</h1>{% endif %}
       {{ info }}
     </div>
     {% if lead|slot_is_empty is False %}<p>{{ lead }}</p>{% endif %}
     {% if actions|slot_is_empty is False %}<div class="flex gap-2">{{ actions }}</div>{% endif %}
   </header>
   ```

2. Name it in the settings, for every page or for one page type, or on a view:

   ```python
   MVP_CONFIG = {
       "page_title": {"layout": "myapp.banner_title"},
   }

   class OverviewView(MVPTemplateView):
       page_title_layout = "myapp.banner_title"
   ```

   The name is the one you would write after `c-`: `myapp.banner_title` is
   `templates/cotton/myapp/banner_title.html`.

Your layout receives what a shipped one receives. A template block you fill reaches it in
place of the view's value, and a block filled with nothing arrives as an empty slot. Draw
`{{ attrs }}` on the root element so an attribute a caller adds, such as an `id`, lands there.
Keep the info trigger beside the `<h1>` and not inside it, as the shipped layouts do: a control
inside a heading becomes part of the heading's announced text.

A table page draws a layout of your own above its toolbar's bar, as it does any layout but
`compact`. A name that is not a component raises `ImproperlyConfigured` when the page renders,
or at startup when it is in the setting.

### Form pages sit in a narrower column

A form stretched across the full container is hard to scan, so the form views set
`page_width = PageWidth.NARROW` and the whole page sits in one centred column, 672px
(`max-w-2xl`) wide. The title bar, anything in `page.header` or `before_form`, the form,
its buttons and `after_form` all share it, which keeps every left edge on the page in
line. Below that width the column is simply the screen, less a `1rem` gutter each side.

- Every form page gets the same column by default: create, update, delete and plain form
  pages, with or without formset rows. The template never widens a page because of what
  the form contains.
- The buttons stack at full width on a small screen and sit in a row from `md` up. On
  an update page the delete link moves to the far end of that row.
- `delete_view.html` extends `form_view.html`, so a delete page has the same column.

For a form that needs more room, set `page_width` on the view. `PageWidth.MEDIUM` is an
896px column, which suits fields side by side or a row of related records. See
[Page width](views.md#page-width) for every value.

`page_view.html` hands the view's width to the `<c-mvp.container>` around the page, so
every page built on it follows `page_width`, not only form pages.

The space above the title is the same on every page built on `page_view.html`: `1rem`
on a small screen and `2rem` from `md` up.

### Table pages are laid out differently

`table_view.html` also overrides `content` wholesale rather than reusing
`page_view.html`'s markup, because the intermediate container breaks the chain
the full-height layout depends on. All six `page.*` names are re-declared, so
an override you wrote still applies. It lands in a different position, though,
and the defaults around it are different:

- `page.header` is empty, as it is on every other page. Anything you put in it is
  drawn above the toolbar. The breadcrumb trail is drawn by the app header.
- `page.title` is the title area. In the compact layout, the default for a table page,
  it is the start of the toolbar's bar: a plain `<h1>` and the info icon in one row,
  with the count beside it in its own `page.summary` block. In any other layout it is
  drawn above the bar, and the bar keeps the count, the controls and the toggle.
- `page.actions` holds the view's actions, then the add button. It sits at the end of the
  toolbar row, as on a list page, and stays when the toolbar's panel is closed. Write
  `{{ block.super }}` in an override to keep both.
- `page.footer` holds the pager, in a bar pinned below the rows. It is not drawn for
  a single page.
- The toolbar adds blocks of its own. See
  [Putting your own controls in the toolbar](integrations.md#putting-your-own-controls-in-the-toolbar).
- `app.footer` is blanked to an empty block. The shell footer does not render
  on a table page. Restore it in your own template if you want it back.

### Header slots versus header blocks

`<c-app.header>` has a default slot and three named ones:

| Slot | Position | Reached by |
| --- | --- | --- |
| `above` | Above the navbar, inside the header region | Restating `<c-app.header>` in the `app.header` block |
| default | The navbar row. Left empty, the header draws `<c-app.navbar />` itself | `{% block app.navbar %}` |
| `tray` | Below the navbar, full width, inside the header region | `{% block app.header.tray %}` |
| `below` | Below the tray, same region | Restating `<c-app.header>` in the `app.header` block |

`<c-app.navbar>` has four slots. `start`, `center` and `end` are fed by the
`app.navbar.start`, `app.navbar.center` and `app.navbar.end` blocks, and `breadcrumbs` by
the `app.breadcrumbs` block.

So `app.header.tray` feeds the `tray` slot specifically, not `below`. The two
render in the same region and differ only in order. To reach `above` or
`below`, override `app.header` and write the component out with the slots you
want. Restating `app.header` replaces the whole block, including the layout's
header area, so write `<c-layout.header>` around the header yourself, and carry
the navbar and tray blocks along with it or anything a page put in them stops
being reachable:

```html
{% block app.header %}
  <c-layout.header class="mvp-header {{ mvp_config.layout.navbar.class }}">
    <c-app.header :page="page">
      {% block app.navbar %}
        <c-app.navbar :page="page">
          <c-slot name="start">{% block app.navbar.start %}{% endblock app.navbar.start %}</c-slot>
          <c-slot name="breadcrumbs">{% block app.breadcrumbs %}{% endblock app.breadcrumbs %}</c-slot>
          <c-slot name="center">{% block app.navbar.center %}{% endblock app.navbar.center %}</c-slot>
          <c-slot name="end">{% block app.navbar.end %}{% endblock app.navbar.end %}</c-slot>
        </c-app.navbar>
      {% endblock app.navbar %}
      <c-slot name="tray">
        {% block app.header.tray %}{% endblock app.header.tray %}
      </c-slot>
    </c-app.header>
  </c-layout.header>
{% endblock app.header %}
```

Without `<c-layout.header>` the header is drawn outside the layout: it no longer stays in place
as the layout code says, and `--mvp-header-height` reads 0. Keep the `mvp-header` class on it
too, since the header's height script and the shell's styles find the header by it.
