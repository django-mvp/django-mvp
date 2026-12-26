# FS-019: Row actions

**Serves**: G2 (A component library covering what a data-centric web application needs, with small attribute APIs and deliberately limited variation), G5 (A polished, modern look and feel out of the box)

A list row can offer its actions once and have them reached the way the device suits. The developer writes each action one time, as a `c-mvp.list.row.action` in the `actions` slot of a `c-mvp.list.row`. The server draws the actions once, as the row's menu. With a mouse, that menu opens as a dropdown from a "more" control at the row's end. On a touch screen it opens in the row's sheet (FS-018). On a touch screen or a trackpad, the row also swipes towards the start of the line to reveal buttons built from the same menu items. A long swipe runs the row's main action. A row with no actions is a plain `c-list.row`.

The rows pause their swiping while a list built with `c-mvp.reorder` (FS-020) is being reordered.

## User stories

### US-1 — A developer gives a list row its actions — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer writes a `c-mvp.list.row` with an `id` and a `label`, and lists its actions in the `actions` slot. Each action is a link with an `href` or a button carrying `hx-*` or `form` attributes. They can mark one action `main`, mark destructive ones `danger`, and mark an action that removes the row `leaves`. Script code can switch swiping off for one list.

**Acceptance scenarios**

1. **Given** a row with two actions, **When** it renders, **Then** its content is drawn with a "more" control at its end, the menu is drawn once, and each action's `id`, `form` and `hx-*` attributes appear exactly once on the page.
2. **Given** a row with no actions, **When** it renders, **Then** it is a plain `c-list.row` with no control, no sheet and no swipe.
3. **Given** a row whose actions carry two `main` actions, or a row with actions and an empty `id`, **When** it renders, **Then** `ImproperlyConfigured` is raised naming the row's `id`.
4. **Given** an action with `leaves` that sends an htmx request, **When** the person presses it, **Then** the row folds away at once. **When** the request fails or times out, **Then** the row unfolds and is shown again. **When** the person declines its `hx-confirm` question, **Then** the row is not folded.
5. **Given** `mvpRows.off(list)`, **When** a person swipes a row in that list, **Then** it does not move and an open row in it shuts, while each row's menu still offers every action. `mvpRows.on(list)` lets the rows swipe again, and `mvpRows.shut()` shuts the open row.
6. **Given** a row added to the page by an htmx swap, **When** it enters the page, **Then** it swipes and opens its menu with no further work.
7. **Given** a list that dispatches `mvp:reorder-start` on an element holding rows, **When** it does, **Then** an open row in it shuts, a swipe under way is let go, and its rows stop swiping until `mvp:reorder-end`.

### US-2 — A user acts on a list row by swiping it or from its menu — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

On a touch screen the person swipes a row towards the start of the line to reveal its action buttons, presses one, or swipes far to run the main action. With a mouse or the keyboard, they open the row's "more" menu and choose an action.

**Acceptance scenarios**

1. **Given** a touch screen, **When** the person swipes a row towards the start of the line (left on a left-to-right page, right on a right-to-left page), **Then** the row moves and reveals buttons built from its menu's items. A swipe the other way moves a few pixels and settles back.
2. **Given** a swipe released past half the width of the buttons, or a quick flick, **When** it ends, **Then** the row stays open. A shorter swipe shuts it.
3. **Given** a row with a `main` action, **When** a swipe passes 60% of the row's width, **Then** the device gives one short vibration where it can, and on release the face slides out and the main action runs as if its button had been pressed. **Given** no main action, **Then** the swipe resists past the buttons and settles open.
4. **Given** an open row, **When** the person touches elsewhere, scrolls the page, taps the open row, swipes another row or presses Escape, **Then** it shuts. Only one row is open at a time.
5. **Given** a touch that starts within 20 px of either screen edge, **When** it moves, **Then** the row does not move, so the system's back gesture works. A mostly vertical movement scrolls the page.
6. **Given** a mouse, **When** the person drags a row, **Then** it does not move. **Given** a two-finger sideways swipe on a trackpad, **Then** it moves as a finger does to show the buttons, and never runs the main action, because a trackpad has no release to cancel on and keeps sending events after the fingers lift. The swipe is not blocked, so the browser's own back and forward gesture still works over a list.
7. **Given** a primary pointer that is a mouse, **When** the person activates "more", **Then** the menu opens as a dropdown. **Given** a primary pointer that is a finger, **Then** it opens in the row's sheet, which closes once an action is chosen.
8. **Given** a shut row, **When** a keyboard user tabs through it, **Then** the swipe buttons are out of the tab order and hidden from assistive technology, and every action is reachable through "more". **Given** focus in an open row, **When** they press Escape, **Then** the row shuts and focus returns to the first control of its content.
9. **Given** the first time a browser shows a list of rows on a touch screen, **When** the first row is in view, **Then** it opens a little and shuts once. It is not nudged again in that browser.
10. **Given** a person who prefers reduced motion, **When** a row opens, shuts, folds or is nudged, **Then** it jumps instead of sliding.
11. **Given** a page whose script does not run, **When** it renders, **Then** the dropdown is shown on every device, so the menu stays reachable.

## Behaviour

### `c-mvp.list.row`

| Prop | Meaning |
|---|---|
| `id` | Names the row's sheet (`{id}-sheet`) and menu. Required when the row has actions. |
| `label` | The row's name: the sheet's title, and the control's accessible name "More for" followed by the label. |
| `lead` | The line under the sheet's title. |
| `face_class` | Classes on the face, the part that holds the content. |
| `class` | Extra classes on the row. |

Slots: default (the row's content), `actions` (the actions), `art` (small art in the head of the row's sheet only, hidden from assistive technology). It builds on `c-list.row`. The "more" control holds a `c-mvp.dropdown` for a mouse and a `c-bottom-sheet.trigger` for a touch screen. The one menu moves between the dropdown and a `c-bottom-sheet`.

### `c-mvp.list.row.action`

| Prop | Meaning |
|---|---|
| `text` | Required. The action's words. |
| `icon` | Icon before the words. |
| `href` | A link. Without it the action is a button. |
| `danger` | Destructive. |
| `main` | The action a long swipe runs. At most one per row. |
| `leaves` | Pressing it folds the row away. |
| `label` | The accessible name, when the words alone do not name the row ("Remove Quarterly report"). |
| `type` | The button's type when there is no `href`. Default `button`. |
| `class` | Extra classes. |

It is built on `c-menu.item`. Every other attribute, and `:attrs`, reaches the link or button. To replace or remove the row on success, target `closest [data-mvp-row]` with `outerHTML`.

### Template filter

`{{ actions|single_main_action:row_id }}` (in the `mvp` library) returns the actions unchanged, or raises `ImproperlyConfigured` naming the row when they carry two `main` actions or when `row_id` is empty.

### Script interface (`window.mvpRows`)

| Name | Effect |
|---|---|
| `mvpRows.off(list)` | Writes `data-mvp-rows-off` on `list`. Its rows stop swiping and an open row shuts. |
| `mvpRows.on(list)` | Removes `data-mvp-rows-off`. |
| `mvpRows.shut()` | Shuts the open row. |

### Attributes

| Attribute | On | Meaning |
|---|---|---|
| `data-mvp-rows-off` | A list element | Rows inside do not swipe. May be written in markup. |
| `data-mvp-rows-paused` | An element that announced `mvp:reorder-start` | Rows inside do not swipe until `mvp:reorder-end`. Owned by the script, never written in markup. |
| `data-reordering` | An on-demand reorder list in its mode | Rows inside do not swipe. |
| `data-mvp-row` | The row | The target for swaps. |
| `data-mvp-row-action`, `data-mvp-row-main`, `data-mvp-row-leaves` | An action | Written by the action component. The swipe's buttons are built from elements carrying `data-mvp-row-action`. |

### Numbers (`assets/js/row_actions.js`)

| Constant | Value |
|---|---|
| `EDGE` | 20 px at either screen edge left to the system. |
| `FULL` | 0.6 of the row's width runs the main action. |
| Nudge | Opens at most 4.5rem, after the page has settled for 700 ms. Remembered under the `localStorage` key `mvp-row-hinted`. A browser that cannot store it is treated as having seen the nudge. |

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **A finger and a trackpad swipe, a mouse does not.** A mouse reaches the actions from the dropdown, and a mouse drag on a row would fight text selection and link dragging.
- **One direction, towards the start of the line**, as in mail and music apps on both phone platforms. A second direction would need a second set of actions per row. The direction mirrors on a right-to-left page.
- **Keyboard users reach actions through the menu.** The swipe is a touch shortcut, not a second place to find actions.
- **The primary pointer picks dropdown or sheet.**
- **At most one main action, and none is allowed.** A second `main` is a template error rather than a silent choice.
- **An action that takes the row out folds it at once, and a failure puts it back**, so the list responds immediately and never hides an action that did not happen.
- **The actions are declared once and drawn as the menu. The swipe's buttons are built from it by script**, so no copy of an action can drift from the one that runs, and a page whose script fails still has the whole menu (docs/adr/0046-a-rows-actions-are-declared-once-and-drawn-as-its-menu.md).
- **A row pauses by state on the list that announced a reorder**, never by a shared count, so two lists reordering at once do not interfere.
- **One global, `mvpRows`**, is the whole script interface.

## Out of scope

- Swiping towards the end of the line, or actions on both sides.
- Dragging rows with a mouse.

## Code

- `mvp/templates/cotton/mvp/list/row/` (`index.html`, `action.html`)
- `mvp/templatetags/mvp.py` (`single_main_action`)
- `assets/js/row_actions.js`
- `mvp/tailwind/base.css` (Row actions section)
- Docs: `docs/developer/list-rows.md`
