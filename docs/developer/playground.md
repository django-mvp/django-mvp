# Playgrounds

A playground is a django-mvp view with a **Configure** panel, where a reader changes the
view's settings and watches the page redraw. The panel is built from a settings form: a Django
form whose fields are the view's settings.

This page covers the settings form and the mixin that applies it. Playgrounds are for documentation, such as a package's
demo site or a project's pattern library. Do not put one on a production site: every visitor
can change how the page draws, and a setting such as `paginate_by` changes how much work the
page does. A field only takes the values the form allows, but keep a playground behind a
login, or off a public site, unless public access is what you want.

## Settings forms

Subclass `PageSettings` for the settings every page has, or `PlaygroundForm` to start empty.

```python
from mvp.playground import Choice, PageSettings, Toggle


class ProductListSettings(PageSettings):
    paginate_by = Choice(
        label="Rows per page",
        choices=[("10", "10"), ("25", "25"), ("off", "All")],
        values={"10": 10, "25": 25, "off": None},
    )
    show_create_action = Toggle(label="Add button")

    sections = [*PageSettings.sections, ("List", ["paginate_by", "show_create_action"])]
```

`PageSettings` offers hide the title (`hide_title`), `page_eyebrow`, `page_title`, `page_lead`,
`page_title_layout`, `page_info` and `page_width`, in a "Page title" section and a "Page"
section. `PAGE_WIDTHS` lists every size `PageWidth` has and `TITLE_LAYOUTS` every title layout
the package ships, so a new size or layout appears in the form without an edit.

`page_info` is a `Toggle` that declares the text the info button shows when the view has none
of its own. Replace the field in a subclass to change the text:

```python
class MySettings(PageSettings):
    page_info = Toggle(label="Info button", values=("", "What this page is for."))
```

### Sections

`sections` is a list of `(title, [field names])`. `grouped()` returns the sections in order,
each with its bound fields. A field in no section is shown in a last group of its own, and a
name that is not a field of the form is skipped.

## Making a view a playground

Put `PlaygroundMixin` first among the view's bases and set `playground_form_class`:

```python
from mvp.playground import PlaygroundMixin
from mvp.views import MVPListView


class ProductListPlayground(PlaygroundMixin, MVPListView):
    model = Product
    playground_form_class = ProductListSettings
```

A reader's choices arrive as `set-<field>` values in the address, for example
`?set-page_width=narrow`. The mixin applies them to the view before the view reads its
settings, as each field aims them. Only fields the form declares are read: any other name in
the address, `template_name` included, changes nothing. A value the form refuses is ignored.
Of a value sent twice, the last counts.

A text field holds exactly what the page draws, so an emptied title leaves the title out and
`hide_title` leaves out the title altogether, even where the view's getter would fall back to
a title of its own. A value of a field with `attribute=False` is in `self.playground`, keyed
by field name, for the view's own code.

Each field starts at what the page draws without the panel: the attribute, or the value of
its getter such as `get_page_title()`. A getter that cannot answer yet gives the first option,
or empty text. The info switch starts on when the view has info text of its own and shows that
text. With none, switching it on shows the text the settings form declares.

Override `get_playground_badges()` to put a badge on a choice, for instance how many records
an "All" option shows:

```python
class ProductListPlayground(PlaygroundMixin, MVPListView):
    def get_playground_badges(self):
        return {"paginate_by": {"off": str(Product.objects.count())}}
```

The changes that differ from the view's own settings are kept in the address and, where the
site has session support, in the session under `mvp.playground:<path>`, so the page's own
links keep them. A site with no session middleware works from the address alone.

## Fields

`Choice`, `Toggle`, `Text` and `Number` are Django form fields (`ChoiceField`, `BooleanField`,
`CharField` and `IntegerField`) that are not required by default. Each aims at one target:

| Argument | The value goes to |
|---|---|
| none | the view attribute of the field's own name |
| `attribute="name"` | another attribute of the view |
| `key="cols"` | one key of a dict attribute. Several fields can share it. |
| `drops=("md", "xl")` | with `key`, keys the field's key replaces, taken out when it is set |
| `attributes=True` | a dict of several attributes, set together (a preset) |
| `context="name"` | a template context variable instead of an attribute |
| `attribute=False` | nothing on the view. The value is kept for the view's own code. |

`values` says which Python value each string the form sends stands for. A choice can stand for
`None`, a number, an enum member, a list, a dict or a class:

```python
page_width = Choice(
    choices=[("narrow", "Narrow"), ("wide", "Wide")],
    values={"narrow": PageWidth.NARROW, "wide": PageWidth.WIDE},
)
```

A `Toggle` takes `values=(off, on)` to stand for something other than `False` and `True`. A
`Number` is a whole number, at least `min_value` (1 unless set), and an empty box stands for
`None`. A `Text` keeps what it is sent, empty included.

Each field converts both ways. `to_python_value(raw)` gives the value the view receives and
`from_python_value(value)` gives the string the form shows for a value the view holds, or
`None` when no choice stands for it. A value the field refuses, such as a choice it does not
offer or a number below its minimum, raises `ValidationError` from `clean()`.

### SettingMixin

`SettingMixin` is what the four fields share: the target arguments above (`attribute`,
`attributes`, `context`, `key`, `drops` and `values`), `to_python_value()` and
`from_python_value()`. Use it with a Django form field to write a field of your own:

```python
from django import forms
from mvp.playground.fields import SettingMixin


class Slug(SettingMixin, forms.SlugField):
    kind = "text"
```
