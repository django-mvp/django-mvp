# Prototype: nav picker

A search box over links that a server finds, like GitHub's repository
switcher. It has no frame of its own: a developer puts it in a dropdown, a
card, a sidebar or a dialog. It's an Alpine component, so it needs
JavaScript.

Branch `prototype-nav-picker`. This branch is a reference and is never merged.
Its documentation page is `/components/nav-picker/` on the demo project.

## The features

1. **A search box over a server's links** (`<c-nav-picker url="…">`). The
   picker asks `url?q=words` as the person types, after a pause, and once with
   no words when the page loads. The answer is a paginated list in Django REST
   framework's shape: the links under `results` and the next page's address
   under `next`, both renamable. An answer that arrives after a later search
   has started is dropped. Fixed parameters such as a page size go in `url`.
   `param` renames `q`. The list is daisyUI's `menu`. The default row is
   the item's label linked to `item.url`, cut short with an ellipsis. A row
   the developer draws keeps itself inside the list. Loading, failure and nothing
   found each show a note.

   The picker is built from parts. `<c-nav-picker>` holds the Alpine
   component and its settings, and its parts work anywhere inside it:
   `<c-nav-picker.search>` (`placeholder`), `<c-nav-picker.menu>` (`empty`,
   and the row in its slot) and `<c-nav-picker.show-more>` (`text`). The
   picker draws only the parts put inside it. Wrapping a
   card lets the parts sit in the card's own slots.
   Screens: the "Default", "In a dropdown" and "In a card" sections.
2. **Show more** fetches the `next` address and adds its links to the list.
   Screen: the "Default" section. Depends on 1.
3. **Group headings** (`group`, a dotted path into each result). The links are
   listed under a `menu-title` heading for each value, in the order the values
   first appear, so a page fetched by Show more adds to the headings already
   there.
   Screen: the "In a card" section. Depends on 1.
4. **Rows drawn by the developer** (the default slot). The slot is an Alpine
   template for the whole row, its link included, read with `item` in scope.
   Screens: the "In a card" and "In a modal" sections. Depends on 1.

The four are built as one feature with four stories, since 2, 3 and 4 are new
ways of using the component 1 adds: one specification, one build and one pull
request, filed as https://github.com/django-mvp/django-mvp/issues/815.

## Shared pieces

None.

## Duplication to remove

None found.

## The look

| File | Lands in `main` at | Feature |
| --- | --- | --- |
| `mvp/templates/cotton/nav_picker/index.html`, `search.html`, `menu.html` | same paths | 1 (the headings with 3, the menu's slot with 4) |
| `mvp/templates/cotton/nav_picker/show_more.html` | same path | 2 |
| `assets/js/nav_picker.js` | same path | 1 (`more` with 2, `sections` with 3) |
| `demo/templates/demo/components/nav-picker.html`, `demo/nav_picker.py` | same paths | all |

Screens for the parity check, at 1280 and 390 wide, on `/components/nav-picker/`:

- Default as it loads, and after Show more
- the dropdown open
- the card as it loads, and after Show more
- the modal open, and with "rift" typed

No seeded data: the examples read made-up projects from `demo/nav_picker.py`,
served by a demo search address that pages the way Django REST framework does.

## Data model

None. Links come from the server.

## Decisions

- 2026-12-04: Sam chose a bare component with no frame of its own, which
  developers put in a dropdown, card, sidebar or dialog.
- 2026-12-04: Sam chose a custom Alpine component over Tom Select, in
  django-mvp rather than django-mvp-forms.
- 2026-12-04: Sam doesn't support pages without JavaScript. The picker draws
  nothing without it.
- 2026-12-04: No custom class names: daisyUI components and utilities only.
- 2026-12-04: The default row is minimal, since the shape of a server's data is
  unknown and most developers pass their own row. No tick for the current page.
- 2026-12-04: The page opens with the plain picker. There's no sidebar
  example, because "put it anywhere" covers it.
- 2026-12-04: The picker is driven by the server. There's no searching in the
  browser, no links written into the page and no keyboard handling of its own:
  every row is a link, reached with Tab.
- 2026-12-04: `group` takes a dotted path and the headings are drawn in the
  browser. Show more fetches the server's next page. The page size is a
  parameter the developer puts in `url`.
- 2026-12-04: The picker is a wrapper with parts (search, menu, Show more)
  that a developer arranges, such as the search at the end of a card header
  and Show more in its footer. There's no footer slot: markup outside the
  picker is the page's own.
- 2026-12-04: No default arrangement: the picker draws only the parts put
  inside it. The search box has no width of its own; the page sets one.
- 2026-12-04: The default row truncates its label. A row the developer draws
  is theirs to keep inside the list.
- 2026-12-04: Focusing the search when a dropdown or dialog opens is left to
  the host page, through its own event listeners.

- 2026-12-04: Sam approved the split: one feature with four stories, built
  from this branch with its templates, script and demo page ported as they are.

## Decided on my own

- The settings reach the script as data attributes, so there's no template
  tag.
- The headings use daisyUI's documented menu with titles (a heading and its
  own list in each item), with the nested list's indent removed by utilities.

## Faked or skipped

- No tests (feature 1 has to add them).
- Not checked with a screen reader.
- Strings are English only and not marked for translation.
