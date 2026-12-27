### Fixed

- `<c-mvp.scroller>` whose items cannot take focus (plain chips or text) is now a tab stop with `role="region"` and an accessible name (a translatable default, or the `aria-label` you give it), so a keyboard user can scroll it, as ADR 0013 asks of every scrollable region. A row of buttons or links is unchanged.
