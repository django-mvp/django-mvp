# View building blocks

The concrete views (`MVPListView`, `MVPDetailView` and the rest, described in
[Views](../views.md)) are assembled from the classes on this page. Import one to build a view
of your own from Django's generic views, or to change what every MVP view does.

| Class | Module | What it gives a view |
| --- | --- | --- |
| `BaseTemplateNameMixin` | `mvp.views.base` | A packaged template to fall back to |
| `ModelInfoMixin` | `mvp.views.base` | The model the view works on, and its names in the context |
| `PageObjectMixin` | `mvp.views.detail` | The page's class and breadcrumbs for a view built around one object |
| `InlinesMixin` | `mvp.views.inline` | Related rows edited on the same page as their parent |
| `DeleteConfirmForm` | `mvp.forms` | The type-to-confirm form of the delete page |

## `BaseTemplateNameMixin`

Adds a last candidate to the template names a view tries. The view asks Django for its usual
names first, such as `shop/product_detail.html`, and then tries `base_template_name`. A project
that provides the first template gets it. A project that does not gets the packaged one.

- `base_template_name`: the fallback template. It is `None` in the mixin and a view must set it.
  A view that renders without one raises `ImproperlyConfigured`.

```python
from django.views.generic import DetailView

from mvp.views.base import BaseTemplateNameMixin


class ProductDetailView(BaseTemplateNameMixin, DetailView):
    model = Product
    base_template_name = "detail_view.html"
```

The packaged views set `detail_view.html`, `list_view.html`, `form_view.html` and
`delete_view.html`. A view with no `template_name`, such as `MVPFormView`, is left with the
fallback alone instead of raising.

## `ModelInfoMixin`

Finds the model a view works on and puts its names in the template context.

- `get_model_class()`: the model, taken from the first of these that gives one: `model`, the
  queryset, a `ModelForm` form class, the loaded `object`. It raises `ImproperlyConfigured`
  when none does. Override it to name the model yourself.
- `get_model_class_or_none()`: the same, returning `None` where `get_model_class()` would raise.
- `model_meta`: the model's `_meta`.
- `get_model_info()`: a dictionary with `verbose_name`, `verbose_name_plural`, `app_label` and
  `model_name`.

The context gets `model_info`, the dictionary above, or `None` on a view with no model.

## `PageObjectMixin`

`PageMixin` (see [Views](../views.md#page-basics)) with what a page about one object needs. It
builds on `CRUDDirectoryMixin`, which supplies the URLs of the model's list, detail, create,
update and delete pages (see [Detail pages and CRUD URLs](../views.md#detail-pages-and-crud-urls)).

- `list_view_title`: the text of the breadcrumb that links to the list. Empty by default, and
  then the model's plural name is used. `get_list_title()` returns it.
- `get_page_class()`: the page's class, with `<model_name>-page` added.
- `get_breadcrumbs()`: a step to the list, then the current page. The list step is left out on
  a view with no model. The current page is named by the page's title, or by the object when
  the title is hidden (`get_untitled_crumb()`), or "Create" when there is no object yet.

## `InlinesMixin`

Builds the [row sets](../formsets.md) a create or update view declares in `inlines`, saves them
with the parent inside one transaction, and puts them in the context as `inlines`.
`MVPCreateView` and `MVPUpdateView` include it. With no `inlines` it does nothing.

- `inlines`: a list of `InlineFormSet` classes, drawn in the order given.
- `get_inlines()`: the list to build. Override it to choose the sets per request.
- `touch_parent`: on a page that edits only rows, whether a valid submission writes the
  parent's `auto_now` fields. `True` by default. A model with no such field has nothing to
  write.
- `is_rows_only()`: whether the page has no parent fields, which is when `fields` is
  empty, as in `fields = []`.
- `get_parent_model()`: the parent's model, from `model`, the loaded object or the queryset.
- `construct_inlines()`: the formsets, built once per request.

It raises `ImproperlyConfigured` when two sets resolve to the same prefix, when a create page
has no parent fields, and when a page with no parent fields declares no sets.

## `DeleteConfirmForm`

The form `MVPDeleteView` posts when `require_confirmation` is `True`. It has one field,
`confirmation`.

- `confirmation_value`: the text the person must type. The entry is stripped of surrounding
  spaces and must match exactly. `None` accepts any entry that is not blank.
- `confirmation_label`: replaces the field's label.

`MVPDeleteView` passes both: `confirmation_value` from `get_confirmation_value()`, which is
`str(self.object)` unless you override it, and `confirmation_label` from its own attribute of
that name. See [Type-to-confirm](../views.md#type-to-confirm) for the view's settings.
