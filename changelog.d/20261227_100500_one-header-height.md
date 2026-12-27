### Changed

- The header's height is measured by the layout alone. Sticky side panels and anchor scrolling read the layout's `--mvpl-header-h` instead of a second measurement of the same header. `--mvp-header-height` is kept for one minor release as the same value for a header that stays in place and `0px` for one that does not; read `--mvpl-header-h` in new code. Before the layout's script has run the value is `0px`, where it was `4rem`.
