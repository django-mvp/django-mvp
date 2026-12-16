# FS-017: Nav picker

**Serves**: G2 (A component library covering what a data-centric web application needs, with small attribute APIs and deliberately limited variation), G6 (No front-end build tooling required to use the package)

A nav picker is a search box over a list of links that the project's server finds. It asks an address once with no words when the page loads, and again as the person types, then lists the links that come back. A Show more button loads the next page. It is built from four components: the root `c-nav-picker` and its parts `c-nav-picker.search`, `c-nav-picker.menu` and `c-nav-picker.show-more`. The parts work anywhere inside the root, mixed with other markup, so one picker can sit in a dropdown, a card, a sidebar or a dialog.

The server answers JSON in the shape Django REST framework gives a paginated list. The picker is a component for finding one link among many. It is separate from site search (FS-016), which searches every kind of thing a site holds.

## User stories

### US-1 — A developer puts a nav picker on a page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer writes a view that answers `url?q=words` with JSON, places `c-nav-picker` with its `url`, and arranges the parts inside it. They can rename the query parameter and the answer's keys, list the links under headings with `group`, and draw each row themselves with an Alpine template inside `c-nav-picker.menu`.

**Acceptance scenarios**

1. **Given** `<c-nav-picker url="/api/projects/?page_size=5">` holding the three parts, **When** the page loads, **Then** the picker asks `/api/projects/?page_size=5`, with no search parameter, and lists the answer's links.
2. **Given** `param="term"`, `results="items"` and `next="following"`, **When** the picker asks and reads, **Then** it sends the words under `term` and reads the links from `items` and the next page from `following`.
3. **Given** the parts placed in a card's header, body and footer slots inside one picker, **When** it renders, **Then** each part works where it is, and the picker adds no markup of its own around them.
4. **Given** `group="owner.name"`, **When** results arrive, **Then** links are listed under a heading for each value at that path, in the order the values first appear, with the server's order kept within each heading. Links from a later page join the headings already shown, and a link with no value at the path is listed under no heading.
5. **Given** an Alpine template inside `c-nav-picker.menu`, **When** the picker lists links, **Then** the template is drawn once for each result, with `item` set to that result, in place of the default row, under headings when grouped and for links Show more adds.
6. **Given** two pickers on one page, **When** a person uses either, **Then** each asks its own address and keeps its own list.

### US-2 — A user finds a link by typing — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The person types into the picker's search box. After a short pause the list shows the links that match. They follow one with Tab and Enter, or with a click, and press Show more to load more links.

**Acceptance scenarios**

1. **Given** a person typing, **When** they pause for 200 ms, **Then** the picker asks the address with the words as they stand, and the list is replaced by the first page of the new answer.
2. **Given** an earlier search whose answer arrives after a later one, **When** it arrives, **Then** it changes nothing.
3. **Given** a request waiting, **When** the list renders, **Then** it shows a loading note. **Given** an error status or no connection, **Then** it shows a failure note and keeps the links already listed. **Given** an answer with no links, **Then** it shows the `empty` message ("Nothing matches" by default). Each note is announced from a status region that is always in the page.
4. **Given** an answer that names a next page, **When** no request is waiting, **Then** Show more is offered. Pressing it adds the next page's links after those already listed. **Given** the last page, or a request waiting, or a failed new search, **Then** Show more is hidden.
5. **Given** a default row, **When** it renders, **Then** it is a link to the result's `url` reading its `label`, cut short with an ellipsis within the list's width.
6. **Given** a listed link, **When** the person tabs to it and presses Enter, **Then** it is followed as an ordinary link. The picker adds no keyboard handling of its own.

## Behaviour

### Components

| Component | Props (default) | Notes |
|---|---|---|
| `c-nav-picker` | `url` (required), `param` (`q`), `results` (`results`), `next` (`next`), `group`, `class` | One `div` holding the Alpine component `mvpNavPicker`. Settings ride on `data-*` attributes. Extra attributes are passed through. |
| `c-nav-picker.search` | `placeholder` ("Search", also the box's accessible name), `class` | The search box. |
| `c-nav-picker.menu` | `empty` ("Nothing matches"), `class` | The list of links, its headings, the loading, failure and empty notes, and the status region. Content, if given, is the row template. |
| `c-nav-picker.show-more` | `text` ("Show more"), `class` (`btn-ghost btn-xs`) | Loads the address under `next`. |

### Requests and answers

- The query goes to `url` with `param=<words>` added, or with no search parameter while the box is empty. Every parameter already in `url` is kept.
- The answer is JSON. `results` is an array of objects, each with at least `url` and `label`. `next` is the next page's address or `null`.
- Typing is debounced by 200 ms (`DEBOUNCE_MS` in `assets/js/nav_picker.js`). A new search starts from its first page. A late answer for an older search is dropped.
- `group` is a dotted path into each result. Headings appear in the order of first appearance, and links keep the server's order within them.

### Row template

The template inside `c-nav-picker.menu` reads one result through `item`, so every field the server sends is available. It draws the whole row, its link included. A custom row keeps itself inside the list, for example with `truncate`.

### Assets

The script ships in the package's bundled script (`assets/js/nav_picker.js`). Nothing is fetched from another site.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The server is asked once on load and after each pause in typing**, so the list is never empty before the person types and the server is not asked on every keystroke.
- **The answer is the DRF paginated shape**, with renamable keys, so an existing DRF list endpoint works unchanged and others adapt with three attributes.
- **Late answers are dropped**, so the list always matches the words in the box.
- **A failed new search offers no Show more**, since the next page belongs to the previous search.
- **The picker adds no keyboard handling or focus management.** Its rows are ordinary links, reached with Tab and followed with Enter.
- **The parts work anywhere inside the root**, so the picker fits any container without a layout of its own.

## Out of scope

- Keyboard navigation of the list with arrow keys.
- Searching in the browser over a list given in the markup: the server always finds the links.

## Code

- `mvp/templates/cotton/nav_picker/` (`index.html`, `search.html`, `menu.html`, `show_more.html`)
- `assets/js/nav_picker.js`
- `demo/nav_picker.py` (the demo's search view)
- Docs: `docs/components.md` (Nav picker)
