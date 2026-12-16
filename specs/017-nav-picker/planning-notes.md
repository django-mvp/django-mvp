# FS-017 planning notes

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/051-nav-picker/planning-notes.md

Notes for research and planning to answer by name.

## The design reference

1. This feature comes from the design reference on branch `prototype-nav-picker`
   (https://github.com/django-mvp/django-mvp/tree/prototype-nav-picker), described in its
   `PROTOTYPE.md` under "The features", items 1 to 4, and filed as
   https://github.com/django-mvp/django-mvp/issues/807. All four items are this feature. Its
   screens on `/components/nav-picker/` and every entry under "Decisions" in `PROTOTYPE.md` are
   agreed.

## The look is ported, never redrawn

2. Every file below is taken from the design reference branch as it is, at the same path. A plan
   that redraws a screen the design reference has fails the design review.

   | File on the design reference branch | Lands in `main` at |
   | --- | --- |
   | `mvp/templates/cotton/nav_picker/index.html` | same path |
   | `mvp/templates/cotton/nav_picker/search.html` | same path |
   | `mvp/templates/cotton/nav_picker/menu.html` | same path |
   | `mvp/templates/cotton/nav_picker/show_more.html` | same path |
   | `assets/js/nav_picker.js` | same path, with its import and `registerNavPicker(Alpine)` line in `assets/js/index.js` |
   | `demo/templates/demo/components/nav-picker.html` | same path |
   | `demo/nav_picker.py` | same path |
   | the demo wiring in `demo/urls.py` (the `nav-picker-search` address), `demo/views.py` (the context for the nav-picker page) and `demo/component_docs.py` (the component's entry) | same files |

   The screens checked side by side at 1280 and 390 wide, on `/components/nav-picker/`: Default as
   it loads and after Show more, the dropdown open, the card as it loads and after Show more, the
   modal open and with "rift" typed.

3. The design reference branch also carries unrelated changes made on an older `main` (docstrings
   in `demo/views.py`, `ruff-base.toml`, `pyproject.toml` and several tests). Only the nav picker's
   files and wiring are ported.

## Shared pieces

4. None. The hand-over names no piece shared with another feature.

## Design rules

5. daisyUI components and utilities only, no custom class names.
6. The default row is minimal and truncates its label.
7. The settings reach the script as data attributes. There is no template tag.

## Existing first

8. `main` already has the site search dialog (`mvp/templates/cotton/mvp/search/`, from
   https://github.com/django-mvp/django-mvp/issues/666, spec `specs/016-site-search/`, script
   `assets/js/search.js`). Research reads it for anything the picker should reuse or must stay
   consistent with, and records the answer. The default is the design reference's own script. The
   first reading is in `research.md`.

## What the design reference skipped

9. It has no tests. The build adds them, one or more per requirement.
10. Its strings are English only. The package's own strings (the default placeholder, the
    nothing-found message, the failure note and the Show more label) are marked for translation,
    as `CONSTITUTION.md` requires. The demo's strings stay untranslated.
11. It was not checked with a screen reader. The loading, failure and nothing-found notes are
    worth announcing to assistive technology. Research decides whether a live region fits without
    changing the look.
12. `CONTEXT.md` gains the nav picker and its parts under the component library.
