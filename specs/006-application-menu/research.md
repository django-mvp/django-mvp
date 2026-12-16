# FS-006 research

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/050-shell-layout-code/research.md

These parts of the shell's research concern how the sidebar menu is drawn on the icon rail. They
stay in FS-001's research too, where the rest of that work is recorded.

## Rail labels

Adopted, with a change to the prototype. The prototype kept `mvp-sidebar--icons` rules that hide
`> span`, `.badge` and `.menu-title` and restore them inside a group's fly-out. The package's
`.mvpl-rail-hide` is `display: none !important` inside `@layer mvpl`, so no rule of django-mvp's
can restore a label it hides. The menu marks a label with `mvpl-rail-hide` only where it is not
inside a collapsible group, and django-mvp's own label rules go (FS-001 decision 19).

## The menu's touch targets

From the answer to planning note 12, "The drawer's width": `--mvp-sidebar-text`
and `--mvp-sidebar-target` are still read by the menu's 44px touch targets and stay.

## What already exists

The order searched for each new piece: django-mvp itself, django-mvp-layout, flex_menu,
daisy-cotton, then new code.

| New piece | Search stopped at | Found |
|---|---|---|
| Hiding labels in the rail | django-mvp-layout | `.mvpl-rail-hide`, `.mvpl-rail-only` |
| The rail's tooltips and fly-outs | django-mvp | `assets/js/rail.js`, its scroll target changed |
| A flag for labels inside a group | django-mvp | `SidebarRenderer.get_context_data` in `mvp/renderers.py`, which gains it |
