### Fixed

- `<c-mvp.scroller>` whose items cannot take focus (plain chips or text) is now a tab stop with `role="region"` and an accessible name from the new `label` attribute, so a keyboard user can scroll it, as ADR 0013 asks of every scrollable region. A row of buttons or links is unchanged.
