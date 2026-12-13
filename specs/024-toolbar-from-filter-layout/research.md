# Research: Toolbar from the filter form's layout (FS-024)

Read against `main` at `5d032d5e` with django-mvp-forms 0.12.0 installed.

## Assumptions checked

- **A filterset's form can carry a crispy helper and layout.** A `FilterSet` whose `Meta.form` sets `self.helper = FormHelper()` with a `Layout` in `__init__` exposes it on `filterset.form.helper.layout`, with the layout objects in `layout.fields`.
- **Both layout objects report the fields they hold.** django-mvp-forms 0.12.0 ships `ToolbarItem`, the base class of `ToolbarInline` and `ToolbarDropdown`, with `held_names(form)`. `held_names` leaves out names the form lacks, so it cannot be used to find a misspelt name: `Layout.get_field_names()` returns a crispy `Pointer` for every name the layout holds, at any depth, whether the form has it or not; the name is `pointer.name`, as `held_names` reads it.
- **One layout object can be drawn on its own.** `FormHelper().render_layout(form, context, TEMPLATE_PACK)` with `helper.layout = Layout(item)` draws one object with no `<form>` around it. This is how django-mvp-forms' own `<c-toolbar-inline>` draws its fields. Tried on the demo's `ProductFilter`: `ToolbarInline("is_featured")`, `ToolbarDropdown("status")`, `ToolbarDropdown("category", "priority", label="More")` and `Fieldset("Price", "price")` each draw as expected.
- **A toolbar field in error shows it where it is drawn.** With `status=zzz` in the request, the Status dropdown's button carries `btn-error` and its panel the message; an inline field in error is drawn in error with its message under the control (django-mvp-forms). FR-011 needs nothing from this package beyond drawing the bound form.
- **Panel fields join the toolbar's form by attribute.** `get_context_data()` sets `form="filterForm"` on each panel field's widget (`mvp/views/list.py`), so fields drawn in the panel through a layout instead of one by one still submit with the toolbar's form, as long as the attribute is set before the layout is drawn.
- **A `BooleanFilter` in a `ToolbarInline` is drawn as the pack draws a null boolean: a select of Unknown, Yes and No.** The toolbar's switch today is this package's own drawing. A layout that wants a switch states it, as anywhere else in a layout. The demo keeps its "Featured only" a select inline; nothing in the spec asks for the switch.
- **The toolbar dropdown's panel is a popover**, drawn in the top layer, so `overflow-x: auto` on the scroller does not cut it off. Today's compact choice menus (`<c-mvp.dropdown>`) are positioned by Floating UI with `position: fixed` and are not cut off either. Both were checked in a browser on the prototype.

## Planning notes, answered

**Two layout objects decide what goes where.** Adopted. The two objects are django-mvp-forms' `ToolbarInline` and `ToolbarDropdown`, both `ToolbarItem`s. The list view loops over the top level of the layout once: a `ToolbarItem` is a toolbar item, in order; everything else is the panel's, in order; a filterset field the layout never names follows in the panel.

**The inline object may do more than mark placement.** Adopted, in django-mvp-forms: `ToolbarInline` draws its fields with no label above them (the label stays the accessible name) and no help text. Nothing more is needed here.

**Where the logic lives is open.** Settled as: placement in the list view (`FilterContextMixin`, which already decides toolbar against panel), drawing in django-mvp-forms' layout objects, and one template tag in this package that draws a piece of a layout against the filter form. The view never draws markup.

**A layout on the filter form is the recommended way.** Adopted. The list pages guide leads with the layout, `toolbar_filters` becomes the deprecated fallback, and the demo's product list uses a layout. The blanket rule of the dropped `prototype-toolbar-dropdown-filters` branch is not used.

**The toolbar's layout comes from a prototype.** Adopted. The rows, `<c-mvp.scroller>`, More and the collapsible row are ported from `prototype-toolbar-row`, with the three changes agreed since (no wrap on the scroller, collapsible by default, no filter row when every filter is in the panel).

## The prototype

From `PROTOTYPE.md` and the branch's diff:

- `<c-mvp.scroller>`: the markup and the styles carry across unchanged except the `wrap` prop and its rule, which go. The inline `<style>` and `<script>` move to the package's stylesheet (`mvp/tailwind/`) and the bundled script (`assets/js/`), so the component writes a single `<div>`. The `request.mvp_scroller_assets` guard goes with them.
- The toolbar's row rules (`.mvp-list-toolbar-bare` and its children) move from the inline `<style>` in `cotton/mvp/page/list/toolbar.html` to the package stylesheet, with the same values. The `md` breakpoint is 48rem.
- The row's show/hide button moves its inline `onclick` into `list_view.js`, keyed on a data attribute, as the multichoice dropdown already is.
- More is `<c-mvp.page.side.toggle>` with `text="More"` and no icon, as in the prototype. It already hides itself while the panel is a column beside the list.
- Faked in the prototype and built here: the styles and script inline, the scroller writing its style block per page, no tests.
- `toolbar_wrap` in the prototype set the scroller's `wrap`. Here it draws a plain wrapping row (`flex flex-wrap`) in place of the scroller.
- The prototype's playground preset "Many in the toolbar" names eight fields in `toolbar_filters`. Here the presets are layouts.

## Architecture

- **Which layout.** `get_filter_layout(filterset)`: the form helper's `layout` when the form has a helper with one, else the view's `filter_layout`, else `None`. `None` keeps today's behaviour, driven by `toolbar_filters`.
- **Placement.** `get_filter_placement(filterset, layout)` returns the toolbar items and the panel's layout. Search and sort fields are taken out of every piece, so they are drawn once, in their fixed places. A toolbar object left holding nothing is dropped. Unmentioned fields are appended to the panel's layout as plain names.
- **Errors.** A name the layout holds that the form lacks, or a field held by two toolbar objects, or held by a toolbar object and also named in the panel's part, raises `ImproperlyConfigured` naming the view, the field and the reason. A name in `dropped_filters` is skipped, as `toolbar_filters` skips it.
- **Removing a field from a copy of a layout.** A deep copy of the object, with the name removed from every `fields` list at any depth. crispy's layout objects all keep their children in `fields`.
- **Drawing.** A template tag in `mvp/templatetags/mvp.py`, `{% mvp_filter_layout layout form %}`, wraps the layout piece in a `FormHelper` and calls `render_layout` with the template's context, as django-mvp-forms' own toolbar component does.
- **Deprecation.** `warnings.warn(..., MVPDeprecationWarning)` (`mvp/warnings.py`) from `get_context_data()` when `toolbar_filters` is non-empty, with one message for a view with a layout (ignored) and one for a view without (use the layout objects).
- **Applying inline fields.** `list_view.js` listens for `change` inside `.mvp-toolbar-inline` in the filter form and submits the form, except for text-like inputs (text, search, number, email, url, tel), which apply on Enter through the form's hidden submit button.
- **The scroller's fades.** Scroll-driven animations where the browser has them; elsewhere a script sets `--fade-start` and `--fade-end` on scroll, resize, load and every htmx settle.
- **No migrations, no new dependency** beyond the django-mvp-forms floor.

## What already exists

| Piece | Stopped at | Found |
|---|---|---|
| The two layout objects and their field names | an installed package | django-mvp-forms 0.12.0 `ToolbarInline`, `ToolbarDropdown`, `ToolbarItem.held_names` |
| Drawing one layout piece without a form tag | an installed package | crispy `FormHelper.render_layout` |
| Every name in a layout | an installed package | crispy `LayoutObject.get_field_names` |
| Toolbar against panel, applied counts, chips, clear URLs | this repo | `FilterContextMixin` in `mvp/views/list.py` |
| The panel's button and More | this repo | `<c-mvp.page.side.toggle>` |
| Submitting a multi-value field when focus leaves it | this repo | `mvp/static/js/list_view.js` |
| Submitting an inline field on change | new code | a `change` listener in `list_view.js` |
| The toolbar's row rules | new code | `mvp/tailwind/list_toolbar.css`, ported from the prototype's inline style |
| A row that scrolls with no scroll bar | new code | `<c-mvp.scroller>`, ported from the prototype |
| The fades where scroll-driven animations are missing | new code | a short script in the bundle, ported from the prototype |
| The show/hide button of the filter row | new code | a handler in `list_view.js`, ported from the prototype's `onclick` |
| `get_filter_layout`, `get_filter_placement`, the copy without a field | new code | `FilterContextMixin` |
| The template tag | new code | `mvp/templatetags/mvp.py` |
