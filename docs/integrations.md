# Integrations

How django-mvp works with the third-party packages a project is likely to use alongside
it.

## django-tables2

Table pages built on django-tables2 come from a separate package,
[django-mvp-tables](https://github.com/django-mvp/django-mvp-tables). It builds on
django-mvp and gives a table the same page as a list: the toolbar, the filters, the
pagination and the empty state. Its README covers installing it and everything a table
page can do.

A project's `MVP_CONFIG["table"]` setting reaches django-mvp-tables unchanged.

### Migrating a table page from django-mvp

Earlier releases of django-mvp shipped the table page themselves. To keep one working:

1. Install the package:

   ```bash
   pip install django-mvp-tables
   ```

2. Import the view from its new home, and load the template tags from it:

   ```python
   # Before: from mvp.integrations.django_tables.views import MVPTableView
   from mvp_tables.views import MVPTableView
   ```

   ```django
   {% load mvp_tables %}
   ```

3. Add the apps, with `mvp_tables` above `mvp`:

   ```python
   INSTALLED_APPS = [
       # ...
       "django_tables2",
       "mvp_tables",
       "mvp",
   ]
   ```

4. Rename the two components if a template of yours writes them:
   `<c-mvp.addons.django-table>` is now `<c-mvp-tables.django-table>`, and
   `<c-mvp.page.table.toolbar>` is now `<c-mvp-tables.toolbar>`.

## django-filter

Installed with django-mvp. List `django_filters` in `INSTALLED_APPS`.

Every list view takes its search, its sort and its filters from one django-filter
filterset, declared on the view as `filterset_class` (or generated from
`filterset_fields`). There is no separate filtered list view: `MVPListView`, and every view
built on `MVPListViewMixin`, builds the filterset itself, so composing django-filter's
`FilterView` is refused. See [the list view's filterset](views.md#searching-sorting-and-filtering-with-a-filterset).

```python
from mvp.views import MVPListView


class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter   # or filterset_fields = [...]
```

The view puts `applied_filters` and `applied_filter_count` in the context, covering every
filter. When at least one is applied, it also puts `clear_filters_url` there: the current
list URL with the filterset's fields removed, except the sort, and with pagination reset.
Use these for your own controls. The list page's own More button badges
`panel_applied_count`, the applied filters that sit in the filter panel, and the panel's
Clear link is `clear_panel_url`, which keeps the toolbar's filters and the
search. The context table in [views](views.md#what-the-view-tells-the-template) lists them
all.

`applied_filters` comes from `get_active_filters()`, which reads the filterset form's
`cleaned_data` and drops `None` and empty values (an empty string, list or queryset),
which is what an untouched filter field cleans to. A number is always kept, so `0` from a
number filter counts as applied, and so is the `False` of a `BooleanFilter` whose
parameter is in the request: it only comes from a chosen "No". A `SortFilter` is never an
applied filter. Override the hook on the view when a dropped value is a real choice in
your filterset.

A `BooleanFilter` drawn as a checkbox sends nothing when it is unticked, so an unticked
box is never an applied filter.

Each applied filter, a search among them, is also one of the page's
[refinements](views.md#what-the-view-tells-the-template). The list page clears them all
with its "Clear all"; a project that [adds the chips back](views.md#adding-the-chips-back)
draws each as a control that removes it. Three hooks on the view decide how one reads:

| Hook | Returns |
| --- | --- |
| `get_filter_label(filterset, name)` | The words that name the filter. Defaults to its form field's label |
| `get_filter_display(filterset, name, value)` | The value as text. A choice shows its label, a related record its string form, a range its two bounds |
| `get_filter_params(filterset, name)` | The query parameters the filter reads. One for most filters, one per input for a filter drawn with several, such as `price_min` and `price_max` for a `RangeFilter` |

`clear_filters_url` and each refinement's `remove_url` are built from
`get_filter_params()`, so a filter with its own parameter names is cleared correctly once
that hook names them.

## htmx

```bash
pip install 'django-mvp[htmx]'
```

The htmx mixins live in `mvp.views.htmx`. They build their responses with
**django-htmx**, which the `htmx` extra installs, so importing the module without it raises
`ImproperlyConfigured` naming that command. They tell an htmx request by its `HX-Request`
header, so `django_htmx.middleware.HtmxMiddleware` is not needed.

Every htmx request that changes something (`hx-post`, `hx-put`, `hx-patch`, `hx-delete`) to
your own site carries Django's CSRF token in an `X-CSRFToken` header, taken from a
`<meta name="csrf-token">` that `mvp/base.html` writes into the head. A button outside a
form, such as a list row's `hx-post` action, needs no `hx-headers` of its own, and no view
needs `@csrf_exempt`. The header works with `CSRF_COOKIE_HTTPONLY` and under a
Content-Security-Policy. A page that replaces the template's `head` block without
`{{ block.super }}` loses the tag and must write it again. A request to another origin never
receives the token. Rendering the tag reads the CSRF token, so every page built on the shell sets the CSRF cookie and varies on `Cookie`, as any page with a form already does.

The htmx *library* is a separate matter from the package. It ships in django-mvp's bundled
front-end runtime and runs on every page, so there's no script tag to add — which also
means `hx-*` attributes are live anywhere in your markup. Strip them along with anything
else you already sanitize on a page that renders HTML you didn't author.

`HtmxMixin` is the lightweight base, usable on any view. It injects `htmx_enabled = True`
into the context on every request, htmx or not, so a template can render `hx-*` attributes
conditionally. It never reads `request.htmx` itself, so it works without
`django_htmx.middleware.HtmxMiddleware` registered.

| Attribute | Default | Purpose |
|---|---|---|
| `htmx_trigger` | `None` | Event name, or a `{name: params}` dict, sent as an `HX-Trigger` family header. Falsy means no header. |
| `htmx_trigger_after` | `"receive"` | Phase the event fires in: `"receive"`, `"settle"` or `"swap"`. |

`HtmxFormMixin` subclasses `HtmxMixin` and adds htmx-aware form handling. Put it *before*
the base view class so its `form_valid()` and `form_invalid()` intercept first:

```python
from mvp.views import MVPCreateView
from mvp.views.htmx import HtmxFormMixin


class ProductCreateView(HtmxFormMixin, MVPCreateView):
    model = Product
    fields = ["name", "price"]
    htmx_success_component = "ui.product-created"
    htmx_trigger = {"product-created": {}}
    success_url = "list"
```

Unlike the plain mixin, this one needs `HtmxMiddleware` in `MIDDLEWARE`: its `form_valid()`
and `form_invalid()` branch on `request.htmx`, which that middleware sets.

| Attribute | Default | Purpose |
|---|---|---|
| `htmx_success_component` | `None` | Cotton component for the success partial, dot notation: `"ui.product-created"` → `cotton/ui/product_created.html`. |
| `htmx_success_components` | `()` | Allowlist of `(alias, component)` pairs the requesting element may choose between via an `X-Success-Component` request header. |
| `htmx_form_component` | `"mvp.form"` | Cotton component for the form-error partial. |
| `htmx_redirect_on_success` | `False` | Return a client-side redirect to the success URL instead of a partial. |

The client picks an allowlisted component with the header, matched against the aliases:

```django
<form hx-post="{% url 'product-create' %}"
      hx-headers='{"X-Success-Component": "list"}'>
```

An unknown alias, or no header, falls through to `htmx_success_component`. Resolving
neither raises `ImproperlyConfigured` unless `htmx_redirect_on_success` is set.

On a valid htmx POST the form saves, the Django message queue is drained so messages don't
reappear on the next full-page load, and either a client redirect or the rendered success
partial goes back with any trigger headers attached. An invalid form re-renders the form
component at HTTP 200. Both paths delegate straight to `super()` when the request isn't
from htmx, so the view keeps working as an ordinary form view.

## Crispy forms

`django-crispy-forms` and `django-mvp-forms` are required dependencies, installed with
the package, not an optional third-party package you opt into. Their `INSTALLED_APPS` entries and settings
are part of the required setup — see
[Getting Started — configure form rendering](getting-started.md#configure-form-rendering).

See [Views — forms](views.md#forms-create--update--generic) for the renderer
resolution order.

Give a form a `helper` whose `Layout` — `Fieldset`, `Row`/`Column`, `HTML`, and the
rest of `crispy_forms.layout` — controls the markup instead. The demo's Form page
playground at `/playground/form/`, with its form set to "Laid out with a helper", is a
worked example. A `Fieldset` is drawn as a
daisyUI `fieldset` with its legend visible above the fields.

Every field and layout object is drawn by django-mvp-forms. Its
[README](https://github.com/django-mvp/django-mvp-forms#public-surface) lists what
each widget and layout object becomes, the size, colour and variant choices a form
or a field can state, and how to replace one of its templates.

A field whose widget ships its own template is drawn by that template. That covers
a third-party control such as django-tomselect, whose template renders a `<select>`
plus the script that configures it.
