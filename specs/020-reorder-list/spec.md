# FS-020: Reorder list

**Serves**: G2 (A component library covering what a data-centric web application needs, with small attribute APIs and deliberately limited variation), G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand), G14 (Every asset the shipped components and shell need is shipped and versioned with the package, never fetched from a third party at page load. The icon set is the exception: it stays replaceable, so a project chooses where it comes from)

A reorderable list lets a person put items in their own order: by dragging a handle, by pressing a row's up or down button, or with the arrow keys on the handle. `<c-mvp.reorder>` and `<c-mvp.reorder.row>` draw the list. The order is either kept on the page, sent with the surrounding form, or posted to an address on every change. `mvp.ordering.save_order` writes a received order to a model's position field, refusing any order that does not cover exactly the records the developer allows. A list can be reorderable at all times or only in a mode the person starts.

A row set built with Django's `can_order` (FS-004) uses the same controls, and the list announces the start and end of reordering so other behaviour on its rows, such as row actions (FS-019), can pause.

## User stories

### US-1 — A developer makes a list reorderable — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer draws the list with `<c-mvp.reorder>` and one `<c-mvp.reorder.row value=... label=...>` per item. They choose where the order goes: nowhere, the surrounding form (`form`), or an address (`url`). In the view that receives it, they call `save_order(queryset, ids)` with the queryset of records the current user may reorder. They can leave out the up and down buttons, make reordering available only on request, and listen for the list's start and end events.

**Acceptance scenarios**

1. **Given** a list with `form` and `name="order"` inside a form, **When** the form is submitted, **Then** `request.POST.getlist("order")` holds every row's `value` in the order the rows sit.
2. **Given** a list with `url` and an `id`, **When** the person moves a row, **Then** the order is posted with the page's CSRF token under `name`, and the answer, the list drawn again with the same `id`, replaces the list. A move that leaves the order as it was posts nothing.
3. **Given** a list with neither `form` nor `url`, **When** rows are moved, **Then** nothing is sent.
4. **Given** `save_order(queryset, ids)`, **When** the ids name exactly the queryset's records, **Then** the records' `position` becomes `0, 1, 2, ...` in that order, in one transaction, and records outside the queryset are unchanged.
5. **Given** ids that repeat a record, name one outside the queryset, leave one of the queryset out, or cannot be converted by the primary key field, **When** `save_order` runs, **Then** it raises `InvalidOrder` and saves nothing.
6. **Given** `hide_buttons`, **When** the list renders, **Then** rows have handles and position numbers but no up and down buttons.
7. **Given** `mode="on-demand"` and an `id`, **When** the page loads, **Then** the list shows no handles or buttons. **When** an element with `data-mvp-reorder-start="<id>"` is clicked, **Then** they appear and the root carries `data-reordering`. An element with `data-mvp-reorder-end="<id>"`, or Escape, ends the mode.
8. **Given** a listener for `mvp:reorder-start` and `mvp:reorder-end`, **When** a drag, a button move or an on-demand mode starts and ends, **Then** both events bubble from the list's root with `detail.source` set to `drag`, `button` or `mode`. The start arrives before the rows change and the end after.
9. **Given** two lists on one page, or rows added by a script or an htmx swap, **When** they are used, **Then** each list works independently and the new rows can be moved.

### US-2 — A user reorders a list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The person drags a row by its handle, presses its up or down button, or focuses its handle and uses the arrow keys, Home and End. The other rows make room, and each move is announced. If a posted order is refused, the list goes back and says the change was not saved.

**Acceptance scenarios**

1. **Given** a mouse or a finger on a row's handle, **When** they drag, **Then** the row follows the pointer and the rows it passes make room. A drag from anywhere else on the row starts nothing, and on a touch screen scrolls the page.
2. **Given** a drag near the top or bottom of the screen, **When** the row is held there, **Then** the page scrolls while the row stays under the pointer. A device that can vibrate gives a short cue as a drag starts.
3. **Given** a drag under way, **When** the person presses Escape, **Then** the row returns to where it started, nothing is posted and nothing is announced. An open dialog around the list stays open.
4. **Given** focus on a handle, **When** the person presses the up or down arrow, Home or End, **Then** the row moves one place, to the top or to the bottom, and focus stays on its handle. A press that would move past an end does nothing.
5. **Given** an up or down button, **When** the person uses it with Enter or Space, **Then** the row swaps with its neighbour and focus stays on the button. The first row's up and the last row's down buttons carry `aria-disabled="true"` and do nothing.
6. **Given** any move, **When** it completes, **Then** a visually hidden `role="status"` region announces "Moved to position 2 of 3", and the position numbers follow the rows.
7. **Given** a list with a `url` whose post is answered with an error or cannot be sent, **When** that happens, **Then** the rows go back to the order the server last drew, and a visible message, also announced, says the change was not saved. It stays until the next move. A new move or drag drops a post still in flight.
8. **Given** a list with `form` inside a dialog, **When** the dialog closes without the form being submitted, **Then** the rows return to the order they had when the dialog opened. An on-demand mode inside a dialog ends when the dialog closes.
9. **Given** a list with one row or none, **When** it renders, **Then** it shows no handle and no buttons.
10. **Given** scripts switched off, **When** the page loads, **Then** the list shows its saved order with no handles or buttons, and a list with `form` sends no order. A row set built with `can_order` shows each row's typed `ORDER` field instead.
11. **Given** a person who prefers reduced motion, **When** rows move, **Then** they do not slide.

## Behaviour

### `<c-mvp.reorder>`

| Attribute | Default | Meaning |
|---|---|---|
| `id` | — | The list's id. Required with `url` or `mode="on-demand"`. |
| `label` | — | The list's accessible name. |
| `name` | `order` | The field name that carries the order. |
| `form` | off | Each row's hidden input is submitted by the surrounding form. The input takes its name only when the script runs. |
| `url` | — | Posted to on every change. The list must not be rendered with `only`, because the CSRF token comes from the surrounding context. |
| `hide_buttons` | off | No up and down buttons. Sets `data-mvp-reorder-hide-buttons` on the root. |
| `mode` | `always` | `always` or `on-demand`. |
| `class`, other attributes | — | Passed to the root. |

The root holds the Alpine component `mvpReorder` and an ordered list.

### `<c-mvp.reorder.row>`

| Attribute | Meaning |
|---|---|
| `value` | The item's identifier. |
| `label` | The item's name, used in the accessible names of its handle ("Drag" followed by the label) and buttons. |
| `class` | Extra classes. |

The row's content is its title. Rows carry `data-mvp-reorder-row` and, with a value, `data-mvp-reorder-value`. Buttons carry `data-mvp-reorder-up` and `data-mvp-reorder-down`, and the handle carries `data-mvp-reorder-handle`. Buttons get ids built from the list's `id` and the row's `value`, so focus returns to the button used after the list is replaced. Controls stay hidden until the script runs. The icons are `chevron-up`, `chevron-down` and `drag`, which the project's icon configuration must define.

### Row sets

`c-mvp.form.formset` wraps the rows of a formset built with `can_order` in the same `mvpReorder` component, with `mode="always"`. Each row keeps its `ORDER` value in a hidden input filled from where the row sits when the form is submitted. Without scripts, the typed `ORDER` field is shown instead.

### Events and attributes

| Name | Meaning |
|---|---|
| `mvp:reorder-start`, `mvp:reorder-end` | Dispatched on the root, bubbling. `detail.source` is `drag`, `button` or `mode`. A button that does nothing fires nothing. The server's answer replacing a list fires nothing, and an on-demand mode carries over to the list that replaces it. |
| `data-reordering` | On the root of an on-demand list while its mode is on. |
| `data-mvp-reorder-start="<id>"`, `data-mvp-reorder-end="<id>"` | Any element on the page. Clicking it starts or ends that list's mode, including a list the server has drawn again. |

### `mvp.ordering`

- `save_order(queryset, ids, *, field="position")` numbers the queryset's records `0, 1, 2, ...` in the order of `ids`, in one transaction, and returns them in that order. Each id is converted with the primary key field's `to_python`, so strings from a request are accepted. Records outside the queryset are never read or written. The queryset is the access rule.
- `InvalidOrder` is a `ValueError` raised for a repeated record, a record outside the queryset, a missing record, or an id that cannot be converted.

### Assets

The script ships in the package's bundled script (`assets/js/reorder.js`). Nothing is fetched from another site.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **An order goes to one of three places**: nowhere, the form, or an address. These cover a page that reads the rows itself, a list among other fields, and a list stored on every move.
- **The package saves an order to a position field**, through `save_order`, with the queryset as the access rule. It refuses the whole order rather than saving the valid part, so a stale page cannot scramble the list.
- **The developer chooses, per list, between always reorderable and a reorder mode.** A list in a form or a dialog is reorderable whenever it is shown. A list read most of the time can offer a mode started and ended from controls the developer places, as phone apps do for an edit mode.
- **Reordering announces its start and end on the list**, and other behaviour on its rows pauses itself, so the list does not need to know what else is on the page (docs/adr/0045-reordering-announces-its-start-and-end-on-the-list.md).
- **A refused order is undone and the person is told**, so the list never shows an order that was not saved.
- **Vertical lists, one list at a time.** Rows do not move between lists.
- **Without scripts, the saved order is shown**, and row sets fall back to Django's own `ORDER` field.
- **Up and down buttons on every row, and an announced position**, so a person who cannot drag can still reorder and hear the result.
- **Reordering a row set moves rows and writes their order** rather than renumbering forms on the server (docs/adr/0044-reordering-a-row-set-moves-rows-and-writes-order.md).

## Out of scope

- Horizontal lists, grids and dragging rows between lists.
- Nested lists.

## Code

- `mvp/templates/cotton/mvp/reorder/` (`index.html`, `row.html`, `moves.html`)
- `mvp/templates/cotton/mvp/form/formset/` (`can_order` rows)
- `mvp/ordering.py` (`save_order`, `InvalidOrder`)
- `assets/js/reorder.js`
- Docs: `docs/reorder.md`, `docs/formsets.md` (Let people reorder the rows)
