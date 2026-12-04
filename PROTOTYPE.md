# Prototype: nav picker

A search box over a list of links, like GitHub's repository switcher and its
"Top repositories" list. It has no frame of its own: a developer puts it in a
dropdown, a card, a sidebar or a dialog. It's an Alpine component, so it needs
JavaScript.

Branch `prototype-nav-picker`. This branch is a reference and is never merged.
Its documentation page is `/components/nav-picker/` on the demo project.

## The features

1. **A searchable list of links** (`<c-nav-picker :items="…">`). Items are
   dicts written into the page. Typing narrows the list (every word must appear
   in the fields named by `search`), the arrow keys move, Enter follows the
   link and Ctrl or Cmd with Enter opens it in a new tab. Every row is a real
   link. The current page is ticked (from `current`, the request path or an
   item's `current` field) and always shows. Options: `show` with a Show more
   button, `group` headings, a description line, an avatar or initials,
   `empty`, `placeholder`, `name` and a footer slot. Escape clears the search
   and, once it is empty, closes the dropdown or dialog around the picker.
   Opening that dropdown or dialog puts the search in focus.
   Screens: the "In a dropdown", "In a sidebar" and "In a card" sections.
2. **Search any endpoint** (`url`, `results`). The picker asks `url?q=words` as
   the person types and reads the list from the JSON answer (`results` names
   where it sits, empty when the answer is the list). Without items it lists
   what the endpoint answers to an empty search.
   Screen: the "In a dialog" section. Depends on 1.
3. **Rows drawn by the developer** (the default slot). The slot is an Alpine
   template, read with `item` in scope, and `mark(text)` puts the typed words
   in bold. `href` and `label` name the item's link and name fields.
   Screen: the "In a dialog" section. Depends on 1.

Build order: 1, then 2 and 3 in either order.

Resolve work: none.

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
| The `.mvp-nav-picker` rules at the end of `mvp/tailwind/base.css` | same place | 1 |
| `demo/templates/demo/components/nav-picker.html`, `demo/nav_picker.py` | same paths | all |

Screens for the parity check, at 1280 and 390 wide, on `/components/nav-picker/`:

- the dropdown open, and with "atlas" typed
- the sidebar as it loads, after Show more, and with `?project=geo-lab/drill-logs`
- the card as it loads and with "microscope" typed
- the dialog open, and with "rift" typed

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

## Decided on my own

- Items are passed as data (`:items`), not written as child components, so one
  row template draws both the page's items and the endpoint's.
- The endpoint is asked `?q=` and may answer a list or an object holding one.
- Before anything is typed, only the current page is marked. Once the person
  types, the best match is marked and Enter opens it.
- Matches whose name (after the last "/") starts with the first word come
  first.
- Before leaving the page the picker sends the cancellable
  `mvp-nav-picker-go` event, so a page can go there through htmx.
- The tick column only appears when some row is the current page.

## Faked or skipped

- No tests (feature 1 has to add them).
- Not checked with a screen reader.
- Strings are English only and not marked for translation.
- The endpoint is asked once per pause in typing. There's no paging past the
  first answer.
