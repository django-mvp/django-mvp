# Prototype: a collapsible sidebar group that links to its own page

Issue: https://github.com/django-mvp/django-mvp/issues/803 (the request). Branch: `prototype-sidebar-group-links`. Never merged; it is the reference for the real build.

## The idea

A `MenuCollapse` with a `view_name` or `url` draws its heading as a link, with a separate toggle that shows or hides the pages under it. Taken from sphinx-daisyui's sidebar, with one change: **the toggle sits inside the highlighted row**, not beside it. When the group's own page is open, the link and the chevron share one highlight.

## What was built

- `mvp/templates/menus/sidebar/parent.html`: a linked `MenuCollapse` is an `li.mvp-nav-branch` holding one row (`.mvp-nav-branch-row`, which carries daisyUI's hover and `menu-active` colours) with the link and a `<button>` inside it, then the child list (`ul.menu-dropdown`, daisyUI's own show/hide class). A `MenuCollapse` with no link keeps the `<details>` markup unchanged.
- The toggle: `aria-expanded`, `aria-controls`, labelled "Show the pages in <label>". It draws daisyUI's own disclosure caret, so linked and unlinked groups look the same. Hover tints a small tile inside the row, only on devices that hover.
- `assets/js/nav_branch.js`: one document-level click listener toggles `aria-expanded`, `.is-open` and `menu-dropdown-show`.
- `mvp/renderers.py`: `SidebarRenderer` adds `current`, true only when the group's own page is open. flex_menu's `selected` is also true for any child page.
- State on load: the group is open when its own page or any page under it is current. The row is highlighted only on its own page.
- Pressing the toggle leaves the row in its hover colour. daisyUI paints a pressed row in the active colour, and pressing the toggle presses its row, so the whole entry flashed black. Only the link flashes now.
- Icon rail (`mvp/tailwind/base.css`, rail block): the link stays as the icon and opens the group's page. The toggle is hidden, and hovering or focusing the row shows the same fly-out the `<details>` groups use.
- Demo: Layout and Components link to their own pages. Their "App" and "Overview" children are gone, because the heading now does that job. Error Pages stays unlinked, to show the old behaviour beside the new. The demo sidebar collapses to the icon rail on this branch, so the rail can be checked.

## Screens (port 8002)

- `/components/`: Components highlighted with its chevron inside the highlight, group open. Desktop and phone (open the drawer from the dock's Menu).
- `/components/text/`: a child page. The group is open and the row is not highlighted.
- `/`: Layout and Components closed. Their toggles open the groups without leaving the page.
- Desktop: collapse the sidebar to the rail, then hover Components or Layout for the fly-out.

## Fixed here that is also broken on main

- On the icon rail, a group's fly-out closed as the pointer crossed the sidebar's resize handle on its way to it. The panel is a stacking context at z-index 20 and the handle sits at 21, so the fly-out was drawn under the handle. While a fly-out shows, the panel is now lifted to 22. This affects the `<details>` groups on main too.

## Faked or skipped

- **flex_menu refuses an item with both a link and children.** `MenuCollapse.__init__` sets the link after flex_menu's check. The real build lifts that rule in django-flex-menus (a release, then the lower bound here).
- No tests, docs or changelog.
- With JavaScript off, a closed linked group cannot be opened. Its link still works.
- An open/close change does not animate. The `<details>` groups animate their height.
- `demo/settings.py` sets `collapse: "icons"` for the prototype only.

## The look (files to port)

- `mvp/templates/menus/sidebar/parent.html`
- `mvp/tailwind/base.css`: the `.mvp-nav-branch*` rules at the end, and the rail selectors that now also name `.mvp-nav-branch`
- `assets/js/nav_branch.js`, wired in `assets/js/index.js`
- `mvp/renderers.py` (`current`)

## Decisions

- 2026-12-09, Sam: the toggle belongs inside the highlighted area, not outside it as in sphinx-daisyui.
- 2026-12-09, Sam: hovering the chevron may highlight the whole row, but pressing it must not turn the row the active colour.
- 2026-12-09, Sam: a rail fly-out has to stay open while the pointer moves onto it.
