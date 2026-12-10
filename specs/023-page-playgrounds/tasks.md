# Tasks: Page playgrounds (FS-023)

Tests come first in each task. No leading-underscore names. Line length 88.

## Phase 1: Foundation

- [ ] T001 Add the `configure` and `code` icon names to the pack in `mvp/utils.py`, with the SVGs from the prototype branch. The existing icon sweep in `tests/test_utils.py` covers them.

## Phase 2: User Story 1 — A developer gives a view a Configure panel (P1)

### Group 1: Fields and forms

- [ ] T002 [US1] Tests then `mvp/playground/fields.py`: `SettingMixin`, `Choice`, `Toggle`, `Text`, `Number`, with `attribute`, `key`, `drops`, `attributes`, `context`, `values` and conversion both ways (scenarios 5 to 11).
- [ ] T003 [US1] Tests then `mvp/playground/forms.py`: `PlaygroundForm` with `sections` and grouping (unplaced fields last), `PageSettings`, `TITLE_LAYOUTS`, `PAGE_WIDTHS` built from `PageWidth` (scenarios 1, 3; FR-007, FR-009).
- [ ] T004 [US1] `mvp/playground/__init__.py` exporting the public names built so far (FR-001), and a test that each imports. `PlaygroundMixin` joins the export in T005.

### Group 2: The mixin

- [ ] T005 [US1] First the five test views (basic page, list, form, detail, delete) and their urls in `tests/test_playground/`, used by every later test. Then tests then `mvp/playground/mixin.py`, exported from `mvp/playground/__init__.py`, applying sent values in `setup()`: attribute, key with drops, preset attributes, context, `values=`, refused values ignored, a request naming an undeclared field or `template_name` leaves the view and context unchanged, emptied text and `False` overriding the getter (scenarios 4 to 11, FR-003, FR-004, FR-006).
- [ ] T006 [US1] Starting values from the view's getters with the sent values lifted off, including a getter that fails and a getter overridden by the developer; no mixin or no form leaves the page unchanged (scenarios 2 and 4, FR-002, FR-005, SC-002, SC-007).
- [ ] T007 [US1] The info switch: the view's own text starts it on, otherwise the form's declared text is shown (scenario 14, FR-008). Badges from `get_playground_badges()` (scenario 12, FR-010).
- [ ] T008 [US1] The panel's context (`playground`: sections, field items with kind, choices, buttons or menu, badge, changed flag) (scenario 13, FR-011).

### Group 3: The panel and the button

- [ ] T009 [US1] Port `panel.html` to the Cotton component `cotton/mvp/playground/index.html` and `button.html` to `trigger.html`, copied from the prototype and cleaned. Draw them from `base.html` inside `#mvp-playground-stage`, only on a playground's page. Component tests for the hooks: ids, `data-` attributes, roles, switch, button group or menu (FR-011, FR-012, scenarios 1, 2, 13).
- [ ] T010 [US1] The guide `docs/developer/playground.md` for the module so far (fields, targets, sections, badges, the warning against production use), linked from `docs/index.md`; the guide's example view and form live in `tests/test_playground/` and one test requests it and checks the panel and trigger hooks are drawn (SC-001); the `docs/icons.md` names; the README and `CHANGELOG.md` entry (FR-027, FR-013 icons).

## Phase 3: User Story 2 — A reader configures the page and watches it redraw (P2)

### Group 4: Script and styles

- [ ] T011 [US2] Port the panel script to `assets/js/playground.js`, registered in `assets/js/index.js`: htmx on inputs (250 ms for text), swap of the stage, out-of-band summary and code, focus kept, full-load fall back, Escape, outside click, close button, drag down on a phone, remembered open state, live-region announcement (FR-014 to FR-018).
- [ ] T012 [US2] Port `playground.css` to a layer in the Tailwind build under `assets/`. Rebuild `mvp/static/css/django-mvp.css` and `mvp/static/js/django-mvp.js` with the repo's build commands, and commit the built files (FR-013, SC-008).
- [ ] T013 [US2] Browser tests (the existing `_e2e` pattern) on the test views: a change per field kind redraws with the panel open and the focus kept, text redraws after a pause, Escape, outside click and close button, the page behind does not move, the redraw is announced, no request beyond the bundle. Also: a choice that switches to a template adding a script gives a full navigation to the configured address with the panel open again; at phone size a drag down on the grab bar closes it; the open panel survives a reload and a closed one stays closed (SC-003, SC-008, scenarios 6, 8, 9).

### Group 5: Session, reset and the address

- [ ] T014 [US2] Session and address (`mvp.playground:<path>` key, `set-` prefix): address replaces session, no values uses the session, the session key written only on a change and removed when there are none, repeated value last wins, reset wins, two addresses kept apart, no session support still works (scenarios 9 to 12, FR-019, FR-020, FR-022).
- [ ] T015 [US2] Reset clears the page and the kept configuration; an emptied list title draws no title text; count of changed settings and a value set back to the view's own (scenarios 2 to 5, 10, SC-006). Documentation for both in `docs/developer/playground.md`.

## Phase 4: User Story 3 — A reader takes a configuration away (P3)

### Group 6: The address and the code

- [ ] T016 [US3] `HX-Push-Url` with only the changed values, Copy link, a link opened in a new session (scenarios 1, 2 and 3, FR-021, FR-023, SC-004; the pushed address is a relative query).
- [ ] T017 [US3] `mvp/playground/source.py` and `get_playground_code()`: class named after the view and its base, imports, one line per attribute, dict written once, emptied text as a getter override, context in code that runs, translatable text marked, text with a line break and a quote read back unchanged by `ast.literal_eval`, `%` doubled in a title on form and delete views, the playground class's own settings written, enums by member and classes by name, own-code values left out, no changes (scenarios 4 to 9, FR-024).
- [ ] T018 [US3] The code pasted into a module and routed draws the page the playground draws, on each test view with every `PageSettings` field changed (scenario 5, FR-025, SC-005). The code's Copy button copies exactly the code shown (FR-026). Documentation for the link and the code in `docs/developer/playground.md`; the changelog entry is final.

## Review fixes

- [ ] T019 [US1] Apply only the sent values that differ from the view's own, so the code, the address and the live page agree, with tests that submit the rendered form as a browser does (the whole form, a hidden empty value per switch).
- [ ] T020 [US1] Convert a `Number` with the field's own parser so `?set-rows=5.0` draws the page.
- [ ] T021 [US1] Draw the panel from `base.html` only when the view has a settings form, not on any context key named `playground`.
- [ ] T022 [US2] A switch sent as `false` is off, by the field's own reading of the value.
- [ ] T023 [US2] Two tests assert wording (section titles, the size label); compare against the form's declarations instead.
- [ ] T024 [US3] Push the percent-encoded path when the address carries no changes.
- [ ] T025 [US3] The test that the code of an unchanged view is a placeholder asserts the body is `pass`.
