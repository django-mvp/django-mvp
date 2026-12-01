# Utility Class Reference

The packaged stylesheet (`mvp/static/css/django-mvp.css`) ships daisyUI's component set
alongside a set of plain Tailwind utility classes, built in explicitly rather than
discovered by scanning your templates. This page lists what's available.

Utilities that act on the inline axis ship in their logical form only — `ps-4` rather than
`pl-4`, `me-2` rather than `mr-2`, `text-start` rather than `text-left`. A logical utility
follows the writing direction, so a layout built from them reads correctly in an RTL locale
without a second set of rules. The physical forms are not in the packaged stylesheet. If you
build your own with `python manage.py mvp_tailwind`, Tailwind scans your templates and emits
whatever you actually use, physical forms included.

Because these classes are built in rather than scanned, only a whole class name written
literally in a template matches one. A class assembled at render time —
`class="text-{{ level }}"`, a class name built in a view, a utility named in a
django-tables2 column's `attrs` through string formatting — is invisible to what shipped,
even if the finished string happens to name a class from this page. Write the whole class
name in the template.

## Responsive utilities (base, `md:`, `lg:`, `xl:`)

These ship at four breakpoint variants each: unprefixed, `md:`, `lg:`, `xl:`. `sm:` and
`2xl:` are not part of this pack — a handful of classes ship at those prefixes because a
packaged component builds them from its own attributes (a responsive `grid-cols-*` on a
menu, `drawer-open` on the side panel's breakpoint classes), not because they're available
generally. Reach for `md:`, `lg:` or `xl:`.

| Group | Classes |
| --- | --- |
| Display | `block`, `inline-block`, `inline`, `flex`, `inline-flex`, `grid`, `hidden` |
| Flexbox | `flex-row`, `flex-col`, `flex-wrap`, `flex-nowrap`, `flex-1`, `flex-auto`, `flex-none`, `grow`, `grow-0`, `shrink`, `shrink-0` |
| Flex/grid alignment | `items-{start,center,end,baseline,stretch}`, `justify-{start,center,end,between,around,evenly}`, `content-{start,center,end,between,around,evenly}`, `self-{auto,start,center,end,stretch}` |
| Grid | `grid-cols-{1..12}`, `col-span-{1..12,full}` |
| Gap | `gap-{0,1,2,3,4,5,6,8,10,12}`, `gap-x-*`, `gap-y-*` (same scale) |
| Padding | `p-`, `px-`, `py-`, `pt-`, `pb-`, `ps-`, `pe-` at `{0,1,2,3,4,5,6,8,10,12}` |
| Margin | `m-`, `mx-`, `my-`, `mt-`, `mb-`, `ms-`, `me-` at `{0,1,2,3,4,5,6,8,10,12}`, plus `m-auto`, `mx-auto`, `my-auto` |
| Width / height | `w-{auto,full,screen,min,max,fit,1/2,1/3,2/3,1/4,3/4}`, `h-{auto,full,screen,min,max,fit}` |
| Max/min width / height | `max-w-{xs,sm,md,lg,xl,2xl,3xl,4xl,5xl,6xl,7xl,full,none,prose}`, `min-w-{0,full}`, `max-h-{full,screen}`, `min-h-{0,full,screen}` |
| Text alignment | `text-{start,center,end,justify}` |
| Text size | `text-{xs,sm,base,lg,xl,2xl,3xl,4xl,5xl,6xl}` |
| Position | `static`, `relative`, `absolute`, `fixed`, `sticky` |
| Inset | `inset-0`, `inset-x-0`, `inset-y-0`, `top-{0,auto}`, `bottom-{0,auto}`, `start-{0,auto}`, `end-{0,auto}` |
| Overflow | `overflow-{auto,hidden,visible,scroll}`, `overflow-x-auto`, `overflow-y-auto` |

## Base-only utilities

These ship unprefixed only.

| Group | Classes |
| --- | --- |
| Z-index | `z-{0,10,20,30,40,50,auto}` |
| Border width | `border`, `border-0`, `border-2`, `border-4`, `border-8`, `border-t`, `border-b`, `border-s`, `border-e` |
| Border radius | `rounded-{none,sm,md,lg,xl,2xl,3xl,full}`, `rounded-{t,b,s,e}-{sm,md,lg,xl,full}` |
| Opacity | `opacity-{0,25,50,75,100}` |
| Font family | `font-{sans,serif,mono}` |
| Font weight | `font-{light,normal,medium,semibold,bold,extrabold}` |
| Line height | `leading-{none,tight,snug,normal,relaxed,loose}` |
| Letter spacing | `tracking-{tight,normal,wide}` |
| Text treatment | `truncate`, `whitespace-nowrap`, `break-words`, `italic`, `uppercase`, `lowercase`, `capitalize`, `underline`, `no-underline` |
| Cursor | `cursor-{pointer,not-allowed,default}` |
| Interaction | `transition`, `select-none`, `pointer-events-none`, `align-middle`, `duration-{150,200,300}` |
| Object fit | `object-{cover,contain,fill}` |
| List style | `list-{none,disc,decimal}` |

Shadow utilities (`shadow-md`, `shadow-2xl`, and any prefixed form like `hover:shadow-lg`)
are deliberately left out, and a missing one is silent — the element renders flat with no
error. `shadow-sm`, `shadow-lg`, `shadow-xl` and `shadow-none` exist anyway, as a
by-product of how daisyUI's own source is scanned; don't build on that, since `shadow-md`
right next to them matches nothing. The omission is easy to miss because the components
carry their own shadows internally — a `<c-card>` looks raised whether or not a
`shadow-lg` you added did anything.

## Typography

The Tailwind typography plugin ships too. `prose` works, and so does `not-prose` — it isn't
a generated utility but part of every `.prose` selector, so it's always present. The size
and colour modifiers, `prose-lg` and `prose-invert`, don't ship.

## Colour utilities (base only)

daisyUI's semantic colour palette as plain Tailwind `bg-`/`text-`/`border-` utilities:

```
primary, secondary, accent, neutral, info, success, warning, error,
primary-content, secondary-content, accent-content, neutral-content,
info-content, success-content, warning-content, error-content,
base-100, base-200, base-300, base-content
```

So `bg-primary`, `text-error`, `border-base-300`, and so on for every name above, are all
available on any element, not just inside a daisyUI component.

`border-line` and `bg-line` draw [a theme's line colour](theming.md#a-line-colour), which shows
on all three base colours. Use them for an edge in place of `border-base-300`, which vanishes on
`base-300`.

## State utilities

`hover:` and `focus-visible:` variants of the full colour palette above
(`hover:bg-primary`, `focus-visible:border-error`, ...), plus `opacity-75`, `opacity-100`
and `underline` under both prefixes.

## Classes of the sidebar's icon rail

django-mvp-layout provides the classes that decide what the icon rail shows, and
django-mvp has none of its own:

| Class | Effect |
| --- | --- |
| `mvpl-rail-hide` | Hides the element while the sidebar is collapsed to an icon rail |
| `mvpl-rail-only` | Shows the element only while the sidebar is collapsed to an icon rail |

The sidebar menu puts `mvpl-rail-hide` on the label, badge and section title of every
top-level entry, and on a collapsible group's own label. It leaves the labels of the
entries inside a group alone, because the group's fly-out needs them. Hiding a label
hides it from a screen reader too, so each top-level link and each group's `<summary>`
carries the same text as an `aria-label`.

## The daisyUI component set

The packaged stylesheet ships daisyUI 5's **complete component set** — every component,
not just the ones django-mvp's own templates use — so classes like `carousel`, `kbd`,
`chat`, `timeline`, and the rest of the [daisyUI component
list](https://daisyui.com/components/) work out of the box. Every prebuilt daisyUI theme
ships too — `light`, `dark`, `dracula`, `synthwave` and the rest — so switching between
them is a `data-theme` value rather than another build. See
[ADR 0010](adr/0010-every-prebuilt-theme-ships-in-the-package.md). A theme of your own
needs no build either, just a CSS file — see [Theming](theming.md).
