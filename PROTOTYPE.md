# Prototype: every toolbar filter in a toolbar dropdown

Branch `prototype-toolbar-dropdown-filters`, cut from `main` at v0.49.0. A reference for the
rebuild, never merged.

## The idea

Draw every filter in the list toolbar through django-mvp-forms' `<c-toolbar-dropdown>`, except
the search input. On `main` only a filter with a widget of the developer's own is drawn that way.

## What was built

| Filter kind | On `main` | In the prototype |
|---|---|---|
| search | inline input and Search button | unchanged |
| text (`CharFilter`) | inline input, `w-40` | dropdown holding a full-width text input |
| choice (`ChoiceFilter`, `ModelChoiceFilter`) | menu, applies on pick | dropdown holding radios, the empty choice first as "Any" |
| multichoice (`MultipleChoiceFilter`, `ModelMultipleChoiceFilter`) | menu of checkboxes, applies when focus leaves | dropdown holding checkboxes |
| toggle (`BooleanFilter`) | inline toggle, applies on change | dropdown holding a toggle; off leaves the filter unset, never "No" |
| widget of the developer's own | dropdown (since #864) | unchanged |
| sort | menu, applies on pick | unchanged: it orders the list, it is not a filter |

Every dropdown has Clear and Apply, a dot on the button while a value is set, and a sheet across
the foot of the screen on a phone. Closing the panel with a changed value applies it, as for a
developer's widget on `main`.

- `mvp/views/list.py`: `get_toolbar_field()` turns the text, choice, multichoice and toggle kinds
  into the `widget` kind through `into_panel()`, which gives the bound field the widget it is
  drawn with in the panel. `PanelToggle` is a checkbox that cleans to `True` or `None`. The toggle
  drawing is stated on the filter form's helper (`FormChoices(fields={name: Choice(drawing="toggle")})`),
  since the forms pack draws a checkbox otherwise.
- `demo/filters.py`: `ProductEveryKindFilter`, one filter of each kind.
- `demo/playgrounds.py`: the list playground's Filters setting gains "Every kind".

Screens:

- `/products/`: status, category (developer's widget) and featured, as the product list has them.
- `/playground/list/?set-filters=kinds`: text, choice, multichoice, developer's widget, toggle,
  search and sort together.

Both at 390 px and 1280 px.

## For the rebuild

- **Faked**: the widget swap mutates the filterset's form fields per request inside the view,
  and the toggle drawing is forced through a helper the view creates. The rebuild should decide
  the toolbar's drawing in one place, probably the field template passing a widget or drawing to
  the dropdown, and leave the filterset's fields alone.
- **Left in place**: the text, toggle, choice and multichoice branches of
  `cotton/mvp/page/list/filters/field.html` are unreachable on this branch. The `list_view.js`
  focus-leave handling for multichoice is now unused. The rebuild removes both.
- **Behaviour change**: a choice, a toggle and a multichoice no longer apply the moment they are
  changed; they apply on Apply or on closing the panel. FS-005 and `docs/views.md` describe the
  old behaviour.
- **Not covered**: no tests; the playground preset exists only to show every kind.
