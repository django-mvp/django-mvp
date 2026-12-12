# Research

## Assumptions checked

- **A filterset's form can carry a crispy helper and layout.** A `FilterSet` whose `Meta.form` sets `self.helper = FormHelper()` with a `Layout` in `__init__` exposes it on `filterset.form.helper.layout`, with the layout objects in `layout.fields`. Checked against the installed django-filter and django-crispy-forms on `main`.
- **`ToolbarDropdown` reports the fields it holds.** `ToolbarDropdown("status").held_names(form)` returns `["status"]` with django-mvp-forms 0.11.5. `ToolbarInline` does not exist yet: https://github.com/django-mvp/django-mvp-forms/issues/312 adds it with the same method.
- **Panel fields join the toolbar's form by attribute.** `get_context_data()` sets `form="filterForm"` on each panel field's widget (`mvp/views/list.py`), so fields drawn in the panel through a layout instead of one by one still submit with the toolbar's form, as long as the attribute is set before the layout is drawn.
