### Removed

- The `responsive` and `variation` template tags no longer come from `{% load mvp %}`. `{% load daisy_cotton %}` provides tags with the same names and the same arguments, so a template that used them from `mvp` changes only its load line. `responsive` there accepts only the breakpoint names (`sm`, `md`, `lg`, `xl`, `2xl`) where the removed one accepted any text.
