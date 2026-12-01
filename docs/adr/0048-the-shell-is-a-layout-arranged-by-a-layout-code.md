# 0048 — The shell is a layout arranged by a layout code

**Status:** accepted

**Date:** 2026-12-01

## Context

The shell was a daisyUI drawer: a checkbox, a sidebar and a content area, with the header and the
footer inside the content. Everything the drawer does not do, django-mvp did on top of it. A
template tag family turned the breakpoint into classes, `LayoutConfig` resolved it, an Alpine
store mirrored the checkbox, and a script remembered the open state in local storage and applied
it after the page had painted. A page could not change where the header or the sidebar sat, and a
right-hand sidebar had no place to go. The card, the dialog and the sheet already use
django-mvp-layout, which arranges areas by a short code and owns stacking, sliding, state and
persistence.

## Decision

The shell is one django-mvp-layout layout, `mvp-app`, arranged by `layout.view`, a layout code such
as `lHh LpR lff`. A page changes it with `layout_view` and nothing else: the sidebars' breakpoint,
behavior and collapse come from `MVP_CONFIG`.

django-mvp-layout owns what the drawer and its scripts used to: stacking the areas, sliding a
sidebar in as a drawer, the open and closed state, and its persistence in a cookie the server reads,
so a page is drawn in its remembered state from the first paint. The drawer's template tags,
`LayoutConfig`, the layout store and its local storage key are removed.

django-mvp keeps what the layout does not know about: the menu, the rail's tooltips and fly-outs,
the measured header height, the responsive classes (`mvp-desktop-only`, `mvp-mobile-only`,
`mvp-dock-only`), the brand mark and the header's toolbar lists.

The sidebar's footer holds only the account button, or the log-in button for a visitor. The theme
and language controls move to the header's actions, where they are reachable whether the sidebar
is open or not. The footer stays a fixed composition, as [0023](0023-the-sidebar-footer-is-a-fixed-composition.md)
decided, with fewer parts.

`data-mvp-breakpoint` and `data-mvp-collapse` sit on a wrapper `<div class="contents">` in
`mvp/base.html`, not on the layout. The layout draws its own root and a project overrides that
block to rearrange the shell, so attributes the project's own rules depend on belong to an element
the layout cannot replace. The wrapper adds no box of its own.

## Consequences

- A project can pin or release the header, move the sidebar beside or under it, and add a right
  sidebar with a layout code and no markup.
- The `never` breakpoint, `layout.navbar.sticky`, `layout.navbar.mobile.site_name`, `c-app`,
  `c-mvp.layout.sidebar`, the `mvp-app-toggle` checkbox, `mvp.layout` and its template tags and the
  layout store are removed. Each has a replacement, listed in the changelog.
- A project's own style that selected a `.drawer` or its checkbox has to select the layout's
  sidebar, `.mvpl-sidebar`, and its state attributes.
- The sidebar's open state is no longer in local storage, so a state saved under the old key is
  ignored on the first visit after the upgrade.
