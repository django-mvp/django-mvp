# FS-023 planning notes

Notes for the build. Research answers each one by name.

## The prototype

Branch `prototype-demo-configurator`, its `PROTOTYPE.md`, sections "Features → 1. Page playgrounds", "Shared pieces", "The look", "How the mixin works", "Faked or skipped" and "The build → One feature". The record is https://github.com/django-mvp/django-mvp/issues/845. Its screens and the decisions recorded there are agreed. Its Python (`mvp/playground.py`) shows what the design needs and is rebuilt test-first. It is not the specification.

## Shared pieces this feature builds

1. **`SettingMixin` and the fields `Choice`, `Toggle`, `Text`, `Number`**: public API in `mvp.playground`.
2. **`PlaygroundForm` with `sections`**: public API.
3. **`PageSettings`, `TITLE_LAYOUTS`, `PAGE_WIDTHS`**: public API, the settings every page has.
4. **`python_source()`**: a private helper.
5. **`PlaygroundMixin`**: public API.
6. **The panel**: a Cotton component, `<c-mvp.playground>`, drawn by `base.html`.
7. **The Configure button**: a Cotton component, `<c-mvp.playground.trigger>`.
8. **The panel script**: moved from inline in `panel.html` into `assets/js/playground.js`, bundled into `django-mvp.js` by esbuild.
9. **The panel styles**: moved from `mvp/static/css/playground.css` into a layer in the Tailwind build (`assets/`).
10. **The `#mvp-playground-stage` wrapper and the two includes in `base.html`**: kept, because the swap needs the page's own `extra_js` inside it.
11. **The `configure` and `code` icon names** in the shipped icon pack.

## Faked or skipped in the prototype, owned here

12. **Tests**: value mapping, own values from getters, keyed and preset fields, context fields, the address and session round trip, reset, `HX-Push-Url`, the code output, hidden titles and the full-reload path.
13. **The build**: the panel's styles and script were outside the Tailwind and esbuild build.
14. **`python_source` lazy text and imports**: it wrote lazy text as a plain string and no import lines.
15. **The production guard decision**: decided, no guard and a documentation warning (`decisions.md`, 1).
16. **Context settings in the code**: they appeared as a comment.
17. **`page_info`'s generic sentence**: `PageSettings.page_info` turned on a generic sentence, not the view's own text, when the view had none (`decisions.md`, 2).
18. **`docs/playground.md`**: a draft, not linked from `docs/index.md`.
19. **The live announcement on redraw**: there was none beyond the changed count.

## The look is ported, never redrawn

The plan names each file and where it lands. The design review fails a plan that redraws a screen the prototype already has.

| Prototype file | Lands at |
|---|---|
| `mvp/templates/mvp/playground/panel.html` | `mvp/templates/cotton/mvp/playground/index.html` |
| `mvp/templates/mvp/playground/button.html` | `mvp/templates/cotton/mvp/playground/trigger.html` |
| `mvp/static/css/playground.css` | a Tailwind layer under `assets/` |
| inline script in `panel.html` | `assets/js/playground.js` |
| `mvp/templates/mvp/base.html` (stage wrapper, includes) | same file |

The panel's measured look is the prototype's: a 22rem card inset 0.5rem from 64rem, a 58% sheet with a grab bar below 64rem, an 18% veil, the button's own 2.75rem strip, an accent `btn-sm` with a count badge, `toggle-primary toggle-sm`, and joined `btn-sm` choices up to five options or 32 characters of labels, else a `select`.

## Things to watch

- `page_width = PageWidth.FILL` arrives with issue 848. `PAGE_WIDTHS` should follow `PageWidth` rather than list its members by hand, so the size field gains Fill without an edit here.
- Issue 846 proposes dropping the title layouts. If it lands first, the title layout setting and `TITLE_LAYOUTS` leave `PageSettings`.
- django-mvp-tables' `TableDemoView` is the next user of the mixin, in that repository. The public API should let it replace its own session and settings code.
