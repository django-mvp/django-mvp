# Views

django-mvp ships enhanced class-based views so common pages work out of the box:
consistent page chrome (title, breadcrumbs), list pages with search/ordering/pagination,
styled forms with smart rendering, and safe delete flows.

**Composition model:** concrete views (`MVP*View`) are exported from `mvp.views`, along with
`MVPFormBase` and `MVPModelFormBase` — base classes for building a form view on top of a
Django base class the package doesn't ship one for. The mixins they're all built from are
importable from their own modules (`mvp.views.base`, `mvp.views.list`, ...) for composing
your own views — the standard Django pattern, no factories.

```python
from mvp.views import (
    MVPTemplateView, MVPHomeView,
    MVPListView, MVPDetailView,
    MVPFormView, MVPCreateView, MVPUpdateView, MVPDeleteView,
    PageWidth,
)
```

## Who can reach these pages

`MVPCreateView`, `MVPUpdateView` and `MVPDeleteView` have no access control of their own,
like Django's generic views. A page built from them with only `model` and `fields` accepts
a change from anyone who can reach its URL, signed in or not: a signed-out `POST` saves the
form, or deletes the row. Put an access mixin first in the bases of every one of them:

```python
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin


class ProductCreateView(LoginRequiredMixin, MVPCreateView):
    model = Product
    fields = ["name", "category", "price"]


class ProductDeleteView(PermissionRequiredMixin, MVPDeleteView):
    model = Product
    permission_required = "shop.delete_product"
```

The examples in this guide show `LoginRequiredMixin`, and leave its import out. Two more
lines keep a mistake from becoming a hole:

- Add Django's `LoginRequiredMiddleware` (Django 5.1 and later), which requires a sign-in
  for every page; a class-based page meant to be open takes `@method_decorator(login_not_required, name="dispatch")`. See
  [Getting Started](getting-started.md#middleware).
- `python manage.py check` warns (`mvp.W010`) of each URL pattern that resolves to one of
  these three views when the view has no access mixin and the middleware is not installed.
  A view that is open on purpose takes `@method_decorator(login_not_required,
  name="dispatch")`, and a view wrapped by `login_required`, `permission_required` or another
  decorator on its `dispatch` or its route is left alone; both silence the warning. A mounted
  app whose `check` refuses anyone is left alone too. See
  [Troubleshooting](troubleshooting.md#start-up-checks).

[Action links are not access control](#action-links-are-not-access-control) explains why
hiding a link is not enough.

## Page basics

Every MVP view includes `PageMixin`, which injects a `page` context dict
(`title`, `title_args`, `class`, `width`, `breadcrumbs`, `info`, `info_actions`) consumed by
the page templates. `breadcrumbs` is drawn by the app header rather than the page
body — see [Breadcrumbs](layout.md#breadcrumbs), which also covers giving a page its
trail from a template — and the rest by the page itself:

```python
class AboutView(MVPTemplateView):
    template_name = "about.html"
    page_title = "About us"
    page_eyebrow = "Company"
    page_lead = "Who we are"
```

### The trail a view declares

A view declares its trail with a `breadcrumbs` list, or with `get_breadcrumbs()` where a step
needs the request or the object. Each step is a dict with `text`, an optional `href` and an
optional `icon`. The last step, the current page, has no `href`. A list view's default trail is
empty, because a list is usually at the top of the site's navigation; a list that sits lower
declares its own.

```python
class ProductDetailView(MVPDetailView):
    model = Product

    def get_breadcrumbs(self):
        return [{"text": "Products", "href": "/products/"}, {"text": str(self.object)}]
```

How the header folds a long trail is in [Breadcrumbs](layout.md#breadcrumbs). What makes a good
trail:

| | Guideline |
|---|---|
| 1 | **Start at the first level below home.** The header's site icon already links home, and one Home link is enough. Don't put a `Home` step in the trail. |
| 2 | **Show where the page sits in the site's hierarchy**, never the visitor's history. |
| 3 | **A page with several parents shows one fixed path**, the same for every visitor. |
| 4 | **End with the current page, as text, not a link.** The component does this for a step with no `href`. |
| 5 | **Every other step is a real page** a visitor can go to. A category that only groups items in a menu has no page, so it has no step. |
| 6 | **Skip breadcrumbs on a site only one or two levels deep**, or one read in a fixed order. |
| 7 | **Breadcrumbs add to the sidebar and menus**, never replace them. |
| 8 | **There is no maximum number of steps.** The trail folds whatever doesn't fit into the "…" menu, keeping the parent and the current page. (Fixed-count libraries default to 8, per MUI and Atlassian. The trail doesn't need one.) |
| 9 | **Keep labels short.** Use the page's own short name. Long labels are cut short on narrow screens. |
| 10 | **A page at the top of the site's navigation has no trail.** Its one step would only repeat the page's title, and on a phone it costs a row. The trail starts on the pages below it. A list page draws none unless its view declares one. |

Source: Nielsen Norman Group, ["Breadcrumbs: 11 Design Guidelines for Desktop and Mobile"](https://www.nngroup.com/articles/breadcrumbs/), except 8's fixed-count note, which is from the MUI and Atlassian breadcrumb documentation, and 10, which is this package's own.

The page's title draws from six arguments. Each is a class attribute with a `get_*()` method
that returns it, so a subclass changes one argument in one line, and a method serves a value
that depends on the request or the object:

| Attribute | Method | What it is |
| --- | --- | --- |
| `page_eyebrow` | `get_page_eyebrow()` | A short line above the title, such as a category |
| `page_title` | `get_page_title()` | The heading's text |
| `page_lead` | `get_page_lead()` | A sentence or two under the title |
| `page_actions` | `get_page_actions()` | The page's own buttons, a list of dicts spread onto `c-button` |
| `page_info` | `get_page_info()` | The info dialog: a dictionary whose `text` is the explanation (see below) |
| `page_info_actions` | `get_page_info_actions()` | The buttons at the foot of that dialog |

All six are empty by default, and the title draws nothing for an empty one. A page whose
view sets none of them but its title looks as it always did.

`page_actions` takes the same keys as `page_info_actions`. Every key is written into the
button's attributes, so never put user data in one.

`get_page_title_args()` gathers the six into the dict the page templates read as
`page.title_args`. Override it to set the whole title at once; what it returns is what the
title area draws. The browser tab and the share menu still read `get_page_title()`, so
override that to retitle the whole page:

```python
class OrderDetailView(MVPDetailView):
    def get_page_title_args(self):
        args = super().get_page_title_args()
        args["eyebrow"] = self.object.customer.name
        args["lead"] = f"Placed {self.object.placed_at:%d %B %Y}"
        return args
```

Every page draws its title the same way: the heading, with the info icon beside it and the
page's actions at the end of its row, and the lead running the full width below. To draw one
view's title differently, override the `page.title` block in its template. To change it on
every page, override `templates/cotton/mvp/page/title/index.html`
([Page title](layout.md#page-title)).

The subtitle is now the lead: `page_lead` and `get_page_lead()` replace the old attribute and
its method. The old name is gone, not deprecated, so a view that still sets it draws no lead.

Where the actions are drawn depends on the page. A page, form or delete page draws them in
the title area. A detail page draws them there too, in front of its Edit and Delete buttons.
A list page draws them in the title area too, before its Add button, which is the last
thing in the title's row.

To draw no title at all, set `page_title = False`. The page then has no title area: no
heading, eyebrow, lead, info trigger or actions, so a list page has no Add button in
the title's row either (its empty state still offers one), and the browser tab names
nothing. The breadcrumb trail does not lose its last step: a detail page's trail ends with the
object, and update and delete pages' with "Edit" and "Delete". A list page draws no trail
unless it declares one. A view that derives its title, a list, form or detail
view, takes `False` as "no title" and an empty string as "use the derived one"; a
`get_page_title()` that returns a falsy value hides the title the same way.

`page_class` works the same way: `get_page_class()` always prefixes it with `mvp-page`, so
`page_class = "products-list"` renders as `class="mvp-page products-list"`. There's no
`page_icon` — a couple of packaged templates read `page.icon`, but nothing sets it, so it
always renders empty.

### Page width

`page_width` sets how wide the page's content is. It takes a `PageWidth`:

| Value | Width | Default for |
| --- | --- | --- |
| `PageWidth.NARROW` | A 672px column (`max-w-2xl`) | Form, create, update and delete pages |
| `PageWidth.MEDIUM` | An 896px column (`max-w-4xl`) | |
| `PageWidth.WIDE` | The standard container, which steps with the screen up to 1536px | Every other page |
| `PageWidth.FULL` | The whole screen | |
| `PageWidth.FILL` | The whole screen, stretched to the bottom of the shell | |

Every width is centred, and every width fills a screen narrower than itself. `FILL` is the
exception: it cannot be combined with another width, because it sets the height as well, and
it lays the page's content out as a column so a map, a chart or an editor can take the
space left under the title with `h-full`. See [Full-page content](layout.md#full-page-content).

```python
from django.contrib.auth.mixins import LoginRequiredMixin

from mvp.views import MVPUpdateView, PageWidth


class OrderLinesView(LoginRequiredMixin, MVPUpdateView):
    model = Order
    page_width = PageWidth.MEDIUM
```

The width is always the view's choice. No packaged template widens a page because of what
it contains, so a form with fields side by side or a row of related records stays in the
narrow column until its view asks for more room. Override `get_page_width()` when the width
depends on the request or the object. A value outside the four raises `ValueError`.

A page written by hand asks for the same widths with
[`<c-mvp.container width="...">`](components.md#layout-primitives).

`MVPHomeView` renders a dashboard template for authenticated users and a landing
template for anonymous visitors, from the one URL, with no redirect. Override
`dashboard_template_name` and `landing_template_name` to point at your own templates;
setting either to `None` raises `ImproperlyConfigured` instead of silently disabling that
half of the view. `get_dashboard_context()` and `get_landing_context()` are the matching
hooks — each takes the already-built context and must return it:

```python
class HomeView(MVPHomeView):
    landing_template_name = "myapp/landing.html"
    dashboard_template_name = "myapp/dashboard.html"

    def get_dashboard_context(self, context):
        context["recent"] = Order.objects.filter(user=self.request.user)[:5]
        return context  # returning None blanks the context
```

### Explaining what a page is for

`page_info` is a dictionary describing the page itself. Its `text` is what the page
shows, how to use it, what a reader is expected to do with it. Giving it a `text` puts
an info icon beside the page title; the icon opens a dialog holding the text. Leave
`page_info` as it is, an empty dictionary, and no icon is drawn, which is the default on
every page.

```python
class ProductListView(MVPListView):
    model = Product
    page_info = {
        "text": _("Every product in the catalogue. Search by name, filter by price.")
    }
```

Every other key is passed on to the dialog, which is django-mvp's `<c-modal>`, so
the dialog takes whatever that component takes. A long explanation (a few paragraphs, a
table, a picture) reads narrow in the default box, and `size` widens it:

```python
class ProductListView(MVPListView):
    page_info = {"text": mark_safe(HELP_HTML), "size": "xl"}
```

| Key | Effect |
|---|---|
| `text` | The explanation. A plain string is escaped; a safe string is written out as markup. It is the dialog's body, and is never passed on as an attribute. |
| `size` | The dialog's width: `sm`, `md`, `lg`, `xl` or `full`. |
| `title` | The dialog's heading. It is the page title unless this is set. |
| `id` | The dialog's id. It is `pageInfoModal` unless this is set, and the info button opens whichever id the dialog has. |
| any other | `placement`, `class` and the rest of `<c-modal>`'s attributes. |

A view that set `page_info` to a string before must now wrap it: `page_info = {"text": "…"}`.

`page_info_actions` adds buttons to the foot of that dialog. Each entry is passed
straight to the `c-button` component, so it takes any attribute that component
takes — this is how a page points at fuller documentation rather than restating
it:

```python
class ProductListView(MVPListView):
    page_info = {"text": _("Every product in the catalogue.")}
    page_info_actions = [
        {
            "text": _("Read the guide"),
            "href": "https://example.com/guide/",
            "icon": "external-link",
            "target": "_blank",
        }
    ]
```

Actions on their own render nothing: the dialog exists because there is something
to say, and the buttons follow it.

For text that has to be built when the request is served, override
`get_page_info()`. It returns the dictionary. `text` goes through the template layer like
any other context value, so a plain string is escaped and a string marked safe is
written out as markup — which is what lets a view render a template or a Markdown
source into the dialog:

```python
class ProductListView(MVPListView):
    def get_page_info(self):
        return {"text": render_to_string("products/help.html", request=self.request)}
```

Only mark text safe when you control it. A value marked safe is written into the
page unescaped, so passing user-supplied content through this hook without
escaping it is an injection. `get_page_info_actions()` is the matching hook for
actions built at request time.

### Placeholder default

`MVPTemplateView` defaults `template_name` to a packaged placeholder page instead
of leaving it unset, so wiring up a menu or URL ahead of writing the real template
renders a page that says so instead of a 500:

```python
class AboutView(MVPTemplateView):
    page_title = "About us"
    # no template_name yet — renders the placeholder, not a 500
```

Set `template_name` once the real template exists. The placeholder never shows
again. Under `settings.DEBUG` the placeholder also names the view class and the
URL path that rendered it — that detail is left out in production so the
placeholder doesn't advertise internal view names.

## List pages

```python
class ProductListView(MVPListView):
    model = Product
    # done — paginated (24/page), with an empty state and page chrome
```

A list may be declared with `queryset = Product.objects.all()` instead of `model`, as in
Django's `ListView`; the model is read from the queryset. A page number in the address
that does not exist never gives a 404: a page past the end shows the last page, and a
number that is not positive or not a number shows the first.

The item template is rendered with the page's request, so it can read `request`, `user`
and `{% csrf_token %}` and anything a context processor adds, for a per-user "Edit" link
or a small POST form on each row. The context processors run once per row.

Add behavior declaratively:

```python
class ProductListView(MVPListView):
    model = Product

    # Every search, sort and filter comes from one filterset (below)
    filterset_class = ProductFilter

    # Card grid + per-item template ("<app>/<model>_list_item.html" by default,
    # falling back to the record's name linked to its page when that doesn't exist)
    grid = {"md": 2, "xl": 3}
    list_item_template = "shop/product_card.html"

    # Inline "create" modal on the list page
    create_form_class = ProductForm
    show_create_action = lambda self, user: user.is_staff
```

That modal is headed "Add Product", built from the model's verbose name and translatable
as `Add %(verbose_name)s`. Set
`create_modal_title` on the view to write the heading yourself. The button that opens it
keeps its own short label either way, so a crowded action row stays readable while the
dialog still says what it creates.

Every title, breadcrumb and heading that names a model takes the name from
`mvp.utils.model_label(model, plural=False)`: the model's `verbose_name` (or
`verbose_name_plural`) with its first letter capitalised, so "order line" reads "Order line". A name whose first
word has a capital of its own, such as "iPhone case", is left as written. Call it in your own titles
and headings so a model reads the same way on every page.

### Searching, sorting and filtering with a filterset

A list page takes every search, sort and filter it offers from one
[django-filter](https://django-filter.readthedocs.io/) filterset. The package ships two
filters for it, in `mvp.filters`:

```python
import django_filters
from django.utils.translation import gettext_lazy as _

from mvp.filters import SearchFilter, SortFilter


class ProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name", "description", "category__name"])
    o = SortFilter(
        options=[
            ("name", _("Name (A-Z)"), ["name", "pk"]),
            ("-name", _("Name (Z-A)"), ["-name", "-pk"]),
            ("-created", _("Newest first"), ["-created", "-pk"]),
        ]
    )

    class Meta:
        model = Product
        fields = ["status", "category"]


class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
```

Name the search `q` and the sort `o`, as above, and the address reads the way it always
has: `?q=lamp&o=-created`.

| Filter | Arguments | What it does |
| --- | --- | --- |
| `SearchFilter` | `fields`, the ORM paths to search; `max_words`, default `10`; `label`, default "Search" | Ignoring case, keeps a record in which some word of the term appears in some named field, once, however many fields or joined rows it matched. Only the first `max_words` words are searched: the query grows by one branch per word per field and the term arrives from the URL, so the limit keeps its size out of a visitor's hands. An empty term narrows nothing |
| `SortFilter` | `options`, a list of `(key, label, columns)`; `label`, default "Sort" | Orders the list by the chosen option's `columns`, one expression or a sequence, the later ones deciding ties. Only the key ever appears in the address and the columns never come from it. The first choice is empty, labelled "Default order" (`empty_label`), and sends no sort |

A `BooleanFilter` offers Yes, No and Any. A filter that only ever means "show me just
these", such as "Featured only", is on or not applied, never "No". Give the
`BooleanFilter` a `CheckboxInput` widget and a method that narrows only when it is ticked.
An unticked checkbox sends nothing, so off leaves the filter out of the address and out of
the applied filters. In the filter form's layout, django-mvp-forms' `Choice` with
`drawing="toggle"` draws the checkbox as a switch:

```python
import django_filters
from django import forms
from mvp_forms.choices import Choice
from mvp_forms.layout import ToolbarInline


class ProductFilter(django_filters.FilterSet):
    is_featured = django_filters.BooleanFilter(
        label=_("Featured only"), widget=forms.CheckboxInput, method="filter_featured"
    )
    ...

    def filter_featured(self, queryset, name, value):
        return queryset.filter(is_featured=True) if value else queryset


# In the filter form's layout:
ToolbarInline(Choice("is_featured", drawing="toggle"))
```

Ticked, the switch sends `is_featured=on`. Named in `toolbar_filters` rather than placed by
a layout, the filter is drawn by its `CheckboxInput`, as any filter given a widget of its
own is.

A single column is not a total order unless it is unique, and rows tying on it can move
between pages, so end each option's columns with a unique one, usually `"pk"`.

`filterset_fields = ["status", "category"]` on the view, in place of `filterset_class`,
has django-filter generate a filterset from those model fields, and it works the same
way. A view with neither has no filter form and no filter context. The view builds the
filterset once per request, from `request.GET`, over the view's `get_queryset()`, as
django-filter's `FilterView` does. A view that scopes its records in `get_queryset()`
scopes the list and the context's `filter.qs` alike. Override `get_filterset_class()` or
`get_filterset()` to change either.

A filter on a related field offers every row of the related model, in the filter panel and
in the toolbar. When the related rows belong to a user, declare the filter on a
`filterset_class` with a queryset that reads the request, so each visitor sees their own:

```python
class ProductFilter(django_filters.FilterSet):
    category = django_filters.ModelChoiceFilter(
        queryset=lambda request: Category.objects.filter(owner=request.user)
    )
```

A value the address carries that a filter cannot accept, such as a sort option that no
longer exists or a choice that was removed, is ignored for that filter alone. The other
filters still apply and the list is never emptied because of it.

The sort is never an applied filter: it is not counted, not among the refinements, and
neither clear action removes it. The page names the chosen sort beside the count
instead (`sort_label` in the context). The search is an applied filter like any other,
labelled by its own label.

Every field of the filterset is drawn in the filter panel, unless the filterset's layout
puts it in the toolbar. See [Choosing which filters go in the toolbar](#choosing-which-filters-go-in-the-toolbar)
and [The filter panel](#the-filter-panel).

How each control applies:

- A field in a `ToolbarInline` that is a choice, a toggle, a checkbox or a radio applies
  the moment it changes. A text field there (text, search, number, email, url, tel or a
  textarea) applies on Enter, so typing is never cut short.
- A `ToolbarDropdown` applies when Apply is pressed, or when its panel closes with a
  changed value. Closing it unchanged sends nothing.
- A choice, the sort and a toggle drawn by `toolbar_filters` apply the moment they are
  picked.
- The search applies on Enter or its Search button.
- On a phone the filter button opens and closes the filter row. While any of the row's
  filters is set it shows a dot on its corner, as a toolbar dropdown's button does, and a
  screen reader hears that some are set. **More**, at the end of the row, opens the filter
  panel and shows how many of the panel's filters are applied.
- The filter panel's fields apply with its Apply button, which sends the toolbar's values
  with them. A toolbar change likewise sends what the panel's fields hold, applied or not.
- The badge on More counts the panel's applied filters only. The panel's Clear
  link removes those and keeps the toolbar's filters, the search and the sort, wherever
  the sort is drawn. The count row's "Clear all", shown whenever a search or a filter is
  applied, removes the search and every filter and keeps the sort.

Every change returns to the first page. The address carries only the fields that are
set: an empty field is left out, and so is the empty choice of a yes/no select (Django's
`NullBooleanSelect` sends `unknown`). A search for the word "unknown" is kept. The page's
bundled script (`django-mvp.js`) does this, and finds the form by its id, `filterForm`. It
also submits the form when an inline field changes (see above), and applies a toolbar list of several values when focus leaves it with a different value
than it found, so a list that opens applies once, on closing, and not at all when nothing
changed. A widget of your own sits in a toolbar dropdown, which applies when its panel
closes with a changed value or when Apply is pressed.

### Choosing which filters go in the toolbar

Why the layout decides: [ADR 0051](adr/0051-the-filter-forms-layout-places-each-filter.md).

Where every filter goes is said in one place: the crispy layout of the filterset's form.
Give the filterset a `Meta.form` whose helper has a `Layout`, and put a `ToolbarInline`
or a `ToolbarDropdown` from django-mvp-forms around each filter that belongs in the
toolbar:

```python
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Fieldset, Layout
from django import forms
from mvp_forms.layout import ToolbarDropdown, ToolbarInline


class ProductFilterForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            ToolbarInline("is_featured"),
            ToolbarDropdown("status"),
            ToolbarDropdown("category", "priority", label="More"),
            Fieldset("Price", "price"),
        )


class ProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name"])
    o = SortFilter(options=[("name", "Name", ["name", "pk"])])
    # status, category, priority, is_featured, price ...

    class Meta:
        model = Product
        form = ProductFilterForm
        fields: list[str] = []
```

The list view needs nothing more. Reading the layout:

- A `ToolbarInline` or `ToolbarDropdown` at the top level of the layout is a toolbar item.
  The items are drawn in the toolbar in the order the layout has them.
- Everything else in the layout is the filter panel's, arranged as the layout arranges
  it: the `Fieldset` above keeps its legend. A toolbar object nested inside another
  layout object is the panel's too, drawn there as the layout arranges it.
- Every filterset field the layout never names follows the layout's own pieces in the
  panel, as a plain field. A layout that names nothing leaves the whole form in the
  panel. Put every field in the toolbar and the page draws no panel and no More.
- The search (`SearchFilter`) and the sort (`SortFilter`) keep their places: the search
  first in the toolbar and the sort at the end of its row. They are taken out of every
  piece of the layout, so naming them there changes nothing.
- A name in the view's `dropped_filters` is skipped.
- Only the helper's `layout` is read. The helper's other settings, such as `form_tag`,
  `form_class` or `form_method`, do not apply on the list page, which draws one filter
  form of its own.

A filterset with no form of its own takes its layout from the view instead:

```python
class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
    filter_layout = Layout(
        ToolbarInline("is_featured"),
        ToolbarDropdown("status"),
    )
```

When the filterset's form has a layout as well, the form's layout wins and
`filter_layout` is not read.

To change where a field goes in code, override `get_filter_layout(filterset)`, which
returns the layout, or `get_filter_placement(filterset, layout)`, which returns a
`FilterPlacement` of `toolbar_items`, `panel_layout`, `toolbar_names` and `panel_names`.

The toolbar's engine is `FilterContextMixin`, in `mvp.filtering`, and does not need a list
view: put it on any class-based view whose context holds a django-filter `FilterSet` as
`filter`, and give the view a `get_url_without(*params)`. `mvp.views.list` imports it too,
so `from mvp.views.list import FilterContextMixin` keeps working. `FilterPlacement` is in
`mvp.filtering`.

The toolbar is laid out in rows that depend on the screen:

- **On a phone** the first row holds the search, the sort and the filter button. The
  filter row is the second row, holding the layout's toolbar items and, last, **More**,
  which opens the filter panel (drawn only when the panel has fields). The row is closed
  until the filter button opens it, unless one of its filters is applied; the button
  shows a dot while one is, and the row's filters scroll sideways with no scroll bar. When the
  layout leaves nothing for the filter row, there is no row and the filter button opens
  the filter panel itself.
- **From 48rem** the toolbar is one row: the search, the filter row, then the sort. The
  search is 18rem wide and narrows to 12rem before the filter row has to scroll. The
  filter row is always shown and the filter button is hidden. Only the filter row
  scrolls; the search and the sort stay where they are.

Two more settings shape the filter row:

| Attribute | What it does |
| --- | --- |
| `toolbar_collapsible` | On a phone, the row is closed until the filter button opens it, unless something in it is applied. With `False` the row is always shown and the filter button is not drawn. Default: `True` |
| `toolbar_wrap` | The row wraps onto more lines in place of scrolling sideways. Default: `False` |

A layout that cannot be drawn raises `ImproperlyConfigured` on the first request, naming
the view and the field:

- The layout names a field the filterset does not have.
- The layout holds a field more than once: in two toolbar objects, in a toolbar object
  and in the panel, twice in the panel, or twice in one toolbar object. A field is drawn
  in one place.

#### Drawing the layout in your own template

A template that overrides the `page.filters` block draws the layout's pieces with
`{% mvp_filter_layout %}`. The view puts the toolbar's objects in `toolbar_items` and the
panel's layout in `panel_layout`; the tag draws one layout object, or a whole `Layout`,
against the filter form and leaves the `<form>` tag to the page:

```django
{% load mvp %}
{% block page.filters %}
  <form id="filterForm" method="get" action="." class="contents">
    {% for item in toolbar_items %}{% mvp_filter_layout item filter.form %}{% endfor %}
  </form>
{% endblock page.filters %}
```

#### Deprecated: toolbar_filters

`toolbar_filters` names the filterset fields drawn in the toolbar by their compact forms.
It still works when the form has no layout, and warns with `MVPDeprecationWarning` that it
is deprecated. Replace it with `ToolbarInline` for a field that is set without opening
anything, such as a toggle, and `ToolbarDropdown` for a field behind a button. When the
form has a layout, `toolbar_filters` is ignored, with a warning that says so. An empty
`toolbar_filters` never warns.

```python
class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status", "o"]
```

The named fields are drawn in the toolbar in that order, each once; the sort is drawn at
the end of the row. Every field not named is in the filter panel.

Each kind of filter has a compact form in the toolbar:

| Filter | Drawn as |
| --- | --- |
| `SearchFilter` | A search box with its button, taking the room the row has left |
| `SortFilter` | A button opening its options; picking one applies it |
| `ChoiceFilter`, `ModelChoiceFilter` | A button opening the choices, with the empty choice first; picking one applies it. The empty choice is named by the filter's `empty_label`, or "Any" when that is left at its default dashes. `empty_label=None` leaves it out |
| `MultipleChoiceFilter`, `ModelMultipleChoiceFilter` | A button opening a list of checkboxes; the list applies when it closes with a changed choice |
| `BooleanFilter` | A switch that applies when flipped |
| `CharFilter` | A text box |
| Any filter given a widget other than its field's default | That widget, in the panel of a button the size of the row's others, with Clear and Apply; the button shows a dot while a value is set |

Each control is named by its filter's label for a screen reader. None shows the value
chosen in it, so the row keeps its width: a dropdown's button shows a dot while a value is
set, and the chosen sort is named beside the count.

A filter with a widget of your own, such as a Tom Select control, is drawn by that widget
inside the panel of a toolbar dropdown from django-mvp-forms. The button is the size of the
row's other buttons and carries the filter's label, a dot shows on it while a value is set,
and the panel holds the widget with Clear and Apply. On a phone the panel is a sheet across
the foot of the screen. The widget gains daisyUI's `select w-full` class (`input w-full` for
anything that is not a select) and an `aria-label` of the filter's label, unless it declares
its own. The filter applies when Apply is pressed, and when the panel closes with a different
value than it opened with. The package loads no asset such a widget needs: the page still writes `{{ filter.form.media }}`, and
the project loads anything else the widget relies on itself.

A filter with a widget of your own is drawn in a toolbar dropdown: the widget gains
daisyUI's `select w-full` class (`input w-full` for anything that is not a select) and an
`aria-label` of the filter's label, unless it declares its own. The package loads no asset
such a widget needs: the page still writes `{{ filter.form.media }}`, and the project loads
anything else the widget relies on itself. A filter with no compact form, such as a
`RangeFilter` with its default widget, named in `toolbar_filters` raises
`ImproperlyConfigured` naming the view, the field and the filter's class.

To draw a filter the toolbar does not cover, override `get_toolbar_field(filterset, name)`
and return a dict with a `kind` of your own, then draw it in an override of the
`page.toolbar` block:

```python
class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
    toolbar_filters = ["q", "price"]

    def get_toolbar_field(self, filterset, name):
        if name == "price":
            return {"kind": "range", "name": name, "label": filterset.form[name].label}
        return super().get_toolbar_field(filterset, name)
```

Every dict carries `name`, `label` and `kind`. The package's kinds add:

| `kind` | Extra keys |
| --- | --- |
| `search`, `text` | `value`, the value the request sent |
| `sort`, `choice` | `value`, and `choices` as `(key, label, selected)` without the empty choice |
| `choice` | also `empty_label`, the words for the empty choice, or `None` for no empty choice |
| `multichoice` | `choices` as `(key, label, selected)` |
| `toggle` | `checked` |
| `widget` | `bound`, the field's bound field |

### The filter panel

The filterset fields the toolbar does not draw are drawn in a filter panel, a
[side panel](layout.md#side-panel) beside the results. From its breakpoint (`xl` by
default) it is a column at the end of the page, level with the results, that sticks under
the header. Below the breakpoint it is a drawer, opened by More in the
toolbar, or by the Filters button when the toolbar holds no filter row. The badge counts the panel's applied filters. A list whose fields are
all in the toolbar draws neither the panel nor the button.

The panel draws no form of its own. The view sets `form="filterForm"` on each panel
field's widget, so the field belongs to the toolbar's form from outside it. That reaches a
range, whose widget draws two inputs, a multiple choice, and a widget of your own, a Tom
Select control among them. Apply names the same form.

Every update to the list, whether from the toolbar, a chip, the pager or the panel's own
Apply and Clear, asks htmx for the panel along with the list region (`hx-select-oob`), so
the panel's fields and its Clear link show the state of the response. An open drawer is
replaced with the rest of the panel and comes back closed. A form or link of your own that
swaps the region carries `hx-select-oob="#{{ filter_panel_id }}"` as well to keep the panel
in step.

Two attributes on the view set the panel up:

```python
class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
    filter_panel_attrs = {"position": "start", "width": "lg"}
    filter_panel_id = "refine"
```

| Attribute | What it does |
| --- | --- |
| `filter_panel_attrs` | A dict handed to the panel's `<c-mvp.page.side>`: `width`, `position`, `align`, `breakpoint` (`False` keeps the filters behind the button at every width), `collapse` and `class`. Default: `{"position": "end"}`. The panel sticks under the header, and one taller than the screen moves with the page rather than scrolling on its own, so its Apply and Clear are never out of reach. Unless `align` is set, the panel is level with the results at the end and with the title at the start. A dict you set replaces the default whole |
| `filter_panel_id` | The id of the panel's root element, which More opens and every update refreshes. Default: `"filters"` |

To draw the panel yourself, call
[`<c-mvp.page.list.filters.panel>`](components.md#list-components-driven-by-view-context)
in the `page.side` block.

A drawer closed without applying keeps what was typed in its fields until the next update
to the list, which redraws the panel from the response.

### Moving search_fields and order_by into a filterset

`search_fields`, `max_search_words`, `order_by`, `get_search_fields()` and
`get_order_by_choices()` are gone, along with `SearchMixin`, `OrderMixin`,
`SearchOrderMixin` and `mvp.integrations.django_filters.views.MVPFilteredListView`. A view
that still declares one is refused when Django imports it, with an error that names the
view, the setting and the filter that replaces it. So is a view that composes
django-filter's `FilterView`: the list view builds its own filterset.

Before:

```python
class ProductListView(MVPListView):
    model = Product
    search_fields = ["name", "description"]
    max_search_words = 20
    order_by = [
        ("name_asc", "Name (A-Z)", ["name", "pk"]),
        ("newest", "Newest first", ["-created", "-pk"]),
    ]
```

After:

```python
class ProductFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["name", "description"], max_words=20)
    o = SortFilter(
        options=[
            ("name_asc", "Name (A-Z)", ["name", "pk"]),
            ("newest", "Newest first", ["-created", "-pk"]),
        ]
    )

    class Meta:
        model = Product
        fields: list[str] = []


class ProductListView(MVPListView):
    model = Product
    filterset_class = ProductFilter
```

Keep the option keys and the addresses people have bookmarked keep working. A view that
had a filterset already adds the two filters to it, and one that composed
`MVPListViewMixin` with `FilterView` drops `FilterView`.

### How a list page is laid out

From top to bottom, the list template draws:

1. **The title row.** The eyebrow, the title, the lead and the info button.
2. **The toolbar.** The search, the filter row holding the toolbar's filters and More,
   which opens the filter panel, then the sort and, on a phone, the filter button that
   shows and hides the row; see [Choosing which filters go in the
   toolbar](#choosing-which-filters-go-in-the-toolbar). The filter panel itself is a
   [side panel](layout.md#side-panel) beside the results.
3. **The count row.** A count of what the list holds, the chosen sort, then "Clear all"
   whenever a search or a filter is applied, which removes them all and keeps the sort.
   The applied filters are not listed one by one: each shows a dot on its button. To
   list them as chips that each remove one, see [Adding the chips
   back](#adding-the-chips-back).
4. **The results**, or the empty state.
5. **The pager**, only when there is more than one page. A wide screen gets the range
   being shown and numbered pages. A phone gets Previous, "Page 2 of 6" and Next.

Each control follows the thing it drives, so there is no separate list to keep in step
with the view. A filterset draws the filter form, the filter row, the filter panel and its buttons, and
`show_create_action` the add button. Leave one unconfigured and its control does not
appear. A list with no records and nothing applied draws no toolbar at all, since there
is nothing to search or sort. Its empty state carries the add button, and the create
dialog with it, instead.

The count reads "32 products" from the model's verbose name. Once a search or filter is
applied it reads "3 results". On a paginated list the browser title also carries the
page, as in "Products (page 2 of 4)".

### Updating in place

Applying a filter, Clear all, sorting and moving to another page all
update the list without reloading the page. Each fetches the list with htmx and swaps one
region, `#mvp-list`, which holds the toolbar, the count row, the results and the pager. The
address bar follows each change, so the back button and a copied link work as they did. A
browser without JavaScript submits the form as an ordinary GET.

The view answers a request whose `HX-Target` header is the region with the page's content
alone, without the app shell around it. It renders the same template, so a block you
override is drawn in the swap too. Every response varies on `HX-Target`, so a cache keeps
the two apart. django-htmx and its middleware are not needed for any of this.

| Attribute or hook | What it does |
| --- | --- |
| `list_region_id` | The id of the swapped region. Default: `"mvp-list"`. Passed to the template under the same name |
| `partial_base_template` | What `page_view.html` extends in place of `base.html` for the region alone. Default: `"mvp/partial.html"`, which draws the title and the `content` block |
| `is_region_request()` | Whether this request asked for the region alone |

The target sits on each control rather than on the region, so htmx you add to a result card
or a table cell keeps its own target. The swap is said once, on the region, as
`hx-swap="outerHTML show:none"`, and every control inside it inherits it. A form or link of your
own, drawn in an overridden block, swaps the region when it carries the same three attributes:

```html
<a href="?status=draft"
   hx-boost="true"
   hx-target="#{{ list_region_id }}"
   hx-select="#{{ list_region_id }}">Drafts</a>
```

htmx you add inside the region inherits that swap too. Give it an `hx-swap` of its own when it
swaps something else, such as `hx-swap="innerHTML"` for a fragment loaded into a result card.

The swap says `show:none` because the region is `display: contents` and has no box, so htmx's own
scroll for a boosted swap lands somewhere unrelated to the list. Instead, after the swap the page
scrolls the top of the list (the toolbar and the count) back to just under the header, and only
if the visitor had scrolled past it. A page that already shows it doesn't move.

### What the view tells the template

These context keys describe the state of the list:

| Key | Value |
| --- | --- |
| `result_count` | How many records the list holds across every page, after search and filters. Override `get_result_count(context)` to count another way |
| `refinements` | What is narrowing the list: each applied filter of the filterset, the search among them, in the filterset's order. The sort is never one. Empty when nothing is applied |
| `clear_refinements_url` | The current URL with the search and every filter removed, and the sort kept. Present only when `refinements` is not empty |
| `sort_label` | The label of the chosen sort option, or `""`. Present only when the view has a filterset |
| `filter`, `filterset` | The request's filterset, under both names. Present only when the view has one |
| `toolbar_items` | With a layout, its top-level `ToolbarInline` and `ToolbarDropdown` objects in order, with the search and the sort taken out. Draw each with `{% mvp_filter_layout %}`. Absent without a layout |
| `panel_layout` | With a layout, the `Layout` the filter panel draws: everything the layout leaves to the panel, then every field it never names. `None` when the panel has no field, and without a layout |
| `toolbar_search`, `toolbar_sort` | The search and the sort, as `get_toolbar_field()` describes them, or `None` |
| `toolbar_fields` | Without a layout, the fields `toolbar_filters` names, as `get_toolbar_field()` describes them, in that order and without the sort. Empty with a layout. Present only when the view has a filterset |
| `toolbar_applied` | How many of the toolbar's fields, the search aside, are applied filters |
| `filter_row` | Whether the toolbar holds any item besides the search and the sort |
| `toolbar_collapsible`, `toolbar_wrap` | The view's settings of the same names |
| `panel_fields` | The bound fields of every other field of the filterset, for the filter panel. Each widget carries `form="filterForm"`, so the field joins the toolbar's form from outside it |
| `panel_applied_count` | How many of the panel's fields are applied filters: the badge on More, or on the Filters button when there is no filter row. Present only when the view has a filterset |
| `clear_panel_url` | The current URL without the panel's fields and the page number. The toolbar's fields and the sort are kept. Present only when a panel field is applied |
| `filter_panel_attrs` | The attributes the filter panel's `<c-mvp.page.side>` is drawn with |
| `filter_panel_id` | The id of the filter panel's root element |
| `list_region_id` | The id of the region a filter, the pager or a column heading swaps in place |
| `page_base_template` | `partial_base_template`, present only when the request asked for the region alone |

Each entry in `refinements` is a dict:

| Key | Value |
| --- | --- |
| `kind` | `"filter"` |
| `name` | The filter's name on the filterset, `"q"` for a search named that way |
| `label` | The words that name it: the filter's label |
| `value` | The value as the reader chose it. A choice shows its label and a related record its string form, never the stored key |
| `params` | The query parameters it occupies. A range filter has two |
| `remove_url` | The current URL without this one entry. Everything else is kept, and the page number is dropped |

Override `get_refinements(context)` to add an entry of your own, such as a date range
read from the URL, and the page draws it with the rest:

```python
class ProductListView(MVPListView):
    model = Product

    def get_refinements(self, context):
        refinements = super().get_refinements(context)
        if year := self.request.GET.get("year"):
            refinements.append({
                "kind": "filter",
                "name": "year",
                "label": _("Year"),
                "value": year,
                "params": ["year"],
                "remove_url": self.get_url_without("year"),
            })
        return refinements
```

`get_url_without(*params)` returns the current URL with those query parameters and the
page number removed.

### Replacing part of the page

Every part of the list template is a block, so a project template that extends
`list_view.html` can replace one part and keep the rest:

| Block | Holds |
| --- | --- |
| `page.title` | The title area: the eyebrow, title, lead and info icon |
| `page.eyebrow`, `page.heading`, `page.lead`, `page.info` | One argument of the title each, inside `page.title`. Filled with nothing, one removes its argument alone. See [Replacing one part of a page's title](layout.md#replacing-one-part-of-a-pages-title) |
| `page.side` | The filter panel, beside the results. Empty when every field is in the toolbar |
| `page.toolbar` | The whole toolbar row: the filter form, then `page.controls` |
| `page.filters` | The filter form with the toolbar's fields, inside `page.toolbar` |
| `page.controls` | The end of the toolbar row: sort, the Filters button, then `page.actions` |
| `page.actions` | The view's `page_actions`, then the add button, inside `page.controls`. Write `{{ block.super }}` to keep both |
| `page.refinements` | The count row: the count, the chosen sort and Clear all |
| `page.summary` | The count, inside `page.refinements` |
| `page.results` | The grid of records |
| `page.empty` | The empty state, inside the results |
| `page.pagination` | The pager |

```html
{% extends "list_view.html" %}
{% block page.actions %}
  <c-button icon="download" text="Export" href="{% url 'product-export' %}" />
  {{ block.super }}
{% endblock page.actions %}
```

`{{ block.super }}` is the view's actions and the add button, so where you write it decides
where they go: before your own actions, after them, or nowhere if you leave it out.

The toolbar is drawn only when the list has records or something is applied, and
`page.actions` is drawn with it. A list with no records shows the empty state instead,
which has its own add button; a page that wants more there overrides `page.empty`.

Replacing an outer block replaces the blocks inside it: a template that overrides
`page.toolbar` draws its own filter form and controls, and its own add button if it wants
one. The filter panel's fields join the filter form, `#filterForm`, through the HTML `form`
attribute; the Filters button only opens the panel and may sit anywhere. Give your form the swap attributes from
[Updating in place](#updating-in-place) to keep it updating without a page load.

The toolbar's controls are drawn at DaisyUI's default size. For a denser page, override
`page.filters` and `page.controls` and pass `size="sm"` to the controls you draw:
`<c-mvp.page.list.filters.field>`, `<c-mvp.page.side.toggle>` and
`<c-mvp.page.list.actions.create>` all take it.

```django
{% block page.filters %}
  <form id="filterForm" method="get" action="." class="contents">
    {% for field in toolbar_fields %}
      <c-mvp.page.list.filters.field :field="field" size="sm" />
    {% endfor %}
  </form>
{% endblock page.filters %}
```

On a phone the sort, Filters and add buttons are drawn as their icons alone, below `sm`,
and the controls sit closer together. The filter button keeps its dot while a filter in
its row is set, and the Filters button that opens the panel keeps its count. A screen
reader still names each by its label.

#### Adding the chips back

The list page draws no chip for each applied filter. A project that wants them, each a
button that removes one filter, adds `<c-mvp.page.list.refinements>` back in the
`page.refinements` block. Pass it the swap attributes so removing a chip updates the list
in place:

```django
{% extends "list_view.html" %}
{% block page.refinements %}
  {{ block.super }}
  <c-mvp.page.list.refinements :refinements="refinements"
                               :clear_refinements_url="clear_refinements_url"
                               hx-boost="true"
                               hx-target="#{{ list_region_id }}"
                               hx-select="#{{ list_region_id }}"
                               hx-select-oob="#{{ filter_panel_id }}"
                               only />
{% endblock page.refinements %}
```

`{{ block.super }}` keeps the count row, so the chips sit below it. The component draws
its own "Clear all" once two or more are applied. Leave `hx-select-oob` out on a list
with no filter panel.

There are two empty states. A list with no records shows the heading and message below,
with an "Add new" button that opens the inline create dialog when the page has one. A
list whose search or filters match nothing says so instead, and offers to clear them.

The first follows the create action. Its message is there to point at the "Add new"
button, so a user whose create action is hidden sees the heading on its own:

```python
from django.utils.translation import gettext_lazy as _


class ProductListView(MVPListView):
    model = Product

    empty_state_heading = _("No products")
    empty_state_message = _("Add your first product to get started.")
```

Set `empty_state_message` to `None` to drop the paragraph for everyone and leave the
heading alone. To say something to read-only visitors instead, override
`get_empty_state_message()`.

For how the filter state reaches the template, see
[Integrations](integrations.md#django-filter).

## Forms: create / update / generic

```python
class ProductCreateView(LoginRequiredMixin, MVPCreateView):
    model = Product
    fields = ["name", "category", "price"]

class ProductUpdateView(LoginRequiredMixin, MVPUpdateView):
    model = Product
    form_class = ProductForm
```

- **Form rendering** — always through django-crispy-forms with the `daisyui` template
  pack from django-mvp-forms, which is a hard runtime dependency rather than an optional
  integration (see [ADR 0029](adr/0029-forms-are-drawn-by-django-mvp-forms.md)). A form carrying a
  `helper` is rendered through it; otherwise the default crispy rendering applies.
  There is no per-view renderer setting.
- **Success URL chain** — a validated `?next=` (open-redirect safe, via `NextURLMixin`)
  wins first. `?next=` here and `?back=` on the delete page pass the same check: a path
  on this site is accepted, and a bare word or another host is refused. To allow another
  host, set Django's `success_url_allowed_hosts` on the view. Failing that, `success_url` is used: a string containing `/` is a path, filled
  in from the record's fields as Django's own `success_url` is (`"/products/{id}/"`); any
  other string must be a CRUD shorthand (`"list"`, `"detail"`, ...), reversed from the URL
  name in `MVP_CONFIG["view_names"]`. The `show_<action>_action` flags decide only whether
  a link is drawn, never where a save goes, so a shorthand works with every flag off. A
  shorthand whose URL is not registered raises `NoReverseMatch` naming the URL to register.
  Failing that, `self.object.get_absolute_url()` is used if the model defines it. With
  nothing left to try, the view raises `ImproperlyConfigured`. The "Save & continue" and
  "Save & continue editing" buttons send the visitor to the list and to the edit page by the
  same rule; one whose URL is not registered falls through to the rest of the chain.
- Model form views derive page titles and success messages from the model's
  `verbose_name`, with the first letter capitalised ("Create Order line").

Three ways to change what a form looks like, cheapest first: give the form a crispy
`helper` for layouts, rows and field ordering — set `helper.form_tag = False` since the
page already renders the `<form>` element, the submit buttons and the CSRF token; drop
`c-mvp.form.*` components into a template block and compose the parts by hand; or give the
view a `template_name` extending `form_view.html` and override its `before_form`,
`formset`, `actions` or `after_form` blocks.

Every form page is drawn in one centred column, narrower than a list or detail page. See
[Form pages sit in a narrower column](layout.md#form-pages-sit-in-a-narrower-column).

### Plain form pages

`MVPFormView` is a non-model form page — Django's `FormView` with the packaged chrome.
It needs no `model`, just a `form_class` and a `success_url`:

```python
class ContactView(MVPFormView):
    form_class = ContactForm
    success_url = "/contact/success/"
    page_title = "Contact Us"
```

Its redirect chain is shorter than the model views', and its `success_url` step works
differently: `?next=` first, then `success_url` used verbatim as a URL path — unlike
`MVPCreateView`/`MVPUpdateView`, it is never tried as a CRUD shorthand first — then
`ImproperlyConfigured`. Leave `page_title` unset and it's derived from the class name
instead of a model's `verbose_name`: `ContactUsView` becomes "Contact Us View".

Page chrome that would otherwise need a model — the CSS class suffix, the list-view
breadcrumb — is simply absent on a plain `MVPFormView`, rather than erroring: no
model-derived class, and a breadcrumb trail with just the page title, no link back to a
list. Give the page a model to derive that chrome from anyway by overriding
`get_model_class()`:

```python
class ContactView(MVPFormView):
    form_class = ContactForm  # a plain forms.Form
    success_url = "/thanks/"

    def get_model_class(self):
        return Enquiry  # any model — feeds the title, breadcrumb and CSS class
```

### A parent and its related rows

`MVPCreateView` and `MVPUpdateView` put a record and one or more sets of related rows on one
page, validated and saved together — set `inlines` on the view you already have. Each set is
declared as its own `InlineFormSet` class and listed on `inlines`:

```python
class OrderLineInline(InlineFormSet):
    model = OrderLine
    fields = ["quantity"]


class ProductOrderLinesView(LoginRequiredMixin, MVPUpdateView):
    model = Product
    fields = ["name", "category"]
    inlines = [OrderLineInline]
```

No template markup, no formset construction, no save logic — the same page chrome, renderer
detection and success-URL chain as any other form view. Leaving `inlines` unset is a no-op: the
view behaves exactly like a plain `MVPCreateView`/`MVPUpdateView`. `fields = []` on an update
view edits only the declared sets, leaving the parent's own fields off the page. See
[Formsets](formsets.md) for the whole path from the models to a rendered page, more than one
set on a page, the rows-only page, and the standalone case for a formset with no parent record
at all.

## Delete flows

`MVPDeleteView` handles the hard parts of deletion:

- shows a summary of related objects that will be deleted with the target,
- blocks deletion (with an explanatory page) when `PROTECT` or `RESTRICT` relations exist,
- optional type-to-confirm for dangerous deletes (`require_confirmation = True`).

A blocked delete re-renders the same page with a 200 rather than redirecting or raising —
the POST that triggered it never reaches Django's own `ProtectedError` or `RestrictedError`.

A successful delete's redirect chain differs from the other form views' at its last step:
without an explicit `success_url`, it lands on the registered list URL (named in
`MVP_CONFIG["view_names"]`, whether or not `show_list_action` is set) rather than
`get_absolute_url()` — there's no object left to link a detail page to once it's deleted.
When no list URL is registered, the POST raises `NoReverseMatch` naming the URL to register
or the `success_url` to set.

### Related-objects summary

Set `show_related_objects = True` and the page lists what the cascade will take with the
target, grouped by model and capped at `related_objects_max_per_group` (default 25, with
an overflow count past the cap). It renders as an info-style alert by default — right for
routine cleanup, where the cascade is expected and unremarkable.

Some cascades are not routine: deleting a record can take irreplaceable data with it.
`related_objects_attrs` is handed straight to that alert, so anything the alert component
accepts can be set from the view without touching the shell's markup. The alert is
daisy-cotton's, and its `variant` is one of `info`, `success`, `warning` or `error`:

```python
class DatasetDeleteView(LoginRequiredMixin, MVPDeleteView):
    model = Dataset
    show_related_objects = True
    related_objects_attrs = {"variant": "warning"}
```

Setting it replaces the default rather than adding to it, so state every attribute you
want — `{"class": "mt-4"}` alone gives you an alert with no variant. Presentation only:
the collector, the cap and the overflow count are unchanged.

### What the page names, and what it only counts

The related-records summary and the list of records that block a delete name records by
their `str()`. By default the page names a model's records only to a person who has that
model's `view` permission (`app_label.view_model`). For any other model it shows how many
there are, and says that some records are counted but not named.

These lists do not follow the view's `get_queryset()`. A site that scopes records by owner,
or by anything other than a model permission, overrides the hooks to say what each person may
see:

```python
class TaskDeleteView(LoginRequiredMixin, MVPDeleteView):
    model = Task
    show_related_objects = True

    def filter_related_objects(self, model, instances):
        # Name only the records this person owns; the rest are counted.
        return [obj for obj in instances if obj.owner_id == self.request.user.pk]

    def get_protected_display(self, objs):
        return [obj for obj in objs if obj.owner_id == self.request.user.pk]
```

- `can_view_related(model)` returns whether the person may see the names of that model's
  records. The default checks the `view` permission, and both hooks below call it.
- `filter_related_objects(model, instances)` returns the related records, of the at most
  `related_objects_max_per_group` the summary would list, that the person may be shown. When it
  returns none, the model's records are counted instead. The rest of the group is counted in
  the overflow line.
- `get_protected_display(objs)` returns the records blocking the delete that the person may be
  shown. The others are counted per model.

The page reads the cascade once per request. Each model's records reach the summary as a
`RelatedRecords`: `len()` counts them without loading any, and slicing loads only the rows asked for. Without `show_related_objects` it loads none of the
records a delete would remove; with it, it counts each group and loads only the rows it lists.
Deleting the record still runs Django's own collection once more.

### Type-to-confirm

Set `require_confirmation = True` and the page asks the user to type the record's name
before the Delete button becomes active. The string they must type defaults to
`str(object)`; override `get_confirmation_value()` to ask for something else, and
`confirmation_label` to change the field's label.

```python
class ProductDeleteView(LoginRequiredMixin, MVPDeleteView):
    model = Product
    require_confirmation = True
    confirmation_label = _("Product SKU")

    def get_confirmation_value(self):
        return self.object.sku
```

The check is enforced on the server as well as in the browser: a POST whose value does
not match — including an empty one — re-renders the page with an error and deletes
nothing. The browser only decides whether the button is clickable.

A record that is blocked by a protected relation asks for no confirmation, because it
offers no Delete button to enable.

### Reaching it from the update page

`MVPUpdateView` draws its own Delete button next to the save buttons, from a `delete_url`
context key gated by `show_delete_action` — empty, and the button absent, when that flag
is off. The link carries two query parameters the delete page reads back: `back`, this
update page's own URL (resolved directly, not gated by `show_update_action`, so leaving
that flag at its default `False` doesn't blank the link), and `next`, the list URL.
`get_back_url()` on the delete view reads `back`, validates it against the current host,
and falls back to the list URL when it's absent, then to the object's own
`get_absolute_url()` when there is no list URL either — the record still exists at the
moment the page is drawn. No Back button renders when neither is available; `next` feeds
the usual `?next=` handling for the post-delete redirect.

## Detail pages and CRUD URLs

`MVPDetailView` (via `CRUDDirectoryMixin`) builds a `directory` of CRUD URLs for the
current object — each gated by a `show_<action>_action` check — which the templates
use for edit/delete buttons. Each flag is a boolean or a callable taking the request
user. URL names are resolved from `MVP_CONFIG`:

```python
MVP_CONFIG = {
    "view_names": {
        "list": "{model_name}-list",      # defaults shown
        "detail": "{model_name}-detail",
        "create": "{model_name}-create",
        "update": "{model_name}-update",
        "delete": "{model_name}-delete",
    },
}
```

`MVPDetailView`'s own page title is `str(self.object)`, and its CSS class carries a
`<model_name>-page` suffix alongside `mvp-page`. Its `directory` defaults to
`["update", "delete"]` — list is deliberately absent, since the breadcrumb trail already
links it. `list_view_title` overrides the label on that breadcrumb link; left unset, it
falls back to the model's plural name, capitalised.

Each action's URL kwargs come from `get_url_kwargs(action)`, which defaults to `{}` for
`list` and `create` and `self.kwargs` for everything else. Override it for nested URL
patterns, branching on `action`; returning `None` suppresses that action's link silently,
with no error. Short of that, a shown action whose URL name isn't registered raises
`NoReverseMatch` instead of quietly dropping the link, so a misconfigured route surfaces
rather than vanishing.

### Action links are not access control

`show_<action>_action` decides whether a link is drawn on the page you are looking at.
It has no effect on the view that link points at. The two live on different classes:

```python
class ProductDetailView(MVPDetailView):
    model = Product

    def show_delete_action(self, user):
        return user.is_staff  # hides the button on this page


class ProductDeleteView(PermissionRequiredMixin, MVPDeleteView):
    model = Product
    permission_required = "shop.delete_product"  # refuses the request
```

Without that second half, anyone who knows or guesses the URL can POST to the delete
view whether or not the button was drawn for them. django-mvp deliberately ships no
authorization layer of its own. Reach for:

- `LoginRequiredMixin`, for pages that need any authenticated user.
- `PermissionRequiredMixin`, for Django's model-level permissions.
- `UserPassesTestMixin`, for a one-off predicate.
- [django-guardian](https://django-guardian.readthedocs.io/) or
  [django-rules](https://github.com/dfunckt/django-rules), for object-level rules.

Where the predicate already exists on the target view, call it from the display flag so
the rule stays in one place:

```python
def show_delete_action(self, user):
    return user.has_perm("shop.delete_product")
```

> **Renamed in 0.16, and the old names are no longer read.** These attributes
> were `has_<action>_permission`. A view that still sets one raises
> `ImproperlyConfigured` naming the view and the attribute to rename. It raises
> rather than ignoring the old name, because ignoring it would draw a link the
> project had switched off. Renaming the attribute is the whole migration — the
> accepted values and the callable signature are unchanged.

## htmx

With [django-htmx](https://django-htmx.readthedocs.io/) installed (`pip install
'django-mvp[htmx]'`), `HtmxFormMixin` (`mvp.views.htmx`) upgrades form views: invalid submissions
re-render only the form partial, successful ones return an `HX-Redirect` or a
success partial, and server-triggered events go out via `HX-Trigger`. A request is an
htmx request when it carries the `HX-Request` header, as it does on a list page, so
`HtmxMiddleware` is not needed. The views degrade gracefully when the request isn't from
htmx. Importing `mvp.views.htmx` without django-htmx raises `ImproperlyConfigured`,
naming the command to install it.

List pages update in place with no setup and without django-htmx: see
[Updating in place](#updating-in-place).

The htmx library itself ships with django-mvp, in the bundled front-end runtime, so you
do not add a script tag for it. It runs on every page, which means `hx-*` attributes are
live anywhere in your markup. If a page of yours renders HTML you did not author, such as
user-submitted rich text, sanitize it as you already would, and be aware that `hx-*`
attributes are now among the things worth stripping. htmx's own defaults
apply unchanged, including `selfRequestsOnly`, which keeps htmx requests on your own
origin. While a request is in flight the header shows a spinner, described in
[Loading indicator](layout.md#loading-indicator).

## Error handlers

```python
# urls.py
handler400 = "mvp.views.bad_request"
handler403 = "mvp.views.permission_denied"
handler404 = "mvp.views.not_found"
handler500 = "mvp.views.server_error"
```

Styled error pages, no sidebar, with a home link and (on the 500 page) a support
contact from `DEFAULT_FROM_EMAIL`.
