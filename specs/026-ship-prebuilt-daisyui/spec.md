# Feature Specification: Themes that ship with the package

**Feature Branch**: `026-ship-prebuilt-daisyui`

**Created**: 2026-08-13

**Status**: Draft

**Serves**: G8 (theming and branding without forking templates), G6 (no front-end build tooling required), G14 (every front-end asset shipped and versioned with the package)

**Roadmap**: R18 · **Issue**: #230

**Input**: User description: "Ship the prebuilt daisyUI themes inside the package and document writing a fully custom theme. A project selects the applied theme and the set offered by the theme switcher through MVP_CONFIG, with no build step, no third-party fetch and no template override. A project's own theme is a plain CSS file it writes and loads, documented in full."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Apply a prebuilt theme by configuration (Priority: P1)

A developer building on django-mvp wants their application to use one of the design system's prebuilt
themes instead of the stock light and dark pair. They set the theme name in the package's configuration
dictionary and reload the page. The whole application renders in that theme, including every packaged
component, and nothing was installed, built or fetched to make it happen.

**Why this priority**: This is the capability the feature exists for and the smallest slice that delivers
it. Without it a project cannot reach any theme beyond light and dark except by overriding a template,
which is precisely what G8 says should not be necessary. Every other story in this spec builds on the
themes being present and selectable.

**Independent Test**: Set the theme name in configuration in a project with no Node toolchain installed
and no network access, load any page, and confirm the rendered colours are the configured theme's and
that no request left the application for a stylesheet.

**Acceptance Scenarios**:

1. **Given** a project that has set no theme in its configuration, **When** any page is loaded, **Then**
   the theme applied is the same one that applied before this feature, and the switcher behaves as it
   did before.
2. **Given** a project that has set a prebuilt theme name in its configuration, **When** any page is
   loaded, **Then** every packaged component renders in that theme's colours, corner radii and border
   widths.
3. **Given** a project with no front-end build tooling installed, **When** it sets a prebuilt theme name,
   **Then** the theme applies with no build step and no error.
4. **Given** any page of the application, **When** it is loaded, **Then** no stylesheet or theme
   definition is requested from a host outside the project.
5. **Given** a configured theme, **When** a page is loaded, **Then** the theme is applied before the page
   is first painted, so no incorrectly themed frame is shown.

---

### User Story 2 - Let visitors choose from the themes a project offers (Priority: P2)

A project wants to give its users a choice of appearance rather than a single fixed look. It declares
which themes the switcher offers, and the packaged switcher presents exactly that set. A visitor picks
one and it stays applied as they move around the application and when they come back later.

**Why this priority**: A runtime choice is what R18 asks for beyond a fixed default, and it is the visible
half of theming. It ranks below the first story because a project can ship a themed application without
it, and because it depends on the themes being present and configurable first.

**Independent Test**: Declare a set of three themes in configuration, open the switcher, select each in
turn and confirm the application re-renders, then reload and navigate to a second page and confirm the
selection survived both.

**Acceptance Scenarios**:

1. **Given** a project that has declared a set of themes, **When** a visitor opens the theme switcher,
   **Then** the switcher offers exactly the declared set and no others.
2. **Given** a visitor who selects a theme from the switcher, **When** they reload the page, **Then** the
   selected theme is still applied.
3. **Given** a visitor who selected a theme, **When** they navigate to a different page of the
   application, **Then** the selected theme is still applied.
4. **Given** a project that has declared no set, **When** a visitor opens the switcher, **Then** it
   behaves exactly as it did before this feature.
5. **Given** a visitor whose previously selected theme is no longer among those the project offers,
   **When** they load a page, **Then** the project's configured theme is applied rather than a broken or
   unstyled page.

---

### User Story 3 - Write and apply a theme of your own (Priority: P3)

A developer wants their application to carry their organisation's colours rather than any prebuilt theme.
They follow the documentation, which tells them what a theme is, which variables one defines and what each
controls, writes a single CSS file, loads it, and names it in configuration. Their colours apply
throughout, and they never opened a packaged template or installed a build tool.

**Why this priority**: This is the branding half of G8 and the part Sam identified as the weakest today:
the mechanics are not obvious and currently have to be reconstructed from upstream sources. It ranks
third because it is unblocked by the first two stories and because a project can reach a good result with
a prebuilt theme in the meantime.

**Independent Test**: Starting from the documentation and an empty CSS file, produce a working custom
theme in a project, with no packaged template edited and no build tool installed, and confirm the
application renders in the new colours.

**Acceptance Scenarios**:

1. **Given** the documentation, **When** a developer reads the custom theme section, **Then** every
   variable a theme may define is listed with a description of what it controls.
2. **Given** the documentation, **When** a developer reads it, **Then** it states the relationship
   between a hand-written theme file and the design system's theme plugin syntax, including that the
   plugin emits the same variables rather than deriving or computing any of them.
3. **Given** a project that has written its own theme file and loaded it, **When** a page is loaded,
   **Then** the project's theme applies and overrides any packaged theme, whatever order the stylesheets
   are loaded in.
4. **Given** a project's own theme, **When** it is applied, **Then** it needs no front-end build tooling.
5. **Given** the documentation's worked example, **When** it is followed from an empty file, **Then** it
   produces a rendering application without any step the documentation left out.
6. **Given** a project's own theme, **When** it is named in the switcher's declared set, **Then** the
   switcher offers it alongside prebuilt themes.

---

### User Story 4 - Colour the header, the dock and the sidebar from a theme (Priority: P3)

A developer writing a theme wants the sidebar darker than the page, or the header in the brand colour, and
wants that to change when the visitor changes theme. They add a block to the theme's CSS file that sets the
design system's own properties under the region's class. The region takes the colour, the buttons and menus
inside it stay readable because they read the same properties, and no setting or template was touched.

**Why this priority**: A project could restyle the whole application from a theme but had to reach for a
setting, a template attribute or a selector on the packaged markup to colour one part of the shell, and
each of those holds one value for every theme. It ranks with US-3 because it is part of writing a theme.

**Independent Test**: In a project offering two themes, write a block for one of them that recolours the
sidebar. Switch between the two and confirm the sidebar changes with the theme, with no setting changed and
no template overridden.

**Acceptance Scenarios**:

1. **Given** a theme that sets nothing for the shell, **When** a page is loaded, **Then** the page, the
   header and the mobile dock are drawn on `base-200`, the sidebar is sunk on `base-300`, and cards are
   raised on `base-100`.
2. **Given** a theme that puts the page on another surface, **When** a page is loaded, **Then** the header
   and the mobile dock follow the page without the theme naming them.
3. **Given** a theme that sets a background under the header's, the dock's or the sidebar's class, **When**
   a page is loaded, **Then** that region alone is drawn in it, and for the sidebar so are its header and
   footer strips.
4. **Given** a theme that sets the text colour under a region's class, **When** a page is loaded, **Then**
   the region's text and the ghost buttons and menu items inside it are drawn in that colour.
5. **Given** a theme that sets the surface and text colours under a region's class, **When** a dropdown
   panel opens from that region, **Then** it is drawn in that pair.
6. **Given** a project that passes a background class of its own for a region, **When** a page is loaded,
   **Then** that class replaces the packaged one and the region keeps the class a theme selects on.
7. **Given** the documentation, **When** a developer reads the theming page, **Then** it names each
   region's class and the properties it paints from, with an example block for each.
8. **Given** a theme that sets `--root-bg`, **When** a page is loaded, **Then** the page, the header, the
   mobile dock and a filter panel beside the content are drawn in it, and every other surface keeps its
   meaning.
9. **Given** any theme, **When** a filter panel is a drawer, **Then** the panel and its foot are raised,
   and **When** it is a column or a stacked block, **Then** its foot is drawn in the page's background.

---

### User Story 5 - Follow the device's light or dark setting (Priority: P3)

A visitor wants the application light by day and dark at night, the way their phone already is. They
press the theme button in the navbar: it goes from light to dark, then to automatic, then back to light,
showing an icon for each. On automatic the application follows the device, and changes when the device
does, without a reload.

**Why this priority**: The two-theme toggle makes the visitor pick one and keep it. Following the device
is what most applications offer next to light and dark. It ranks with US-3 and US-4 because a project can
ship a themed application without it.

**Independent Test**: List the button in the navbar, step it to automatic, then switch the device between
light and dark and confirm the page follows. Reload and confirm it is still on automatic.

**Acceptance Scenarios**:

1. **Given** a visitor on the light theme, **When** they press the button three times, **Then** the
   dark theme applies, then the theme the device asks for, then the light theme again, and the button
   shows a different icon and name at each step.
2. **Given** a visitor on automatic, **When** the device changes between light and dark, **Then** the
   page follows while it is open.
3. **Given** a visitor on automatic, **When** they reload the page, **Then** the theme the device asks
   for is applied before the page is first painted.
4. **Given** a visitor who has never chosen, **When** they load a page on a dark device, **Then** the
   project's default theme applies, as it did before the button existed.
5. **Given** a visitor on automatic, **When** they pick a theme from the menu or another control,
   **Then** the button leaves automatic.

---

### User Story 6 - Give a brand colour a separate text value (Priority: P3)

A developer has a brand colour that works as a button and not as a link on a pale page. They add an
optional text value beside the colour in their theme. Text in that colour changes, and buttons and other
fills keep the brand colour.

**Why this priority**: Without it the developer has to dull every button to rescue the links, or copy a
list of the design system's class names into each theme. It ranks with US-3 because it refines a theme a
project has already written.

**Independent Test**: Write a theme with a text value for `primary` beside a different fill. Load a page
and read the computed colour of a link, an outline button and a solid button.

**Acceptance Scenarios**:

1. **Given** a theme with a text value for primary, secondary or accent, **When** a page draws text in
   that colour through a text utility, a link, an outline, dash, soft, ghost or link button, or an outline,
   dash or soft badge, **Then** the text renders in the text value.
2. **Given** the same theme, **When** a page draws a fill, a border utility, a solid button or a solid
   badge in that colour, **Then** it renders in the brand colour and its content colour.
3. **Given** a theme that sets no text value, **When** any page is loaded, **Then** every element renders
   as it did before text values existed.
4. **Given** a theme with a text value, **When** an element in a region of a page sets its own value, or
   sits inside a part of the page with a different theme, **Then** it uses its region's value, or that
   theme's colours and not the page theme's text value.
5. **Given** an element carrying a text utility of its own, **When** a theme sets a text value, **Then**
   the utility still wins.

---

### User Story 7 - Set a theme's fonts (Priority: P3)

A developer wants their theme to carry their brand's type. They set a body font and a heading font in the
theme and serve the files from their own static directory, following the documentation. Every heading the
shell draws changes with one property, and no page fetches a font from a third party.

**Why this priority**: Type carries as much of a brand as colour does, and without it two themes can still
look like the same product. It ranks with US-3 because a theme is complete without it.

**Independent Test**: Write a theme that sets `--font-sans` and `--font-heading`. Load a page and read the
computed font of body text, the page title, a card title and a sidebar title.

**Acceptance Scenarios**:

1. **Given** a theme that sets the body, serif or monospace font, **When** a page is loaded, **Then** the
   text each one names renders in that font.
2. **Given** a theme that sets a heading font, **When** a page is loaded, **Then** every heading and
   component title renders in it, and body text does not.
3. **Given** a theme that sets no heading font, **When** a page is loaded, **Then** each heading renders in
   the font it inherits, as it did before the heading font existed.
4. **Given** a heading carrying a font utility of its own, **When** a theme sets a heading font, **Then**
   the utility still wins.

---

### User Story 8 - Give a theme a line colour (Priority: P3)

A developer wants the default buttons and the borders in their theme to be a colour they chose. They add
one optional line colour beside the base colours. Every default button, border and rule the package draws
takes it, on any of the three surfaces.

**Why this priority**: Each base colour vanishes on its own surface, so the default button and the
borders need a colour that shows on all three. A theme gets a working one without doing anything, so
setting it refines a theme a project has already written, as with US-6.

**Independent Test**: Set the line colour in a theme. Load a page and read the computed fill of a default
button, and the border colour of the sidebar and of a rule.

**Acceptance Scenarios**:

1. **Given** a theme with a line colour, **When** a page draws a default button, a sidebar edge or a rule,
   **Then** each renders in that colour, whichever surface it sits on.
2. **Given** a theme with no line colour, **When** a page is loaded, **Then** those are drawn in a colour
   worked out from `base-300` and the base text colour, distinct from all three surfaces.
3. **Given** a region that sets its own surfaces and no line colour, **When** a default button is drawn
   inside it, **Then** the colour is worked out from the region's surfaces.
4. **Given** a theme with a line colour, **When** an element sits inside a part of the page with a
   different theme, **Then** it uses that theme's colours and not the page theme's line colour.
5. **Given** a button or an alert with a colour variant, **When** a theme sets a line colour, **Then** it
   keeps its colour.

---

### User Story 9 - Show a theme under a name of the project's choosing (Priority: P3)

A developer names their themes in CSS as `open-language-dark` and `open-language-light`, and their
visitors should read "Dark" and "Light". They declare each offered theme as a name and a label, the way
Django's own `choices` are written. The switcher shows the label and applies the name.

**Why this priority**: A theme's name is how the stylesheet finds it, so it is often not something to
show a visitor. A project can run a switcher without labels, so this refines a switcher the project has
already set up, as with US-6.

**Independent Test**: Declare one theme as a name and one as a name and label, open the switcher, and
confirm each entry shows the right text, and that selecting each applies its name.

**Acceptance Scenarios**:

1. **Given** a theme declared as a name and a label, **When** a visitor opens the theme switcher,
   **Then** it shows the label, and selecting it applies the name.
2. **Given** a theme declared as a name alone, **When** a visitor opens the theme switcher, **Then** it
   shows the name as written.
3. **Given** a list that mixes names and name-and-label pairs, **When** a visitor opens the theme
   switcher, **Then** every entry is shown in the order declared.
4. **Given** a label that is a lazy translation, **When** the switcher is drawn, **Then** it shows the
   label in the visitor's language.
5. **Given** a visitor whose stored theme is not among the names offered, **When** they load a page,
   **Then** the project's configured theme is applied, whatever the labels say.
6. **Given** an entry that is neither a name nor a pair of two items, **When** the project starts,
   **Then** a system check reports it as an error.

---

### Edge Cases

- A project names a theme that neither ships with the package nor is provided by the project itself. No
  block matches, the default theme stays applied, and the page renders normally. The package does not
  validate theme names, because a project's own theme is defined in a file the package never reads, so
  any check would either reject valid custom themes or demand a registration list.
- A project's declared switcher set contains a name that is not available. Same treatment: the entry is
  offered, selecting it changes nothing visible.
- A visitor's stored selection names a theme the project has since stopped offering, covered by US-2
  scenario 5.
- A project already overrides the base template to set the theme by hand. That override must keep
  working, since it is the documented route today.
- A project sets a theme and also loads its own theme file using the same name, intending to replace a
  prebuilt theme's colours. The project's file wins, per US-3 scenario 3.
- A visitor has JavaScript disabled. The configured theme must still apply; only the switching is lost.
- A project offers only one theme: its dark theme is its default theme and it declares no set, or its
  declared set names only the default. The packaged switcher is not shown, because there is no other
  theme to switch to.

## Requirements *(mandatory)*

### Functional Requirements

**Shipping and applying a theme**

- **FR-001**: The package MUST include the theme definitions for every prebuilt theme the design system
  publishes, served from the package's own static files.
- **FR-002**: No page MUST request a theme definition from a host outside the project at page load.
  *(Narrowed 2026-08-13 during planning, from "a theme definition or stylesheet". The wider wording
  was violated on arrival by the icon font the base template already loads from a third party, which
  the approved scope excludes and which is recorded in `decisions.md` as its own change. Narrowing
  restores the requirement to what the gate approved rather than widening the feature.)*
- **FR-003**: A project MUST be able to set the theme that applies through the package's configuration
  dictionary, without overriding any packaged template.
- **FR-004**: Applying a prebuilt theme MUST NOT require any front-end build tooling.
- **FR-005**: The configured theme MUST be applied before the page is first painted.
- **FR-006**: When a project sets no theme, the applied theme and the switcher's behaviour MUST be
  unchanged from the release preceding this feature.

**Choosing a theme at runtime**

- **FR-007**: A project MUST be able to declare which themes the packaged theme switcher offers.
- **FR-008**: The switcher MUST offer exactly the declared set.
- **FR-009**: A visitor's selection MUST persist across page loads and across pages within the
  application.
- **FR-010**: When a visitor's stored selection is not among the themes the project offers, the project's
  configured theme MUST be applied instead.
- **FR-043**: Each theme the switcher offers MUST be declarable as a name or as a `(name, label)` pair,
  and a list MAY mix the two. The switcher MUST show the label, or the name as written when there is no
  label, and MUST apply the name.
- **FR-044**: A label MAY be a lazy translation. A stored selection MUST be checked against the names,
  never the labels.
- **FR-045**: A theme entry that is neither a name nor a pair of two items MUST be reported as an error
  when the project starts.

**A project's own theme**

- **FR-011**: A project MUST be able to apply a theme it wrote itself, loaded from its own static files,
  without overriding a packaged template and without any build tooling.
- **FR-012**: A project's own theme MUST take effect over a packaged theme of the same name regardless of
  the order in which the stylesheets are loaded.
- **FR-013**: A project's own theme MUST be selectable through the same configuration as a prebuilt one,
  both as the applied theme and as a member of the switcher's set.

**Unresolvable names**

- **FR-014**: A theme name that matches nothing MUST leave the default theme applied and the page
  rendering normally. The package MUST NOT validate theme names.

**Documentation**

- **FR-015**: The documentation MUST list every variable a theme may define and state what each one
  controls.
- **FR-016**: The documentation MUST explain that a theme is a block of CSS custom properties applied at
  runtime, requiring no build step, and that the design system's theme plugin syntax emits exactly those
  properties rather than deriving any of them.
- **FR-017**: The documentation MUST explain why a project's own theme overrides a packaged one
  independently of load order.
- **FR-018**: The documentation MUST carry a worked example that takes a reader from an empty file to a
  rendering custom theme, with no step omitted.
- **FR-019**: The documentation MUST no longer instruct readers to load theme CSS from a third-party host.
- **FR-020**: The documentation MUST state that a theme name which matches nothing falls through to the
  default theme without an error, so a reader whose theme does not appear knows where to look.
- **FR-021**: `CONTEXT.md` MUST define *theme* as a domain term, since the vocabulary is currently absent
  from the glossary.

- **FR-022**: The header and the mobile dock MUST paint their background from the page's background
  property and their text from the theme's base text colour.
- **FR-023**: The sidebar and its header and footer strips MUST paint their background from `base-300`
  and their text from the theme's base text colour.
- **FR-024**: The header, the mobile dock, the sidebar and the sidebar's header and footer strips MUST
  each carry a class of their own that a stylesheet can select on, kept when a project replaces the
  region's background class.
- **FR-025**: A dropdown panel MUST take its text colour from the theme properties in force where it
  sits, as its surface does.
- **FR-026**: The documentation MUST name each region's class and the properties it paints from, and show
  how a theme recolours one.

**Following the device**

- **FR-027**: The package MUST offer one button that steps through the configured default theme, the
  configured dark theme and automatic, whatever set the switcher offers.
- **FR-028**: On automatic, the configured dark theme MUST apply while the device asks for a dark
  appearance and the configured default otherwise, before first paint and while the page is open.
- **FR-029**: A visitor who has never chosen MUST keep the configured default theme.

**Text values and fonts**

- **FR-030**: A theme MUST be able to set an optional text value for each of primary, secondary and
  accent, read where the colour is drawn as text, with no theme-specific selector.
- **FR-031**: Without a text value, every use of the colour MUST render the fill, unchanged from the
  release preceding this feature.
- **FR-032**: A theme's text value MUST NOT reach a part of the page that carries a different theme.
- **FR-033**: A theme MUST be able to set the body, serif and monospace fonts through the properties the
  documentation lists.
- **FR-034**: A theme MUST be able to set a heading font, applied in one place to headings and component
  titles, including every heading the shell draws. Without one, each heading MUST keep the font it inherits.
- **FR-035**: The packaged stylesheet MUST add no request to a third party for a theme's text values or
  fonts, and the documentation MUST explain how to serve a theme's font files locally.

**Surfaces and the line colour**

- **FR-036**: Each base colour MUST keep one meaning in every template the package ships: `base-100` is
  raised, `base-200` is the page and `base-300` is sunk.
- **FR-037**: The page's background property MUST default to `base-200`, and a theme MUST be able to
  replace it with no other change.
- **FR-038**: On any theme, a default button and a default alert MUST differ from all three base colours,
  and a button or an alert with a colour variant MUST render unchanged.
- **FR-039**: A theme MUST be able to set an optional line colour, read by the default button and by the
  package's borders and rules.
- **FR-040**: With no line colour set, the colour MUST be worked out from `base-300` and the base text
  colour in force where it is read.
- **FR-041**: A theme's line colour MUST NOT reach a part of the page that carries a different theme.
- **FR-042**: The documentation MUST state each base colour's meaning, the line colour, and how a theme
  moves the page.

### Requirement to story mapping

| Story | Requirements |
|---|---|
| US-1 — Apply a prebuilt theme by configuration | FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-014, FR-019, FR-020 |
| US-2 — Let visitors choose from the themes a project offers | FR-007, FR-008, FR-009, FR-010 |
| US-3 — Write and apply a theme of your own | FR-011, FR-012, FR-013, FR-015, FR-016, FR-017, FR-018, FR-021 |
| US-4 — Colour the header, the dock and the sidebar from a theme | FR-022, FR-023, FR-024, FR-025, FR-026, FR-036, FR-037 |
| US-5 — Follow the device's light or dark setting | FR-027, FR-028, FR-029 |
| US-6 — Give a brand colour a separate text value | FR-015, FR-030, FR-031, FR-032 |
| US-7 — Set a theme's fonts | FR-015, FR-033, FR-034, FR-035 |
| US-8 — Give a theme a line colour | FR-015, FR-038, FR-039, FR-040, FR-041, FR-042 |
| US-9 — Show a theme under a name of the project's choosing | FR-043, FR-044, FR-045 |

### Key Entities

- **Theme**: A named set of colour, type family, corner radius, border width and depth values that the packaged
  components read at render time. Applied to the whole document at once. A theme carries no structure or
  layout, which is why changing one never requires a template change. Themes come from two places: those
  shipped with the package, and those a project writes for itself.
- **Offered set**: The themes a project chooses to present to its visitors through the switcher. A subset
  of what is available, declared by the project, and independent of which theme applies by default.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A project changes one configuration value, reloads, and the application renders in a
  different prebuilt theme, on a machine with no front-end build tooling installed.
- **SC-002**: Loading any page of the demo application issues zero requests to hosts outside the project
  for a theme definition.
- **SC-003**: The compressed stylesheet payload a project downloads grows by no more than 12 KB against
  the release preceding this feature.
- **SC-004**: A visitor selects a theme, reloads, and navigates to a second page, and the selected theme
  is applied on both.
- **SC-005**: A developer following the custom theme documentation reaches a rendering custom theme from
  an empty file without editing a packaged template, installing build tooling, or consulting a source
  outside the documentation.
- **SC-006**: A project that upgrades and changes no configuration sees the same theme and the same
  switcher behaviour as before.
- **SC-007**: Every variable a theme may define appears in the documentation with a description, checked
  against the shipped theme definitions rather than by hand.
- **SC-008**: Naming a theme that matches nothing leaves the application rendering in its default theme,
  with no error raised and no unstyled page.

## Assumptions

- The applied theme is chosen per browser, not per user account. Selection persists in browser storage,
  which is how the switcher already works. Tying a theme to a signed-in user's profile is a separate
  feature and stays out of scope.
- The operating system's light or dark preference is not consulted. The package does not honour it today,
  and changing that would alter behaviour for every existing project. It stays out of scope here.
- The package's own default theme, and whether it meets contrast requirements, is settled by R18's
  predecessor R11 (issue #136) rather than here. This feature must not change which theme applies when a
  project configures nothing, so the two do not collide.
- Which prebuilt themes exist is the design system's decision, not the package's. The package ships what
  the pinned version publishes and does not curate the list.
- A project loading its own theme file is doing so through the existing mechanism for adding a stylesheet
  to the page. This feature does not introduce a new asset pipeline.
- Guidance on where theming stops and component overrides take over, named in R18's deliverables, is
  documentation this feature writes. It does not imply any new override mechanism.

## Clarifications

### Session 2026-08-13

- **Q: When a project configures no theme, should the shipped themes change what applies?**
  A: No. The applied theme with no configuration is unchanged from the preceding release (FR-006,
  SC-006). An upgrading project keeps the theme it had. Which theme *should* be the default,
  and whether it meets the contrast bar, is R11's question and is deliberately not reopened here.

- **Q: Does the switcher offer all shipped themes by default, or stay at light and dark?**
  A: Light and dark, unchanged, until a project declares a set (FR-006, FR-008). Presenting thirty-five
  themes to the visitors of every upgrading project would be a visible behaviour change nobody asked for,
  and the offered set is a product decision that belongs to the project, not the package.

- **Q: What happens when a configured theme name is not available?**
  A: Nothing. The name is applied, no theme block matches it, and the default theme stays in effect
  (FR-014, FR-020, SC-008). *Revised 2026-08-13 on the maintainer's ruling at the Spec gate; the original
  answer required a start-up error.* The check cannot be built honestly: a project's own theme is a
  block of custom properties in a CSS file the package never reads, so the package has no way to know
  whether a name will resolve. Validating against the shipped set alone would reject every custom theme,
  and the alternative is a registration list, which is configuration a project has to keep in step with
  its own stylesheet for no benefit. Silent fall-through is also benign rather than broken: the default
  theme is bound to `:where(:root)` at zero specificity, so an unmatched name renders the default rather
  than an unstyled page. The documentation carries the behaviour instead, so a developer whose theme does
  not appear knows where to look.

- **Q: Is a project's own theme required to work without a build step, or may it require one?**
  A: Without one (FR-011). A theme is a block of custom properties that the browser reads at runtime, and
  the design system's plugin syntax is a pass-through that emits the same properties rather than computing
  anything. There is no build-time step to require, so requiring one would be an artificial restriction
  and would make G8 conditional on G6 being given up.

- **Q: Does a project's own theme need to load after the packaged stylesheet to take effect?**
  A: No, and the documentation must say why (FR-012, FR-017). The packaged theme definitions sit inside a
  cascade layer while a project's plain theme file does not, and unlayered rules beat layered ones
  regardless of source order. A reader who does not know this will reasonably assume load order matters
  and will write fragile ordering into their templates.

- **Q: How much larger may the download get?**
  A: No more than 12 KB compressed (SC-003). The measured cost of every prebuilt theme is about 5 KB
  compressed, because themes are variable declarations and add no component or utility rules. The bound
  exists so that a later change which does add rules is caught rather than absorbed.
