# Prototype: nav picker

A search box over a list of links, like GitHub's repository switcher and its
"Top repositories" list. It has no frame of its own: a developer puts it in a
dropdown, a card, a sidebar or a dialog. It's an Alpine component, so it needs
JavaScript.

Branch `prototype-nav-picker`. This branch is a reference and is never merged.
Its documentation page is `/components/nav-picker/` on the demo project.

## The features

1. **A searchable list of links** (`<c-nav-picker :items="…">`). Items are
   dicts written into the page. The list is daisyUI's `menu`, and the default
   row is the item's label and nothing else. Typing narrows the list (every
   word must appear in the fields named by `search`), the arrow keys move,
   Enter follows the link and Ctrl or Cmd with Enter opens it in a new tab.
   Every row is a real link. Options: `show` with a Show more button, `group`
   headings (`menu-title`), `empty`, `placeholder`, `name` and a footer slot.
   Escape clears the search and, once it is empty, closes the dropdown or
   dialog around the picker. Opening that dropdown or dialog puts the search
   in focus.
   Screens: the "Default", "In a dropdown" and "In a card" sections.
2. **Search any endpoint** (`url`, `results`). The picker asks `url?q=words` as
   the person types and reads the list from the JSON answer (`results` names
   where it sits, empty when the answer is the list). Without items it lists
   what the endpoint answers to an empty search.
   Screen: the "In a modal" section. Depends on 1.
3. **Rows drawn by the developer** (the default slot). The slot is an Alpine
   template, read with `item` in scope, and `mark(text)` puts the typed words
   in bold. `href` and `label` name the item's link and name fields.
   Screens: the "In a card" and "In a modal" sections. Depends on 1.

Build order: 1, then 2 and 3 in either order.

Resolve work: two defects in main, found here, are fixed in their own pull
request (dropdown panels ignored their padding classes, and dialogs built from
parts had no space under the header and clipped a field's focus ring). This
branch carries the same change to `mvp/tailwind/base.css`.

## Shared pieces

- `assets/js/search.js` (the site search) uses the same combobox keyboard
  handling. The rebuild should consider sharing the key handling.
- `watchContainer()` in `assets/js/nav_picker.js` knows about popovers,
  dialogs, details and dropdown panels. "Focus me when my container opens" may
  be wanted by other components.

## Duplication to remove

None found.

## The look

| File | Lands in `main` at | Feature |
| --- | --- | --- |
| `mvp/templates/cotton/nav_picker/index.html` | same path | 1 (`url` with 2, the slot with 3) |
| `mvp/templatetags/mvp_nav_picker.py` | same path | 1 |
| `assets/js/nav_picker.js` | same path | 1 (`fetch` with 2, `mark` with 3) |
| `demo/templates/demo/components/nav-picker.html`, `demo/nav_picker.py` | same paths | all |

Screens for the parity check, at 1280 and 390 wide, on `/components/nav-picker/`:

- Default as it loads, and after Show more
- the dropdown open, and with "atlas" typed
- the card as it loads and with "microscope" typed
- the modal open, and with "rift" typed

No seeded data: the examples read made-up projects from `demo/nav_picker.py`.

## Data model

None. Items come from the template context or the endpoint.

## Decisions

- 2026-12-04: Sam chose a bare component with no frame of its own, which
  developers put in a dropdown, card, sidebar or dialog.
- 2026-12-04: Sam chose a custom Alpine component over Tom Select, in
  django-mvp rather than django-mvp-forms.
- 2026-12-04: Sam doesn't support pages without JavaScript. The picker draws
  nothing without it.
- 2026-12-04: Any endpoint that searches a list can feed it, and developers pass
  their own Alpine template for each row.
- 2026-12-04: No custom class names: daisyUI components and utilities only.
- 2026-12-04: No tick for the current page. The default row is minimal, since
  the shape of an endpoint's data is unknown and most developers pass their
  own row.
- 2026-12-04: The page opens with the plain picker. There's no sidebar
  example, because "put it anywhere" covers it.

## Decided on my own

- Items are passed as data (`:items`), not written as child components, so one
  row template draws both the page's items and the endpoint's.
- The endpoint is asked `?q=` and may answer a list or an object holding one.
- Matches whose label (after the last "/") starts with the first word come
  first.
- No row is marked before anything is typed. Once the person types, the first
  match is marked and Enter opens it.
- Before leaving the page the picker sends the cancellable
  `mvp-nav-picker-go` event, so a page can go there through htmx.

## Faked or skipped

- No tests (feature 1 has to add them).
- Not checked with a screen reader.
- Strings are English only and not marked for translation.
- The endpoint is asked once per pause in typing. There's no paging past the
  first answer.
