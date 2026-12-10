# Playgrounds

A playground is a page with a **Configure** button. The button opens a panel listing the
view's settings, such as its width, its title layout, its filters and how many rows it shows
on a page. Each change redraws the page under the open panel, and the panel shows the
Python that gives the page you see, ready to copy into your own view.

Playgrounds are for documentation: a package's demo site, or a project's own pattern library.
django-mvp's demo has one for each kind of page: a list, a form, a detail page and a delete page.

```{warning}
**Keep playgrounds off a production site.** Anyone who can open the page can change how it
draws, and some settings change how much work it does, such as rows per page set to "All".
The panel only accepts the values its form offers, so a visitor can't set anything else. A
playground still has no business on a site your users depend on. Put it behind a login, or
serve it from your demo site only.
```

## Make a page a playground

Put `PlaygroundMixin` first among the view's bases and give it a settings form:

```python
from mvp.playground import Choice, PageSettings, PlaygroundMixin, Toggle
from mvp.views import MVPListView


class ProductListSettings(PageSettings):
    paginate_by = Choice(
        label="Per page",
        choices=[("10", "10"), ("25", "25"), ("off", "All")],
        values={"10": 10, "25": 25, "off": None},
    )
    show_create_action = Toggle(label="Add button")

    sections = [*PageSettings.sections, ("List", ["paginate_by", "show_create_action"])]


class ProductListPlayground(PlaygroundMixin, MVPListView):
    model = Product
    paginate_by = 25
    playground_form_class = ProductListSettings
```

A field named after a view attribute changes that attribute. Each field starts at what the
page draws without the panel, worked out by the view's getter where it has one, so the
playground never repeats the view's settings. The panel is a modal dialog: a click outside
it, Escape or its close button closes it. `PageSettings` already
holds the settings every django-mvp page has: hide the title, its eyebrow, title, lead, layout and info button, and the page's size.

## Fields

| Field | Drawn as | For |
|---|---|---|
| `Choice` | Joined buttons, or a menu for longer lists | One of a few values. `values` maps each submitted value to the Python value the view gets, such as `None`, a number, a dict or a class. |
| `Toggle` | A switch | On or off. `values=(off, on)` sets something other than `False` and `True`. |
| `Number` | A number box | A whole number. Left empty, the view gets `None`. |
| `Text` | A text field | Text, sent once the reader stops typing. It starts filled with the page's own text, and what it holds is what the page draws: emptied, that part is left out. |

Each takes these as well:

- `attribute="other_name"` sets an attribute with a different name.
- `attribute=False` makes it demo data. The view reads it from `self.playground`, for example
  to show five records or none. It never appears in the code.
- `attributes=True` sets several attributes at once from a dict, for a choice between presets.
- `key="cols"` sets one key of a dict attribute, such as `grid`, so several fields can share it. `drops=` names keys it replaces.
- `context="name"` puts the value in the template context, as the detail page's `local_menu` does.

## What the reader gets

- The address carries every setting that differs from the view's own, so **Copy link**
  shares the page exactly as configured, for example from your docs.
- The session keeps the choice, so the page's own search, filters and pager keep it.
- **Reset** returns to the view's own settings.
- **In your view** shows the class that draws the page as it is configured.
