# FS-018: Sheet

**Serves**: G2 (A component library covering what a data-centric web application needs, with small attribute APIs and deliberately limited variation), G5 (A polished, modern look and feel out of the box), G14 (Every asset the shipped components and shell need is shipped and versioned with the package, never fetched from a third party at page load. The icon set is the exception: it stays replaceable, so a project chooses where it comes from)

A sheet is a modal dialog that rises from the foot of a phone's screen and is centred from the `sm` breakpoint (640 px) up. It holds a menu of actions, a short form or a few steps. Closing it by Escape, a tap outside, a drag down or the close button changes nothing. On a phone it has two heights, resting and full, and a person drags it between them by its grab bar or its head. A sheet is three components, `c-bottom-sheet`, `c-bottom-sheet.view` and `c-bottom-sheet.trigger`, plus a window event, `mvp-sheet-open`, that any element can dispatch to open one. A sheet's menu of actions is daisy-cotton's `c-menu`.

Row actions (FS-019) use a sheet to offer a list row's menu on a touch screen.

## User stories

### US-1 — A developer puts actions, a form or steps in a sheet — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer draws a `c-bottom-sheet` with an `id` and a `title`, and fills its body with a `c-menu`, a short form or several `c-bottom-sheet.view` steps. They open it from a `c-bottom-sheet.trigger` whose `for` names the sheet, or by dispatching `mvp-sheet-open` from any element. They can open it at full height, fix it at its resting height, or make the centred dialog wide.

**Acceptance scenarios**

1. **Given** a sheet and a trigger with `for` set to its id and an `href`, **When** scripts run and the trigger is clicked, **Then** the sheet opens. **When** scripts do not run, or the sheet is not on the page, **Then** the trigger is followed as a link.
2. **Given** a trigger with no `href`, **When** scripts do not run, **Then** it does nothing.
3. **Given** a trigger with nothing between its tags, **When** it renders, **Then** it is an icon-only button (icon `more` by default) whose accessible name is "More for" followed by its `label`.
4. **Given** a click with Ctrl, Cmd or Shift held, or with a button other than the primary one, **When** it lands on a trigger with an `href`, **Then** the browser handles it, so the link can open in a new tab.
5. **Given** a sheet with views `menu` and `confirm`, **When** it opens, **Then** only `menu` shows. **When** an element inside calls `show('confirm')`, **Then** only `confirm` shows. **When** the sheet closes and opens again, **Then** it starts at `menu`.
6. **Given** a trigger with `view="confirm"`, or `mvp-sheet-open` dispatched with `{id, view: "confirm"}`, **When** the sheet opens, **Then** it opens at `confirm`. A view name the sheet does not have opens its first view.
7. **Given** a trigger inside sheet A that opens sheet B, **When** it is used, **Then** A closes and B opens. **When** B closes, **Then** focus goes to the element named in the trigger's `returns`, or else to the element that opened A.
8. **Given** an htmx answer that swaps `#{id}-title` and `#{id}-lead` out of band, **When** it arrives, **Then** the head shows the new title and line. The line is hidden while it is empty.
9. **Given** a sheet inside a form, **When** it is closed by any means, **Then** the form is not submitted.

### US-2 — A user opens a sheet and works in it, on any screen — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The person opens a sheet from a trigger. On a phone it rises from the foot of the screen, and on a wider screen it is centred. They choose an action, fill a field or step through views, and close it by Escape, by tapping outside it, or on a wide screen with the close button in its head.

**Acceptance scenarios**

1. **Given** a screen narrower than 640 px, **When** a sheet opens, **Then** it rises from the foot of the screen with a grab bar above its head. **Given** 640 px or wider, **Then** it is centred, with no grab bar and a close button named "Close" at the right of its head.
2. **Given** one sheet open, **When** another is opened, **Then** the first closes, so only one is ever showing.
3. **Given** an open sheet, **When** the person presses Escape or taps outside it, **Then** it closes without changing anything and focus returns to the element that opened it.
4. **Given** an open sheet, **When** focus moves, **Then** it stays inside the sheet, and the page behind does not scroll.
5. **Given** a body taller than the sheet, **When** the person scrolls, **Then** the body scrolls under a pinned head.
6. **Given** a field focused in a sheet on a phone, **When** the on-screen keyboard opens, **Then** the sheet lifts clear of it.
7. **Given** a person who prefers reduced motion, **When** a sheet opens, closes or settles, **Then** it does so without sliding.
8. **Given** a sheet, **When** assistive technology reads it, **Then** it is a dialog named by its title and described by its `description` slot when given.

### US-3 — A user on a phone drags a sheet taller, or down to close it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

On a phone the person drags the grab bar or the head up to make the sheet taller, or down to make it shorter and then close it. A flick moves it one step in the flick's direction. Tapping the grab bar switches between the two heights.

**Acceptance scenarios**

1. **Given** a sheet at its resting height, **When** the person drags the grab bar or the head up and releases, **Then** it settles at the nearest of full, resting and closed, measured on its top edge.
2. **Given** a release at 500 px/s or faster, **When** the drag ends, **Then** the sheet moves one step in the flick's direction.
3. **Given** a drag inside the body, **When** the finger moves, **Then** the body scrolls and the sheet does not move.
4. **Given** a sheet that is not `fixed`, **When** the person taps the grab bar or activates it from the keyboard, **Then** the sheet switches between its resting and full heights, and the grab bar tells assistive technology which height it is at.
5. **Given** a `fixed` sheet, **When** it is dragged up, **Then** it follows by a quarter of the distance, capped at 1.5rem, and settles back. **When** it is dragged or flicked down, **Then** it closes. Its grab bar is not a button and is hidden from assistive technology.
6. **Given** a screen 640 px or wider, **When** the person drags the sheet, **Then** it does not move.

## Behaviour

### `c-bottom-sheet`

| Prop | Meaning |
|---|---|
| `id` | Required. Unique on the page. A trigger names it in `for`. |
| `title` | Required. Shown in the head as `#{id}-title`. The dialog's accessible name. |
| `lead` | The line under the title. Always drawn as `#{id}-lead` with `data-mvp-sheet-lead`, and `hidden` while empty. |
| `icon` | Icon drawn before the title. |
| `full` | Open at full height. |
| `fixed` | Keep the resting height. |
| `wide` | The centred dialog is `sm:max-w-2xl` instead of `sm:max-w-lg`. |
| `class` | Extra classes on the dialog. |

| Slot | Meaning |
|---|---|
| default | The body. It scrolls under a pinned head. |
| `art` | Small art before the title, hidden from assistive technology. |
| `description` | Becomes `#{id}-description` and the dialog's `aria-describedby`. |
| `actions` | The foot's buttons. The foot is empty without them. A button that only closes the sheet must be `type="button"`. |

It is drawn on daisy-cotton's `c-modal` with the classes `modal-bottom sm:modal-middle mvp-sheet`, `x-data="mvpSheet"` and `data-mvp-sheet`, and is stacked by django-mvp-layout's `hbf` header, body and footer.

### `c-bottom-sheet.view`

`name` is required. Only the current view shows. The first view is current whenever the sheet opens. An element inside the sheet switches with `show(name)`.

### `c-bottom-sheet.trigger`

| Prop | Meaning |
|---|---|
| `for` | Required. The sheet's id. |
| `href` | The page offering the same actions. With it the trigger is a link, without it a button. |
| `label` | What the item is called. Added to the accessible name. |
| `view` | The view to open at. |
| `returns` | The id of the element focus returns to. |
| `icon` | The icon of the icon-only button. Default `more`. |
| `id` | The trigger's own id. |
| `class` | Extra classes. |

### `mvp-sheet-open`

A window event whose `detail` holds `id` (required), `view` and `returns`. A sheet opened by the event counts as opened by the element that had focus at that moment.

### The menu of actions

`<c-menu class="menu-lg w-full p-0">` holding `c-menu.item` rows (`text`, `icon`, `href` or a button, `type`, `class`). A destructive row comes last, with `class="text-error"`.

### Heights and gestures (phone only, constants in `assets/js/sheet.js`)

| Value | Setting |
|---|---|
| Resting height | The content's height, up to half the screen. |
| Full height | The screen less 2.5rem plus the top safe area. |
| Flick | 500 px/s or faster (`FLICK_VELOCITY`). |
| Closing | A drag past the resting height by more than a quarter of it counts as nearer closed (`CLOSE_FRACTION`). |
| Fixed follow | A quarter of the drag, capped at 1.5rem. |
| Settle | 250 ms ease-out. None under reduced motion. |
| Breakpoint | `(min-width: 40rem)`. |
| Keyboard offset | `--mvp-sheet-keyboard`, read from `visualViewport`. |

Drags start only on `[data-mvp-sheet-grab]` and `[data-mvp-sheet-head]`. The script and styles ship in the package's bundled script and stylesheet. No gesture library is used.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **One width for every sheet**: it changes form at daisyUI's `sm` breakpoint, so every sheet on a page changes at the same width.
- **Two heights, resting and full**, after the iOS medium and large detents and Material's half-expanded state. Every sheet that is not `fixed` can reach full height, whether or not its content already fits.
- **Drags start on the grab bar and the head only**, so a drag in the body scrolls it.
- **A release settles by position, a flick by direction**, which is how platform sheets behave.
- **The grab bar is a control**, so changing height does not depend on a gesture.
- **One sheet at a time.** A sheet opened from a sheet replaces it, and focus returns to the first opener, because the trigger inside the closed sheet can no longer take focus.
- **A trigger with an address falls back to a link**, so the sheet improves a page that already offers the same actions rather than being the only way in.
- **Every way of closing changes nothing**, so dismissing is always safe.
- **The title is required.** Without it the dialog is announced with no name.
- **The trigger, the views and the open event are the public surface.** The menu is daisy-cotton's own `c-menu` rather than a component of the package's.

## Out of scope

- Non-modal sheets, and sheets anchored to an edge other than the bottom.
- More than two heights.

## Code

- `mvp/templates/cotton/bottom_sheet/` (`index.html`, `view.html`, `trigger.html`)
- `assets/js/sheet.js`
- `mvp/tailwind/base.css` (Sheet section)
- Docs: `docs/developer/sheets.md`
