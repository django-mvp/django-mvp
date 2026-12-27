# ADR 0035 — Behaviour lives in registered Alpine components

**Status:** accepted

## Decision

An Alpine component with real behaviour lives in its own module under `assets/js/`. It is registered with `Alpine.data()` from `assets/js/index.js` before `Alpine.start()`, and it is bundled into `mvp/static/js/django-mvp.js` by `invoke build-js`. A template passes configuration only, for example `x-data="mvpPageSide({ id: 'filters', breakpointRem: 80 })"`.

"Real behaviour" means anything beyond binding a value or toggling a flag: focus management, event listeners on `window` or `document`, media queries, `inert`, timers, or cleanup in `destroy()`.

This applies to the whole package from FS-003 on. `layout.js` and `page_side.js` follow it.

Behaviour that is not one element's own lives in a module under `assets/js/` as well, started from `assets/js/index.js`, and is bundled the same way. No page loads a script of its own, so a boosted navigation to a page never runs one a second time. There are three kinds, by what the module does with the markup:

- **A listener on `document` that looks its element up when the event fires** binds once, when the bundle loads. A body swap leaves it alone and it never needs starting again. The search shortcut, the list's filter form, the row swipe, the rail, the CSRF header for htmx requests, the theme colour and head support are of this kind.
- **A module that walks the page and binds what it finds** registers its start function with `onPage()` from `assets/js/page.js`, which runs it when the page loads and after every swap of the body. The theme controls, the header height, the playground's stored state and the search's ⌘ label are of this kind.
- **A module that upgrades elements in place and can tell one it has already upgraded** registers with `onContent()`, which runs it for each piece of new content htmx brings in, the whole body on load included, so it also covers the part of a list a filter or a sort replaces. The dropdown upgrade and the scroller fades are of this kind.

A module is never started by its own listener on `htmx:afterSettle` or `DOMContentLoaded`, and `index.js` keeps no separate list of what to run after a swap. A module that binds to elements and uses none of the three leaves them dead after the first boosted navigation.

## Why

Behaviour written inline in `x-data` is a string inside a template attribute. No linter or type checker reads it, and it is copied into the page once per use. It can't be imported by a test or shared between components, and a template override can quietly drop half of it. A registered component is ordinary JavaScript in one place, built and shipped once. The template keeps only what differs per use.

A boosted navigation replaces the body without a page load. Alpine components start and stop with their element, and document listeners need nothing, but anything that bound to elements once is left holding markup that is gone. Two helpers every module registers with replace a list to remember to extend, so a new module that is left out of it cannot stop working after the first sidebar click.

## Revisit if

The package stops bundling Alpine, or a project needs to replace one component's behaviour without rebuilding the bundle.
