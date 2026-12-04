# 0049 — The card's and the dialog's headers and footers are toolbars

**Status:** accepted

**Date:** 2026-12-04

## Decision

`<c-toolbar>` is a plain row with two groups: whatever the caller writes goes at the start, and the
`end` slot goes at the end. It has no other props than `class`.

`<c-card.header>`, `<c-card.footer>`, `<c-modal.header>` and `<c-modal.footer>` are each a
`<c-toolbar>` that adds the class the layout needs (`mvpl-header` or `mvpl-footer`). The headers add
only what their box needs: a title and an icon, `href` on the card's header, and the sidebar toggles
a box with a `view` uses. A closable dialog's close button is the last thing in its header's end
group, so anything the caller puts there sits to its left. A closable dialog with no header keeps
the button in the box's top corner.

The shared box rows, `<c-mvp.box.header>` and `<c-mvp.box.footer>`, are removed. The headers'
`badges` slot is removed, since the default slot already draws after the title, and their
`actions` slot is renamed `end`, as the footers' already was.

## Why

The headers and footers were drawn by a pair of shared rows that carried a `kind` prop and the
differences between a card and a dialog. What a header and a footer have in common is two groups,
one at each end, so that is the one shared component, and each part keeps only what is specific to
it. One slot name, `end`, means the same thing on every row.

## Consequences

- A header's `<c-slot name="actions">` becomes `<c-slot name="end">`, and the content of
  `<c-slot name="badges">` moves into the default slot.
- The headers and footers are `<div>` elements rather than `<header>` and `<footer>`.
- A row of a project's own that should line up with a card's or a dialog's uses `<c-toolbar>`.
