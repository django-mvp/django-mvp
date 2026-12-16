# FS-023: Page playgrounds

**Feature Branch**: `023-page-playgrounds`
**Created**: 2026-12-10
**Input**: https://github.com/django-mvp/django-mvp/issues/847

**Serves**: G9 (Documentation and a demo application that show every component in use), G12 (A hosted demo where the components can be browsed and copied without installing anything), G3 (A short path from a Django model to a working set of pages, configured declaratively rather than written by hand)

A playground is a django-mvp view with a **Configure** button. The button opens a panel listing the view's settings: its title, eyebrow, lead, title layout, info button and size, and whatever settings of its own the developer adds, such as rows per page or which filters it shows. Each change redraws the page under the open panel. The panel shows the Python for the view as configured, and a link that reproduces the configuration.

A developer makes a page a playground by adding `PlaygroundMixin` and a settings form. The settings are Django form fields of four kinds (`Choice`, `Toggle`, `Text` and `Number`), each aimed at the setting it changes. `PageSettings` is a ready-made form with the settings every page has. Playgrounds are meant for documentation: a package's demo site or a project's pattern library. The documentation warns against them on a production site.

The look of the panel and the button is the one agreed on the `prototype-demo-configurator` branch, described in its `PROTOTYPE.md` and recorded in https://github.com/django-mvp/django-mvp/issues/845.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A developer gives a view a Configure panel (Priority: P1) — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/853 (v0.49.0)

Issue: https://github.com/django-mvp/django-mvp/issues/854

The developer writes a settings form, a subclass of `PageSettings` or of `PlaygroundForm`, and adds `PlaygroundMixin` to an existing django-mvp view with `playground_form_class` naming that form. Each field is a `Choice`, `Toggle`, `Text` or `Number`. By default a field changes the view attribute of its own name. It can instead change another attribute (`attribute=`), one key of a dict attribute (`key=`, with `drops=` for keys it replaces), several attributes at once from a preset (`attributes=True`), a template context variable (`context=`), or nothing on the view, keeping the value for the view to read itself (`attribute=False`). `values=` maps what the form sends to the Python value the view gets. The form's `sections` group the fields under headings. The developer can put a badge beside some choices, such as a record count, by overriding `get_playground_badges()`. The page gains a Configure button and panel with no template of the developer's own.

**Why this priority**: Nothing else in the feature exists without it. It is also what other packages built on django-mvp use for their own demos.

**Independent Test**: Add the mixin and a form to a test view of each kind (a basic page, a list, a form, a detail page and a delete page), request each page, and check that the panel lists the form's fields, each filled with what the page draws, and that sending a value changes what the page draws.

**Acceptance Scenarios**:

1. **Given** a view with `PlaygroundMixin` and `playground_form_class` set, **When** its page is requested, **Then** the page carries a Configure button and a closed panel holding the form's fields, grouped by its `sections`, with any field in no section in a last group of its own.
2. **Given** a view with `PlaygroundMixin` and no `playground_form_class`, or a view without the mixin, **When** its page is requested, **Then** it draws no Configure button and no panel, and the page is drawn exactly as without the mixin.
3. **Given** a settings form that subclasses `PageSettings`, **When** the page is requested, **Then** the panel offers the page title settings (hide the title, eyebrow, title, lead, title layout, info button) and the page size, and the size field offers every size `PageWidth` has.
4. **Given** a field named after a view attribute, **When** the page is requested without any value sent, **Then** the field is filled with what the page draws, worked out by the view's getter where it has one (`get_page_title()`, `get_page_title_layout()` and the like), so a list's title falls back to its model's plural name and a title layout comes from `MVP_CONFIG` exactly as on the page.
5. **Given** a field whose name is not an attribute of the view and which names no other target, **When** a value is sent, **Then** the view is left unchanged and the value is available to the view's own code in `self.playground`. The same holds for `attribute=False`.
6. **Given** two fields aimed at different keys of one dict attribute (`key=`), **When** values are sent for both, **Then** the view's dict holds both, keys named in `drops=` are taken out, and the dict's other keys are kept.
7. **Given** a `Choice` with `attributes=True` whose values are presets of several attributes, **When** a preset is chosen, **Then** every attribute in it is set on the view.
8. **Given** a field with `context="name"`, **When** a value is sent, **Then** the template context holds that value under `name`, and no view attribute changes.
9. **Given** a `Choice` with `values=`, **When** a value is sent, **Then** the view gets the Python value it maps to, which can be `None`, a number, an enum member, a list, a dict or a class.
10. **Given** a `Toggle` with `values=(off, on)`, **When** it is switched, **Then** the view gets the off or on value rather than `False` or `True`.
11. **Given** a value the field refuses (a choice it does not offer, a number below its minimum), **When** it is sent, **Then** that setting is left to the view and the page draws as it would without it.
12. **Given** a view that overrides `get_playground_badges()`, **When** the panel is drawn, **Then** each choice it names carries its badge and the others carry none.
13. **Given** a settings form with `Choice` fields of few short options and of many or long ones, **When** the panel is drawn, **Then** the first are offered as a group of buttons and the second as a menu, each exposed to assistive technology as one labelled choice among several, and every `Toggle` as a switch.
14. **Given** a view whose own text for the info button is empty, **When** the reader switches the info button on, **Then** the page shows the info button with the text the settings form declares for it. **Given** a view with text of its own, **Then** the switch starts on and that text is shown.

---

### User Story 2 - A reader configures the page and watches it redraw (Priority: P2) — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/853 (v0.49.0)

Issue: https://github.com/django-mvp/django-mvp/issues/855

A person reading the docs or demo opens Configure, changes a setting, and sees the page redraw under the open panel with nothing else moving. They type a title, switch the title off, pick another layout or size, or set how many rows a list shows, and each change shows at once. They close the panel by its close button, by Escape or by clicking outside it, and Reset returns the page to the view's own settings.

**Why this priority**: The panel is only worth having if a change shows without a page load, and if a reader can always get back to where they started.

**Independent Test**: In a browser, open a test playground, change one field of each kind, and check that the page redraws with the panel still open and the focus on the control that was changed. Then Reset, and check that the page and the panel are back to the view's own settings.

**Acceptance Scenarios**:

1. **Given** the panel open, **When** the reader changes a switch, a choice or a number, **Then** the page under it redraws with the new value and the panel stays open with the focus on that control. **When** they type in a text field, **Then** the page redraws once they stop typing.
2. **Given** a text field emptied by the reader, **When** the page redraws, **Then** the page draws that part empty rather than falling back to the view's own text. An emptied list title gives no title text, not the model's plural name. Whether an empty title still draws a title element is https://github.com/django-mvp/django-mvp/issues/850's.
3. **Given** "hide the title" switched on, **When** the page redraws, **Then** the page is drawn with `page_title = False`, whatever the title field holds.
4. **Given** a change, **When** the page redraws, **Then** the panel's count of changed settings and the count on the Configure button are updated, and assistive technology is told that the page has been updated.
5. **Given** a value set back to the view's own, **When** the page redraws, **Then** it no longer counts as changed.
6. **Given** a setting whose page needs a script or stylesheet the current page has not loaded, **When** it is chosen, **Then** the page loads in full at the configured address and the panel opens again.
7. **Given** the panel open, **When** the reader presses Escape, clicks outside the panel or uses its close button, **Then** the panel closes, nothing changes, and the page behind is not moved or resized while it is open or after.
8. **Given** a phone-sized screen, **When** the panel opens, **Then** it rises from the foot of the screen and dragging it down closes it. **Given** a wide screen, **Then** it stands at the inline end of the screen.
9. **Given** the panel left open, **When** the reader follows a link to another playground or reloads, **Then** the panel is open there too. **Given** it left closed, **Then** it stays closed.
10. **Given** changed settings, **When** the reader uses Reset, **Then** the page is drawn with the view's own settings, every field shows the view's own value, the count reads none, and the kept configuration for that page is cleared.
11. **Given** changed settings, **When** the reader uses the page's own search, filters, sorting or pager, which drop the address's query, **Then** the configuration is kept.
12. **Given** a playground on a site with no session support, **When** the reader changes settings, **Then** the page still redraws and the address still carries them. Only keeping them across the page's own links is lost.

---

### User Story 3 - A reader takes a configuration away (Priority: P3) — **delivered**

Delivered in https://github.com/django-mvp/django-mvp/pull/853 (v0.49.0)

Issue: https://github.com/django-mvp/django-mvp/issues/856

Having configured a page, the reader copies a link that opens the page exactly as configured, to share it or put it in their own docs. Or they copy the Python of the view as configured, from "In your view", and paste it into their own project.

**Why this priority**: It turns the playground from something to look at into a way to get a working view. It depends on Story 2.

**Independent Test**: Configure a test playground, open the copied link in a fresh session and compare the page with the configured one. Then paste the shown code into a module as a view and compare its page with the configured playground's.

**Acceptance Scenarios**:

1. **Given** a configuration, **When** the page redraws, **Then** the browser's address carries every value that differs from the view's own, and nothing for values that match it, under a prefix that never meets the page's own parameters (`page`, `q`, filters).
2. **Given** the reader uses Copy link, **When** the link is opened in a new browser session, **Then** the page is drawn with that configuration and the panel's fields and count show it.
3. **Given** a link with no playground values, opened in a new browser session, **Then** the page is drawn with the view's own settings. **Given** a link carrying values, **Then** they replace whatever the session kept.
4. **Given** a configuration, **When** the reader opens "In your view", **Then** it shows a Python class, named after the view and based on the django-mvp view it extends, setting each changed attribute, with the import lines the code needs. Values the view keeps for itself (`attribute=False`) are not in it, and no changes shows a class with nothing to change.
5. **Given** that code pasted into a module of a project with django-mvp installed, **When** the view is routed and requested, **Then** its page draws as the configured playground's does.
6. **Given** fields sharing one dict attribute, **When** the code is shown, **Then** that attribute is written once, as the whole dict.
7. **Given** an emptied text field, **When** the code is shown, **Then** it overrides the attribute's getter to return nothing, because setting the attribute to empty would fall back to the view's own text.
8. **Given** a field aimed at a context variable, **When** the code is shown, **Then** it puts that variable in the view's context in code that runs.
9. **Given** translatable text in a value, **When** the code is shown, **Then** it is written as text marked for translation.
10. **Given** the reader uses the code's Copy button, **When** they paste, **Then** they get exactly the code shown.

### Edge Cases

Checked against `main` on 2026-12-10, where they describe what the existing code does.

- A list view's `get_page_title()` returns the model's plural name when `page_title` is empty (`mvp/views/list.py`), and an edit page's `get_page_title()` returns an empty string when `page_title` is empty and otherwise applies `%` formatting with the model's `verbose_name` (`mvp/views/edit.py`). The title field starts at that derived title, and an emptied field still gives no title text (US-2, scenario 2). On `main` an empty title still draws the title component with no text (`mvp/templates/page_view.html`, `cotton/mvp/page/title/index.html`).
- A title layout left unset comes from `MVP_CONFIG["page_title"]["layout"]`, one name or one per `page_type` (`mvp/views/base.py`, `get_page_title_layout()`). The layout field starts at that name.
- A `page_info` with no `text` means no info button is drawn (`mvp/views/base.py`, `get_page_info()`). The info switch starts off.
- A view whose getter needs something the view has not set up yet when the own value is read: the field starts at its first option or empty rather than failing the page.
- A getter overridden by the developer to work out a value from the request or the object: the field starts at what that getter returns, and a value the reader sends still wins.
- Two playgrounds on different addresses keep their configurations apart. One view on one address has one configuration per browser session.
- `?set-reset` together with other values: reset wins.
- A repeated value in the address: the last one counts.
- The hidden title's breadcrumb and a falsy title drawing no title element are owned by https://github.com/django-mvp/django-mvp/issues/850. This feature sends `page_title = False`; what the page draws for it is that issue's.

## Requirements *(mandatory)*

### Functional Requirements

**For the developer (US-1)**

- **FR-001**: `mvp.playground` MUST export `PlaygroundMixin`, `PlaygroundForm`, `PageSettings`, `Choice`, `Toggle`, `Text`, `Number`, `TITLE_LAYOUTS` and `PAGE_WIDTHS` as public names.
- **FR-002**: `PlaygroundMixin` MUST work with every django-mvp view (`MVPTemplateView`, `MVPListView`, `MVPCreateView`, `MVPUpdateView`, `MVPDetailView`, `MVPDeleteView`) when placed before the view among its bases, and MUST change nothing about a view whose `playground_form_class` is unset.
- **FR-003**: Each field MUST aim at exactly one target: the attribute of its own name when the view has one (the default), another attribute (`attribute=`), one key of a dict attribute (`key=`, `drops=`), several attributes from a preset (`attributes=True`), a context variable (`context=`), or the view's own code through `self.playground` (`attribute=False`, or a name the view lacks).
- **FR-004**: Values sent MUST be validated by their field and applied to the view before the view reads its settings. A value the field refuses MUST be ignored.
- **FR-005**: Each field's starting value MUST be what the page draws without the panel, read from the view's getter where one exists and from the attribute otherwise, without the reader's values in effect.
- **FR-006**: A `Text` value the reader sends, empty included, MUST be what the page draws, overriding the getter's own fallback. `page_title = False` from "hide the title" MUST likewise win over the getter and over the title field.
- **FR-007**: `PageSettings` MUST offer hide the title, eyebrow, title, lead, title layout (every shipped layout, `TITLE_LAYOUTS`), info button and page size (every size `PageWidth` has, `PAGE_WIDTHS`), in a page title section and a page section.
- **FR-008**: The info switch MUST start on when the view has its own info text and show that text when on. When the view has none, switching it on MUST show the text the settings form declares, which a subclass can replace.
- **FR-009**: `PlaygroundForm.sections` MUST group fields under headings, in order, with unplaced fields in a final group.
- **FR-010**: `get_playground_badges()` MUST let a view attach a badge to any choice of any field.
- **FR-011**: The panel MUST draw a `Toggle` as a switch, a `Choice` as a group of buttons when it has at most five options whose labels total at most 32 characters and as a menu otherwise, a `Number` as a number box and a `Text` as a text field or text area, each labelled for assistive technology.
- **FR-012**: The panel MUST be the Cotton component `<c-mvp.playground>` and the button `<c-mvp.playground.trigger>`, both drawn by `base.html` only on a playground's page, so a developer writes no template.
- **FR-013**: The panel's script MUST ship in the package's bundled script and its styles in the package's stylesheet, with nothing fetched at page load, and the `configure` and `code` icon names MUST be in the shipped icon pack.

**For the reader configuring the page (US-2)**

- **FR-014**: A change in the panel MUST redraw the page in place, without a full page load, keeping the panel open and the focus where it was. Text changes MUST be sent once the reader pauses.
- **FR-015**: The redraw MUST include the page's own scripts, and MUST fall back to a full load at the configured address when the new page needs a script or stylesheet the current one lacks.
- **FR-016**: After each redraw the panel's summary and the button's count MUST show how many settings differ from the view's own, and assistive technology MUST be told the page was updated.
- **FR-017**: The panel MUST be a modal dialog that closes on Escape, a click outside it and its close button, and MUST never move or resize the page behind it. On a phone-sized screen it MUST rise from the foot of the screen and close when dragged down. Where the two forms change over is the prototype's, carried across with its styles.
- **FR-018**: Whether the panel is open MUST be remembered for the browser tab, across page loads.
- **FR-019**: Reset MUST return the page and every field to the view's own settings and clear what is kept for that page.
- **FR-020**: The configuration MUST be kept per page in the session, so the page's own links and forms that drop the address's query keep it, and MUST still work from the address alone when the site has no session support.

**For the reader taking a configuration away (US-3)**

- **FR-021**: The address MUST carry, under the `set-` prefix, every value that differs from the view's own and nothing else, and MUST be updated in the browser on each redraw.
- **FR-022**: A request whose address carries playground values MUST use them over what the session kept. A request with none MUST use the session's.
- **FR-023**: Copy link MUST copy the full address of the current configuration.
- **FR-024**: "In your view" MUST show a Python class, named after the view (or `playground_class_name`) and based on the django-mvp view it extends, with its import lines, that first sets the settings the playground's own class declares (never `playground_*` ones), so the code runs as pasted, and then sets each changed value as the view needs it: one line per attribute, a dict attribute written once whole, a getter override for emptied text, context variables in code that runs, translatable text marked for translation, enums by member name and classes by name. Text MUST be written in double quotes. A changed value MUST replace the line of the same setting the class declares, so every setting is written once, with the value the page uses, and every setting MUST come before any method. Values kept for the view's own code MUST be left out.
- **FR-025**: The code MUST be valid Python that, pasted into a module, routed and requested, draws the page the playground draws.
- **FR-026**: The code's Copy button MUST copy exactly the code shown.

**Documentation (all stories)**

- **FR-027**: A documentation page MUST explain how to make a page a playground, every field and target with a working example, what the reader gets, and MUST warn against using playgrounds on a production site. It MUST be linked from the documentation index.

### Key Entities

- **Playground**: a django-mvp view with `PlaygroundMixin` and a settings form. It has a Configure button and panel.
- **Settings form**: a `PlaygroundForm`, often a `PageSettings` subclass, whose fields are the view's settings.
- **Setting**: one field of the settings form, of kind `Choice`, `Toggle`, `Text` or `Number`, aimed at one target on the view.
- **Configuration**: the values a reader has set that differ from the view's own. It is kept in the address and, per page, in the session. No model stores it.

## Success Criteria *(mandatory)*

Every criterion is measured on views this feature carries in its own test suite (a basic page, a list, a form, a detail page and a delete page, each a playground over `PageSettings` and a few settings of its own) and on the example in its documentation. None is measured on the demo's playgrounds, which https://github.com/django-mvp/django-mvp/issues/852 builds.

### Measurable Outcomes

- **SC-001**: An existing view becomes a playground by adding one mixin and one settings form class, with no template written: the documentation's example, run as a test view, draws the panel.
- **SC-002**: On each of the five test views, every `PageSettings` field starts filled with what the page draws without the panel, in 100% of cases.
- **SC-003**: For a field of each kind, a change redraws the page without a full page load, with the panel open and the focus on the changed control.
- **SC-004**: A copied link opened in a new browser session draws the same page as the configuration it was copied from, on every test view.
- **SC-005**: On every test view, the code shown for a configuration changing every `PageSettings` field, pasted into a module as a view, draws the same page content as the configured playground.
- **SC-006**: After Reset, each test view's page content is the same as with no configuration at all.
- **SC-007**: A view without the mixin, or with it and no settings form, renders the same as before this feature: the existing suite passes unchanged.
- **SC-008**: A playground page fetches nothing for the panel beyond the package's own bundled script and stylesheet.

## Clarifications

### Session 2026-12-10

- Q: Should a setting refuse playgrounds when `DEBUG` is off? → A: No. The documentation warns against production use. The hosted demo (G12) runs with `DEBUG` off, so a guard on it would switch off the very site the feature is for. See `decisions.md`.
- Q: What does the info switch show when the view has no info text of its own? → A: The text the settings form declares for it, which a subclass can replace. A view with its own text shows its own (FR-008).
- Q: How do context settings appear in the code? → A: As code that runs, not as a comment (FR-024).
- Q: What happens on a site without sessions? → A: The playground still works from the address. Only keeping a configuration across the page's own links is lost (FR-020, US-2 scenario 12).
- Q: Does a link with no playground values bring back the session's configuration? → A: Yes for an ordinary visit, which is what keeps the configuration across the page's own links. A link carrying values always replaces it (FR-022).

## Out of scope

- `PageWidth.FILL` (https://github.com/django-mvp/django-mvp/issues/848). The size field offers whatever sizes `PageWidth` has, so it gains Fill when that lands.
- Add at the end of a list's title row (https://github.com/django-mvp/django-mvp/issues/849).
- What a falsy title draws, and a hidden title's breadcrumb (https://github.com/django-mvp/django-mvp/issues/850).
- The lead's line length (https://github.com/django-mvp/django-mvp/issues/851).
- The demo's playgrounds, its sidebar, and the demo pages they replace (https://github.com/django-mvp/django-mvp/issues/852). This feature adds no demo page.
- Dropping the title layouts (https://github.com/django-mvp/django-mvp/issues/846). If it lands, the title layout setting leaves `PageSettings`.
- The Page layout demo page's own form, and django-mvp-tables' Configure dialog.
- A shell layout setting: it configures the whole app, not the page.

## Assumptions

- A playground is a documentation tool. Who may open it is the project's decision, made with its own URL configuration and login rules.
- A reader's configuration needs no storage beyond the address and the session.
- The panel's look, measured on the prototype, is carried across from its templates and styles rather than drawn again.
