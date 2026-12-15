# FS-003 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/042-page-side-panel/decisions.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/043-page-title-layouts/decisions.md

## A side panel beside a page's content

### Self-resolved ambiguities (coverage scan, 2026-10-21)

**Drawer open when the window widens past the breakpoint.** Chosen: it closes. Leaving it open
would leave the page dimmed and unreachable behind a panel that is now also a column. Defensible
because nothing the reader chose is lost: the panel's content is the same in both forms.

**Two panels on one page.** Chosen: one. Two columns beside one content area leave too little room
for the content at any common screen width with the app sidebar open, and no request asked for it.
A project needing two writes its own layout with the page layout component's pieces.

**List page with every filter in the toolbar.** Chosen: no panel and no button, matching today's
rule that such a page has no Filter button and no modal (FS-005).

**Panel taller than the screen.** Chosen: it scrolls inside its own column. The alternative,
dropping the stickiness, would make a long filter panel's apply button unreachable without scrolling
the whole page to the bottom. The scrolling region is focusable and named, per ADR 0013.

**Pages that fill the screen's height.** Chosen: a full-height column with no sticking. On such a
page the window does not scroll, so sticking has nothing to do, and the content region already
scrolls inside itself.

### Why the default breakpoint is extra large

At the large width with the app sidebar open, about 760px remains for the page. A 16rem column and
its gap leave about 460px for the content, below a readable line length for body text and too
narrow for a three-column card grid. At extra large about 1020px remains.

### Build decisions (planning, 2026-10-21)

#### D1 The layout reads the panel's side off the slot's first element

**Decision:** `<c-mvp.page.layout>` learns the panel's position from the `data-mvp-side-position`
attribute of the side slot's first element, read with a new `root_attr` filter built on
`html.parser`. **Why:** the panel carries its own configuration (FR-001) and reaches the layout as
rendered HTML; the prototype's substring test over the whole slot could be moved by the panel's own
content. **Revisit if:** Cotton gains a way for a slot's component to hand values to its parent.
**ADR:** none — how one component reads one attribute, nothing outside it depends on the method

#### D2 The filter context keys are renamed with the modal

**Decision:** `modal_fields`, `modal_applied_count` and `clear_modal_url` become `panel_fields`,
`panel_applied_count` and `clear_panel_url`. **Why:** the modal is removed (FR-013); a public name
for a thing that no longer exists is a stale name. Pre-1.0, recorded as breaking (Article XVI).
**Revisit if:** a consumer needs a deprecation window.
**ADR:** none — a rename recorded as a breaking change in the changelog

#### D3 The panel is refreshed out of band after a list swap

**Decision:** every element that swaps the list region also carries
`hx-select-oob="#<filter_panel_id>"`, and the panel's id is a view attribute beside
`list_region_id`. **Why:** the panel sits beside the region, not in it, and its clear link and field
values must follow the response; widening the region to hold the layout would put the title and the
grid inside the swap. **Revisit if:** the region moves to wrap the whole page layout.
**ADR:** docs/adr/0034-what-sits-beside-the-list-region-is-refreshed-out-of-band.md

#### D4 A swap with the drawer open leaves focus where the modal's did

**Decision:** applying from an open drawer replaces the panel with a closed one. The panel's id is
on the component's root, so the out-of-band swap replaces the whole component, drawer state
included; the old component releases `inert` in `destroy()`, and focus is not moved. **Why:** parity with the filter modal's
Apply, which swapped the region the same way; the spec asks for nothing more. **Revisit if:** a
reader reports losing their place after applying on a phone.
**ADR:** none — a consequence of D3 and the panel's markup, recorded in ADR 0034

#### D5 Unapplied panel values are not put back

**Decision:** FS-005's handler that restored the modal's fields on close is removed, not carried to
the drawer. **Why:** FR-017 keeps a value set in the panel when the reader applies a change in the
toolbar, and a column is never "closed". **Revisit if:** Sam asks for the drawer to discard on close.
**ADR:** none — the removal of one handler with the modal it served

#### D6 Four browser tests that need a CDN are outside this feature

**Decision:** `TestErrorPagesAccessibilityE2E` fails locally because its browser cannot fetch
axe-core through this machine's proxy; CI on `main` passes it. Local verify is read with those four
excluded. **Why:** environmental, unchanged by this branch. **Revisit if:** it fails in CI.
**ADR:** none — a note about this machine, nothing in the code depends on it

#### D7 The design review's findings, as applied

**Decision:** the panel's id moves to the component's root and the `<aside>` becomes `{id}-panel`
(a review finding: with the id on the `<aside>`, the out-of-band refresh replaced only the
`<aside>` and left an open drawer open over a refreshed list). The table's heading row joins the
elements that refresh the panel, with the empty state and the table template taking the panel id.
The breakpoint's width reaches the script from `BREAKPOINT_WIDTHS` instead of a second table in
JavaScript. The `<aside>` is always a tab stop. Alignment, widths and stacked order are not
browser-tested, and US-5 adds no tests of its own, its requirement being met by T003 and T007. The
demo page stays: it is where layout work is looked at. **Why:** each removes a defect or a
duplicate; none widens the spec. **Revisit if:** a later feature needs the panel's id on the
`<aside>` itself.
**ADR:** none — corrections to this feature's plan, nothing downstream inherits them

#### D8 The drawer wraps Tab itself

**Decision:** `mvpPageSide` wraps Tab and Shift+Tab inside the panel while the drawer is open, in
addition to making the rest of the page `inert`. The panel's width reaches the template through
`{% breakpoint_px breakpoint as ... %}` and `widthratio`, because `breakpoint_px` is a simple tag,
not a filter. **Why:** with everything else inert there is no next control after the last link, so
Tab leaves the document for the browser's own interface and focus is outside the panel (FR-009);
the browser test for it failed until the wrap was added. **Revisit if:** browsers keep focus in the
document when the page is inert past the last control.
**ADR:** none — how this one component contains focus, nothing else builds on it

#### D9 The table page's layout draws no row gap, and the modal went with its last user

**Decision:** `table_view.html` draws `<c-mvp.page.layout class="gap-y-0!">`. The layout's own
`gap-3` put a 12px row between the layout's top and the toolbar even though the header slot is
empty, because the empty header row of the grid (and the closed drawer's root, in a column) still
counts for the gap; the filled page meets the shell edges with no space above the toolbar. The
filter modal's component and its test module were deleted with the table page, the last template
that drew them, not in the panel's own commit, so every commit leaves the tree green. The pre-existing
`test_toolbar_stays_when_a_search_matches_nothing` now names `toolbar_filters=["q"]`: with none named,
the search is a panel field, and the old test found it only because the modal sat inside the
toolbar. **Why:** each keeps what the old tests protected without weakening them. **Revisit if:**
the layout component gains its own way to turn off its row gap.
**ADR:** none — a class on one template, and a test kept to the behaviour it guards

#### D10 Behaviour lives in registered Alpine components

**Decision:** an Alpine component with real behaviour is a module under `assets/js/`, registered
with `Alpine.data()`; templates pass configuration only. **Why:** Sam's rule from the intake
(planning-notes.md), stated for the package from here on, not this feature alone. **Revisit if:**
the package stops bundling Alpine.
**ADR:** docs/adr/0035-behaviour-lives-in-registered-alpine-components.md

#### D11 Sam's changes at the merge review (2026-10-21)

**Decision:** the list page's filter panel defaults to the end side. Its alignment follows its side
unless the developer sets one: content at the end, title at the start. The table page's layout
draws no gap in either direction. The drawer at the end side slides in from the end. The side
panel demo keeps its long-contents option, off by default. **Why:** Sam, at the merge review: the
app's sidebar sits at the start, and two panels on the same side look awkward. FR-014 now says so.
**Revisit if:** the app layout stops being sidebar-first.
**ADR:** none — default values and one alignment rule for one component

#### D12 A tall sticky panel moves with the page instead of scrolling on its own

**Decision:** a sticky column taller than the space under the header has no scrollbar. It moves
with the page in the direction of scrolling until its end is in view, then holds there, the way a
shop's filter column does. The column's sticky offset is a custom property,
`--mvp-page-side-top`, that a registered Alpine component keeps between the header's height
(top in view) and the screen's height less the panel's (foot in view). A control focused by
keyboard is brought into view. The filter panel sticks again by default. **Why:** Sam, at the
merge review: a second scrollbar on the page looks poor, and scrolling to the bottom of the results
to reach the last filters is worse. **Revisit if:** CSS gains a native way to stick an element at
whichever end is in view.
**ADR:** docs/adr/0036-a-tall-side-panel-moves-with-the-page.md

#### D13 How the column component is built

**Decision:** the component keeps its state in a closure, not on the Alpine object, and measures
movement on the page layout instead of `scrollY`. The drawer finds its close button in the DOM
instead of by `x-ref`. The component sets its aside's `tabindex` to `-1` while the panel is a
sticky column and back to `0` everywhere else. **Why:** the aside is nested inside the drawer's
component, so a ref inside it belongs to the nested one and a method named `release` on both
shadowed the drawer's. The browser scrolls to keep the content in place when the header grows, and
that scroll moved the panel as if the reader had made it. A column no longer scrolls, so a tab stop
there only gets in the way (ADR 0013). **Revisit if:** the panel gains a second nested component,
or a placement that scrolls inside a sticky column.
**ADR:** none — an implementation detail of the one component in ADR 0036

## Page titles share one set of arguments and a choice of layouts

Questions the specification settled without asking, what was chosen, and why. Sam's own rulings
during intake are in the [original specification](https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/043-page-title-layouts/spec.md)
under Clarifications and are not repeated here.

### D1 — Actions on list and table pages stay in the toolbar

**Ambiguous:** list and table pages draw their `page.actions` block in the toolbar, not the title
row; the list template says so in a comment. A view-set `page_actions` could go in either place.

**Chosen:** the toolbar, beside Add, whatever the title layout.

**Why:** the toolbar is where a reader of a list already looks for what they can do with it, and
moving Add into the title on some layouts and not others would make one page type behave two
ways. The title layout decides how the title is arranged; it does not move the page's controls.

**ADR:** none — a placement rule for two page templates, recorded in the spec and the docs; nothing downstream inherits it

### D2 — Actions set on a detail view are added to Edit and Delete

**Ambiguous:** `detail_view.html` fills `page.actions` with the Edit and Delete links the view has
resolved. Under "a filled block wins over the view", a detail view's own `page_actions` would
never be drawn.

**Chosen:** the package's built-in actions (Add on list and table pages, Edit and Delete on detail
pages) and the view's actions are drawn together. A project template that fills `page.actions`
replaces all of them.

**Why:** a developer who sets `page_actions` on a detail view means "and also these". Silently
dropping them because the package's own template happens to use the block is a failure nobody
would notice until a reader went looking for the button. The project template keeps the last
word.

**ADR:** none — local to the detail template's actions block

### D3 — An unknown layout fails loudly

**Ambiguous:** a layout name that matches nothing could fall back to the default.

**Chosen:** an error naming the value, raised at startup for the settings and at render time for a
view.

**Why:** a fallback hides a typo until someone notices the page looks wrong. The settings already
fail at startup on values the package cannot use, and a view attribute is code the developer
wrote, so naming the view in the error points straight at it.

**ADR:** docs/adr/0037-page-title-layouts-are-named-cotton-components.md

### D4 — A project's own layout is in scope

**Ambiguous:** a layout setting that accepts a template path was offered during intake as a
suggestion. Sam's reply was "looks good", which was read as taking it.

**Chosen:** a layout may be one of the shipped names or a template of the project's own (FR-011,
User Story 5, priority P3).

**Why:** G7 asks that customisation never dead-ends. Without it, a project that wants a layout the
package does not ship is back to overriding the whole `page.title` block on every template. It
costs little once the shipped layouts receive their arguments as one group, which FR-003 requires
anyway. It is the lowest-priority story, so it can be cut when the specification is approved without
touching the others.

**ADR:** docs/adr/0037-page-title-layouts-are-named-cotton-components.md

### D5 — Calling the component directly: `inline_actions` stays, `subtitle` is renamed

**Ambiguous:** intake confirmed both that projects calling `c-mvp.page.title` directly keep working,
`inline_actions` included, and that `page_subtitle` is renamed with no deprecation.

**Chosen:** `inline_actions` keeps working and draws the inline layout. The component's `subtitle`
attribute is renamed to `lead`, like the view's.

**Why:** the rename ruling was about the name, and one name in the view and another in the
component would leave two words for one thing. `inline_actions` names a layout rather than an
argument, so keeping it costs nothing and breaks nobody.

**ADR:** none — a compatibility choice for one component's attributes, recorded in the CHANGELOG

### D6 — An empty title draws no heading

**Ambiguous:** today a page with an empty `page_title` draws an empty `<h1>`.

**Chosen:** no heading element when the title is empty; the other arguments are still drawn.

**Why:** an empty heading is announced by screen readers as a heading with no name. FR-008 already
says no layout draws an empty element for an argument the page does not give, and the title is no
exception.

**ADR:** none — superseded in part by D9; a rendering detail of the layouts

### Left out of this feature

Offered during intake as suggestions and not taken into this specification; each can be its own
request later:

- the model's verbose name as an automatic eyebrow on detail, edit and delete pages;
- a `media` argument (an avatar or logo beside the title) and a `footnote` argument (a line under
  the lead), and the banner-style layouts that would use them.

### D7 — A new argument still adds a block to each page template

**Ambiguous:** FR-003 and SC-005 say an argument added later changes no page template. FR-005 gives
every argument a block of its own, and a block has to be declared in each page template, because
Django blocks cannot be shared through an include.

**Chosen:** the view gathers the arguments in one method, `get_page_title_args()`, and the page
templates read every block's default from that one group, `page.title_args`. A later argument
changes the view method, the layouts and one block per page template.

**Why:** the two requirements cannot both hold in full. FR-005 is the one a developer uses every
day, and the cost FR-003 meant to remove, four templates each naming every value the view
produces, is gone: overriding the one method changes what every page draws. Raised by the design
review and recorded here so it is visible at the merge review.

**ADR:** docs/adr/0037-page-title-layouts-are-named-cotton-components.md

### D8 — The design review's findings, and what was done

One review, three lenses, one round (request changes: 2 high, 3 medium, 6 low, all verified or
likely; no finding against the spec except the edge case in D9). Each was applied to `plan.md`,
`research.md` or `tasks.md` and checked against its evidence:

- List and table pages would have drawn the view's actions in the title as well as the toolbar:
  they now give the title an empty actions slot.
- Overriding `get_page_title_args()` would not have changed the rendered title: every block's
  default now reads `page.title_args`, and T003 renders it.
- The Account Center overview took neither the group nor the layout: it now does, and T003 tests
  it.
- Passing the group to the layouts would have written it onto their root element as an attribute:
  the component no longer takes it, and forwards a caller's other attributes instead.
- A bare call to the component could read `layout` from the page: every name it declares now has
  an empty default.
- The resolver probes the four paths Cotton itself tries.
- The CHANGELOG records two further breaking changes; `page_type` and the toolbar's new slot are
  documented; the SC-003 test asserts structure, not classes; the demo's switch tests are dropped.

**ADR:** none — a record of the design review's outcome, not a standing decision

### D9 — The info trigger without a heading

**Ambiguous:** the spec's edge case says an empty title draws no heading and the other arguments
are still drawn; FR-013 says the info trigger sits beside the heading. The sketch dropped the
trigger with the heading.

**Chosen:** the trigger is drawn whenever there is info text, beside the heading when there is
one. Emptying `page.heading` therefore removes the heading alone, as FR-005 requires.

**Why:** it satisfies the edge case, FR-005 and FR-008 at once, and FR-013 still holds wherever
there is a heading to sit beside.

**ADR:** none — a rendering detail of the four layouts, covered by their tests

### D10 — The shipped-name resolver is written in T002, the probe and the error in T006

**Decision:** `title_layout_component()` in `mvp/utils.py`, and the filter of the same name, come
back in T002 as the shipped-name mapping alone. T006 adds the probe for a project's own
component and the error, test-first.

**Why:** restoring the sketch's Python removed the filter the component's dispatcher calls, and
no component test can render a layout without it. The mapping is the smallest thing the
dispatcher needs; the behaviour T006 specifies (the probe, the error) has no code until T006's
tests are red.

**Revisit if:** T006's mapping test passes on its first run for this reason and a review
wants it shown able to fail; the mutation is recorded in T006's evidence.

**ADR:** none — task ordering inside this feature

### D11 — `title_layout` joins the page context in T004

**Decision:** T001's page context carries `title_args` and not `title_layout`. T004 adds
`page_type`, the setting, `get_page_title_layout()` and the context key together. Until then the
page templates pass an empty layout and every page draws `default`.

**Why:** the layout's value is the setting resolved for the view's page type, which is T004's
behaviour. A key written earlier would have carried a stub value with no test that could fail.

**Revisit if:** a story that ships before T004 needs a table page's title in its toolbar.

**ADR:** none — task ordering inside this feature

### D12 — One fixture template fills the title blocks for every page type

**Decision:** `tests/fixtures/override_templates/title_blocks.html` extends `title_base`, a
template name the test passes in the view's context, and fills each title block named in
`title_fills`, leaving the rest to `{{ block.super }}`. The block tests (T008) and the
project-layout tests (T009) render real views with `template_name="title_blocks.html"`.

**Why:** the six page templates each need the same fill. One file reached through the existing
`project_components` fixture is one place to read, and a view renders it the way a project's own
template renders, which a string compiled in the test would not.

**Revisit if:** a page template gains a block the fixture does not fill.

**ADR:** none — test fixture design local to this feature's tests

### D13 — The project-layout page tests sit in `tests/test_templates.py`

**Decision:** T009's page-level tests (`TestProjectTitleLayout`) are in `tests/test_templates.py`,
beside `render_title_page` and `render_filled_page`; the component-level tests
(`TestProjectTitleLayoutSlots`) are in `tests/test_components/test_page_title.py`, as tasks.md
names.

**Why:** the view-rendering fixtures live in `test_templates.py`; moving them to `conftest.py`
would edit a test module this story did not author.

**Revisit if:** a later story needs the fixtures in a third module; they move to `conftest.py`
then.

**ADR:** none — test file placement local to this feature's tests

## Where the code differs

- **`page_subtitle` in `PageMixin`** (research, core view mixins, decision 2, and zero-config
  views, question 1). There is no `page_subtitle` or `get_page_subtitle()`. `PageMixin` in
  `mvp/views/base.py` has `page_lead` and `get_page_lead()`, gathered with the title's other
  arguments by `get_page_title_args()`. The page-title work renamed it with no deprecation (see
  "No deprecations" in the research and D5 above).
- **Where the zero-config views live** (research, question 1). `MVPTemplateView` and
  `MVPHomeView` are not in `mvp/views/base.py`. They are in `mvp/views/extra.py`, moved there in
  the change that gathered the package's settings into one `MVP_CONFIG` dict (commit `b356669a`);
  `base.py` keeps the mixins. `MVPTemplateView` also now sets `template_name =
  "mvp/placeholder_view.html"`, so an unfinished page renders a placeholder instead of raising.
- **The demo's `/about/` page** (research, question 7). `demo/urls.py` has no `about/` route. The
  demo's static pages use `DemoTemplateView` in `demo/views.py`, an `MVPTemplateView` subclass
  that looks in the demo's own template directory first, and the home URL uses `DemoHomeView`,
  an `MVPHomeView` subclass that sets `landing_template_name` and `dashboard_template_name` as
  class attributes rather than through `as_view()`.
- **The filter panel's default attributes** (research, side panel, Naming). `filter_panel_attrs`
  on `MVPListViewMixin` in `mvp/views/list.py` defaults to `{"position": "end"}`, not
  `{"position": "start", "align": "content"}`. The alignment follows the side unless set. Changed
  at the merge review, as D11 records.
- **The table page** (research, side panel, "The table page" and the table rows; research, page
  titles, `MVPTableViewMixin`, `table_view.html` and `<c-mvp.page.table.toolbar>`; D7, D9, D11).
  django-mvp no longer ships a table page. `table_view.html`, `MVPTableViewMixin` and the table
  toolbar were removed in #783 and now live in the separate
  [django-mvp-tables](https://github.com/django-mvp/django-mvp-tables) package. The `table` page
  type and the table rows of these decisions describe that package's page, not this one's.
- **Actions on list pages** (D1). A list page no longer draws its actions in the toolbar.
  `mvp/templates/list_view.html` draws the `page.actions` block, Add among them, at the end of the
  title's row, and Add is gone from the toolbar. Changed in #857 (issue #849). When the page has no
  title the empty state draws the create dialog itself.
- **A page with no title** (D6, and research, page titles, "Empty title"). A falsy `page_title`
  (`False`, or an empty title from `get_page_title()`) now draws no title area at all:
  `mvp/templates/page_view.html` wraps the whole `page.title` block in `{% if page.title %}`, so the
  eyebrow, lead, info trigger and actions go with the heading, and `<title>` draws nothing for
  `False`. Changed in #857 (issue #850), because those parts mean nothing without the title. D9
  still holds for a template that empties only its `page.heading` block: the info trigger is drawn
  when there is info text.
