# ADR 0052 — Every page title is drawn in one layout

**Status:** accepted

**Date:** 2026-12-22

**Supersedes:** [0037 — Page title layouts are named Cotton components](0037-page-title-layouts-are-named-cotton-components.md)

## Decision

Every page title is drawn by `<c-mvp.page.title>` in one arrangement: the eyebrow on top, the
heading with the info trigger beside it and the page's actions at the end of its row at every
width, and the lead across the full width below. Nothing chooses another arrangement: there is
no view attribute, getter, page type or setting for it, and the component takes no `layout`.

The title's arguments are unchanged from ADR 0037. The view sets each one with its own attribute
and `get_page_*()` method, `get_page_title_args()` gathers them into `page.title_args`, and every
page template fills the component from one block per argument (`page.eyebrow`, `page.heading`,
`page.lead`, `page.info`, `page.actions`) inside `page.title`. The component gives every
attribute an empty default, because Cotton reads an attribute that has no default from the
caller's context when the call has no `only`.

A project that wants its titles drawn differently overrides a template: the `page.title` block
for one page, or `templates/cotton/mvp/page/title/index.html` for every page. A project that
still sets `MVP_CONFIG["page_title"]["layout"]` gets an `MVPDeprecationWarning` naming that
template, and the key is dropped.

## Why

The four layouts ADR 0037 shipped (`default`, `inline`, `centred` and `compact`) differed very
little: where the actions sat, and whether the lead ran the full width. That difference carried a
view attribute, a getter, a page type on every view, a setting, a lookup with its own error, a
start-up check, a template filter and four components kept in step with each other. Overriding a
template is already how a project changes any other part of a page, and it reaches every
arrangement the named layouts could, so the title needs no mechanism of its own.

The arrangement kept is the one list pages drew. It keeps the actions on the heading's row on a
phone as well as on a wide screen, where the old default moved them under the lead.

Blocks per argument stay, for the reason ADR 0037 gave: a template can replace one part of the
title without copying the rest.

## Revisit if

Projects keep overriding the title template to reach the same arrangement. A second arrangement
that many projects want would earn a place in the package.
