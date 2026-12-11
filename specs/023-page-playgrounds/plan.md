# Implementation plan: Page playgrounds (FS-023)

**Branch**: `023-page-playgrounds` | **Spec**: `specs/023-page-playgrounds/spec.md`

## Summary

A `mvp.playground` package gives any django-mvp view a Configure panel. Four form
fields (`Choice`, `Toggle`, `Text`, `Number`) each aim at a setting of the view. A mixin
applies the values a reader sends before the view reads its settings, works out each field's
own value, keeps the changes in the address and the session, and builds the Python for the
view as configured. The panel is a Cotton component drawn by `base.html`, its script joins the
bundled script and its styles join the Tailwind build.

The look is the one on the `prototype-demo-configurator` branch. Its templates, styles and
script are copied across and cleaned to this repository's standards. Its Python is rebuilt
test-first.

## What already exists

| Piece | Found at | Decision |
|---|---|---|
| Page settings (`page_title`, `page_eyebrow`, `page_lead`, `page_info`, `page_width`, title layout) and their getters | `mvp/views/base.py`, `list.py`, `edit.py` | Reused. The mixin reads the getters; nothing new on the views. |
| `PageWidth`, `MVP_CONFIG["page_title"]["layout"]` | `mvp/views/base.py`, `mvp/config.py` | Reused. `PAGE_WIDTHS` is built from `PageWidth`; `TITLE_LAYOUTS` from the shipped layouts. |
| Form fields, `ValidationError` codes | Django forms | Reused as base classes of the four fields. |
| htmx, Alpine, esbuild bundle, Tailwind build | `assets/js/index.js`, `package.json`, `assets/tailwind.css` | Reused. The script is a module in the bundle, the styles a layer. |
| A modal element | the browser's `<dialog>` | Used. `<c-modal>` and `<c-bottom-sheet>` do not do both a sheet and an end card (prototype finding). |
| Icon pack | `mvp/utils.py` | Two names added: `configure`, `code`. |
| Session support | Django sessions, demo settings | Used when present; the address alone works without. |
| Playground module, panel, styles, script | the prototype branch | New code, ported and rebuilt. |

## Layout

```
mvp/playground/__init__.py   public names (FR-001)
mvp/playground/fields.py     SettingMixin, Choice, Toggle, Text, Number
mvp/playground/forms.py      PlaygroundForm, PageSettings, TITLE_LAYOUTS, PAGE_WIDTHS
mvp/playground/source.py     python_source(), code for a configuration
mvp/playground/mixin.py      PlaygroundMixin
mvp/templates/cotton/mvp/playground/index.html    the panel
mvp/templates/cotton/mvp/playground/trigger.html  the Configure button
mvp/templates/mvp/base.html  stage wrapper, panel and button
assets/js/playground.js      panel script, registered in assets/js/index.js
assets/tailwind.css (+ assets/playground.css)  panel styles, a layer
tests/test_playground/       mirrors the package
docs/developer/playground.md guide, linked from docs/index.md
```

No leading-underscore names anywhere. The prototype's private helpers become methods of
`PlaygroundMixin`, each named `playground_*` or `get_playground_*`. The only module function is
`python_source`, which takes no view state.

## Approach by story

**US-1, the developer.** Fields carry a `target` description (attribute, key, drops, attributes,
context, or none) and convert between the form's raw string and the Python value. The mixin
applies sent values in `setup()`: validate with the field, set the attribute, override the
getter for emptied `Text` and for `False`. Own values are read with the sent values lifted off
the view, from the getter when it takes only `self`. `get_context_data()` adds
`playground` (sections, changes, code, urls). Only names declared on the settings form are read
from the request, and nothing else reaches the view or the context. Context settings go to the template context.
`base.html` draws the trigger and the panel only when `playground` is in the context.
`PageSettings.page_info` declares the dictionary, with its `text`, that it shows when the view has none; the mixin reads that
declaration (decision 2).

**US-2, the reader.** The panel's form posts with htmx on every input (250 ms for text),
asking the same address with an `X-MVP-Playground` header. The response swaps
`#mvp-playground-stage` and refreshes the summary and the code out of band. When the
new page needs a script or stylesheet the current one lacks, the script loads the page in full.
After each swap it writes a polite live-region message ("page updated"). The dialog is modal,
closes on Escape, backdrop click and the close button, and below the breakpoint is a sheet
dragged down to close. Open state lives in `sessionStorage`. Reset is `?set-reset=1`, clearing
the session key. The session key is `mvp.playground:<path>`, written only when the changes differ from what it
holds and removed when there are none; with no session middleware the
mixin skips the session.

**US-3, taking it away.** `HX-Push-Url` carries a relative `?query` address and `?set-<name>=<value>` for each changed value.
Copy link copies the absolute address. `source.py` writes a class named after the view with its
imports: one line per attribute, a keyed dict attribute once whole, an emptied text as a getter
override, a context variable as a `get_context_data` override that runs, translatable text as
`_("…")` with `from django.utils.translation import gettext_lazy as _`, enums by member name
with their import, classes by name with theirs. `attribute=False` values are left out.

## Look port

| Prototype file | Lands at | Cleaning |
|---|---|---|
| `mvp/templates/mvp/playground/panel.html` | `cotton/mvp/playground/index.html` | Markup copied; `<c-vars>` for inputs; Cotton, never `{% include %}`; script moved out |
| `mvp/templates/mvp/playground/button.html` | `cotton/mvp/playground/trigger.html` | copied |
| `mvp/static/css/playground.css` | Tailwind layer under `assets/` | rules kept, built into `django-mvp.css` |
| script inside `panel.html` | `assets/js/playground.js` | kept behaviour; no leading underscores; registered from `index.js` |
| `base.html` stage wrapper and includes | `base.html` | wrapper kept, includes become the two components |

## Docs

The constitution's quality bar asks every public API change to update the README, the
CHANGELOG and the `docs/` page in the same pull request. This change:

- `CHANGELOG.md`: an `Added` entry under `[Unreleased]` for the module, the panel, the two icon
  names and the guide.
- `README.md`: the list of what the package gives names playgrounds with a link to the guide,
  where the README lists features.
- `docs/developer/playground.md` (new, linked from `docs/index.md`): how to make a page a playground,
  every field and target with a working example, what the reader gets, and the warning against
  production use. `docs/icons.md` gains the two icon names if it lists the pack. `docs/views.md`
  links to the guide where it describes page settings.
- Contributor docs: none change.

Each public name's page is written in the story that adds it.

## Tests

Mirror `mvp/playground/` under `tests/test_playground/`. Five test views (basic page, list,
form, detail, delete) are a playground over `PageSettings` plus a few own settings, in one test
module's urls. Browser tests (existing `_e2e` pattern) drive: change per field kind with the
panel open and focus kept, reset, link round trip, code pasted into a module and compared,
Escape/backdrop/close, the full-load fall back, and no network request beyond the bundle.
Component tests assert the markup consumers depend on: the elements, ids, `data-` hooks and
ARIA roles. They do not assert wording, layout or colours. Every test that checks a rendered
page is mutation-checked before the review.

## Risks

- Issues 848 to 851 change `PageWidth`, the title blocks and the lead while this builds. The
  size field reads `PageWidth`; nothing here edits those files.
- Issue 846 may drop the title layouts; `TITLE_LAYOUTS` then goes with it. Not this build's.
- Bundle and stylesheet are committed artefacts; the build is re-run after the last rebase.
- No migrations.
