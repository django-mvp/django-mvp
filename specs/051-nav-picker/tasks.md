# Tasks — 051 Nav picker

**Branch**: `051-nav-picker` · **Plan**: [plan.md](plan.md) · **Research**: [research.md](research.md) ·
**Spec**: [spec.md](spec.md)

Every task follows Article I's test-first cycle: the tests are written and seen red, then the ported
file is put in place until they pass. A task is done when its tests pass, the tree is green and
the work is committed. Documentation for a public name lands in the story that introduces it.
Tests mirror the source tree: `tests/test_components/test_nav_picker.py`,
`tests/test_components/test_nav_picker_e2e.py` and `tests/test_demo/test_nav_picker.py`. Browser
tests are the exception Article XIV allows.

## Checklist

- [ ] T001 [US1] The demo's search address and its paging
- [ ] T002 [US1] The four components: markup, props, data attributes, translated defaults
- [ ] T003 [US1] The script, its registration and the rebuilt bundle and stylesheet
- [ ] T004 [US1] The picker asks its address, keeps its parameters, renames its parameter and keys
- [ ] T005 [US1] Parts placed apart, two pickers on a page, the demo page and its documentation
- [ ] T006 [US2] The pause, the latest search wins, clearing the box
- [ ] T007 [US2] The loading, nothing-found and failure notes, and the default row
- [ ] T008 [US3] Show more
- [ ] T009 [US4] Headings
- [ ] T010 [US5] A row the developer draws

## Order

T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010.

---

## Phase 1 — User Story 1: A developer puts a nav picker on a page (P1)

Delivers FR-001–FR-007, SC-001, SC-002, SC-005.

### Group 1

#### T001 — The demo's search address and its paging

**Files**: `demo/nav_picker.py`, `demo/urls.py`, `tests/test_demo/test_nav_picker.py`

Port `demo/nav_picker.py` and the `nav-picker-search` address, routed with the other demo addresses. Tests
through the test client: the answer holds `results` and a `next` that serves the following page,
which is what the demo's Show more needs. One test, no sweep of the filtering. Cleaning:
no leading underscore, lines of 88, no `fmt: skip`.

#### T002 — The four components

**Files**: `mvp/templates/cotton/nav_picker/index.html`, `search.html`, `menu.html`,
`show_more.html`, `tests/test_components/test_nav_picker.py`

Tests, rendering through Cotton: the root carries `x-data="mvpNavPicker"` and the five `data-`
attributes, with the defaults and with renames. The search part's input is `type="search"`, bound
with `x-model="query"`, with `placeholder` and `aria-label` equal. The menu part renders the
default row without a slot and the slot's markup in its place with one. Show more renders its
label. The picker with one part renders no list and no button. Port the four templates. Cleaning:
the default placeholder, nothing-found message, failure note, the loading note's label and the
Show more label through `{% translate %}`, the three notes in one always-rendered `role="status"` region, `{% load i18n %}`.

### Group 2

#### T003 — The script, its registration and the rebuilt assets

**Files**: `assets/js/nav_picker.js`, `assets/js/index.js`, `mvp/static/js/django-mvp.js`,
`mvp/static/css/django-mvp.css`, `tests/test_components/test_nav_picker_e2e.py`

First test (browser): a picker served by a test URLconf (`urlconf_of`, rendered inside `mvp/base.html`)
lists the links a stubbed answer holds, which shows the bundle registers the component. FR-006 rests
on the suite's network guard, which fails a test that reaches another site. Port the script and the
registration. Rebuild the bundle with `npm run build:js:prod` and the stylesheet with
`invoke build-stylesheet`. Cleaning: named constants, 88 columns, no leading underscore.

#### T004 — The address, parameters, renames

**Files**: `tests/test_components/test_nav_picker_e2e.py`

Tests (browser, stubbed answers, `page.route` set before `page.goto`): the address is asked once on load with no `q`, a fixed `page_size`
in the address is sent with every search, a renamed parameter carries the words and `q` is absent,
renamed keys list the links and Show more later fetches from the renamed key. Fix the script where
a test shows it wrong.

### Group 3

#### T005 — Parts apart, two pickers, the demo page, the documentation

**Files**: `demo/templates/demo/components/nav-picker.html`, `demo/views.py`,
`demo/component_docs.py`, `tests/test_components/test_nav_picker_e2e.py`,
`tests/test_demo/test_nav_picker.py`, `docs/components.md`, `CONTEXT.md`, `CHANGELOG.md`

Tests: with the search in a card header's `end` slot and Show more in its footer, typing narrows
the list the middle part draws and the footer's button loads the same search's next page (browser).
Two pickers on a page with different stubbed addresses: typing in one changes nothing in the
other (browser). The demo page `/components/nav-picker/` answers 200 (test client). Port the demo page and
wiring. Write the documentation: the "Nav picker" section of `docs/components.md` (the four
components, their props, the shape of the answer, one worked example, the card arrangement),
`CONTEXT.md` and `CHANGELOG.md`.

## Phase 2 — User Story 2: A user finds a link by typing (P1)

Delivers FR-008–FR-012, SC-003, SC-004.

### Group 1

#### T006 — The pause, the latest search wins, clearing the box

**Files**: `tests/test_components/test_nav_picker_e2e.py`, `assets/js/nav_picker.js` (only where a
test shows it wrong), rebuilt bundle

Tests (browser, stubbed answers): several characters typed in a burst send one request holding the
words as they stand at the pause. A search whose answer is held while a later one answers first
leaves the later list, and releasing the earlier answer changes nothing. Clearing the box asks again
with no `q` and shows the plain list.

#### T007 — The notes and the default row

**Files**: `tests/test_components/test_nav_picker_e2e.py`, `assets/js/nav_picker.js` and
`mvp/templates/cotton/nav_picker/menu.html` (only where a test shows them wrong), rebuilt bundle

Tests (browser): while an answer is held the loading note is visible and it goes on arrival. An
answer with no links shows the nothing-found message, and so does one with no `results` key. An
error status, a network failure and an answer that is not JSON each show the failure note and keep
the links already listed, and the note goes when the next request starts. The default row is a
link to `url` reading `label`, reached with Tab and followed with Enter.

## Phase 3 — User Story 3: A user loads more links with Show more (P2)

Delivers FR-013, FR-014.

### Group 1

#### T008 — Show more

**Files**: `tests/test_components/test_nav_picker_e2e.py`, `assets/js/nav_picker.js` (only where a
test shows it wrong), rebuilt bundle, `docs/components.md`

Tests (browser): the button is offered when the answer names a next page and not when it names
none, absolute and relative next addresses both work, pressing it appends the next page's links
after the listed ones in order, the button is hidden while a request waits, a new search starts
from its first page, a failed next page shows the failure note and keeps the list, Show more is
not offered after a new search fails, and a Show more answer held while a new search answers is
dropped when released. The script clears the next page's address when a search that is not Show
more fails (D11). A review check, not a test: the documentation describes `next`.

## Phase 4 — User Story 4: A developer lists the links under headings (P3)

Delivers FR-015.

### Group 1

#### T009 — Headings

**Files**: `tests/test_components/test_nav_picker_e2e.py`, `assets/js/nav_picker.js` (only where a
test shows it wrong), rebuilt bundle, `docs/components.md`

Tests (browser): values B, A, B give headings B then A with both B links under B. A later page's
link with a value already headed joins that heading and a new value is headed after the existing
ones. A link with no value at the path is listed under no heading, in the order its first link
appeared. A picker with no `group` draws no headings. The documentation describes `group`.

## Phase 5 — User Story 5: A developer draws each row (P2)

Delivers FR-016.

### Group 1

#### T010 — A row the developer draws

**Files**: `tests/test_components/test_nav_picker.py`, `tests/test_components/test_nav_picker_e2e.py`,
`mvp/templates/cotton/nav_picker/menu.html` (only where a test shows it wrong), `docs/components.md`

Tests: a row template in the menu's slot is drawn once per result with its own values and the
default row is absent, including under headings and for links Show more added (browser). The
documentation describes the row template and `item`.
