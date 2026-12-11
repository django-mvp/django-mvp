# Playgrounds

A playground is a django-mvp view with a **Configure** panel, where a reader changes the
view's settings and watches the page redraw. The panel is built from a settings form: a Django
form whose fields are the view's settings.

This page covers the settings form, the mixin that applies it and the panel a reader sees.
Playgrounds are for documentation, such as a package's demo site or a project's pattern
library. Do not put one on a production site: every visitor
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

`page_info` is a `Toggle` that declares the dictionary the info button shows when the view has
none of its own. Replace the field in a subclass to change the text:

```python
class MySettings(PageSettings):
    page_info = Toggle(label="Info button", values=({}, {"text": "What this page is for."}))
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
an "All" option shows. The badge is drawn beside that option in the panel:

```python
class ProductListPlayground(PlaygroundMixin, MVPListView):
    def get_playground_badges(self):
        return {"paginate_by": {"off": str(Product.objects.count())}}
```

The changes that differ from the view's own settings are kept in the address and, where the
site has session support, in the session under `mvp.playground:<path>`, so the page's own
links keep them. A site with no session middleware works from the address alone.

How a request is read:

- Values in the address replace what the session kept. An address with no values uses the
  session's. A value sent twice counts as its last.
- `set-reset=1` draws the page with the view's own settings and clears the kept
  configuration for that page. Sent with other values, reset wins.
- Each page keeps its own configuration, under its own path, and one address has one
  configuration for each browser session. The session is written only when the changes
  differ from what it holds, and the key is removed when there are none.
- Setting a field back to the view's own value is no change. A Text the reader empties
  draws that part empty, so an emptied list title leaves the title out, and **Hide page
  title** sets `page_title = False` whatever the title field holds.
- The **Size** field offers every size `PageWidth` has, **Fill** included.

A view that sets `playground_form_class` is drawn with a **Configure** button at the top of
its page and the panel it opens. A view with the mixin and no `playground_form_class`, or
without the mixin, is drawn exactly as before. The example views of this page are in
`tests/test_playground/views.py`, and a test requests one and checks that the button and the
panel are drawn.

## What the reader gets

The **Configure** button sits in the page under the header. It shows how many settings differ
from the view's own, and opens the panel: a modal dialog with one control for each field, set
out in the form's sections.

| Field | Control |
|---|---|
| `Toggle` | a switch |
| `Choice` with a few short options | joined buttons, each with its badge, if any |
| `Choice` with many or long options | a menu |
| `Number` | a number box |
| `Text` | a text box, or a text area when the field's widget is `forms.Textarea` |

Below the controls the panel shows the view class that draws the page as it is now, with a
**Copy** button, and a summary of how many settings have changed. **Copy link** copies an
address that gives the same page, and **Reset** goes back to the view's own settings.

### Taking a configuration away

Every redraw puts the configuration in the browser's address bar, so the page can be
bookmarked or sent. Only the values that differ from the view's own are in it, each as
`set-<field>=<value>`, as a query on the page the reader is on:
`/products/?set-page_width=narrow&set-page_lead=Hello`. **Copy link** copies that address in
full. Opened in another browser, a link with values draws that configuration, with the
fields and the count of changes showing it, and a link with no values draws the view's own
settings.

**Copy** copies the code shown, exactly as shown. The code is the class of the view as
configured. It is named after the view, or `playground_class_name` when the view sets one, and
extends the django-mvp view the playground view is based on, with the imports it needs:

```python
from demo.models import Product
from mvp.views import MVPListView
from mvp.views.base import PageWidth


class ProductListPlayground(MVPListView):
    model = Product
    page_width = PageWidth.NARROW
    page_lead = "Hello"
```

It first writes the settings the playground class declares in its own body, such as `model`
and `fields`, and never the `playground_` settings. Then it writes each changed value, then
the methods those values need. A setting the panel changed replaces the line of the same
setting the class declares, so every setting is written once, with the value the page uses,
and every setting comes before any method:

- one line for each attribute, and a dict that fields share by `key=` once, whole;
- text in double quotes, so a lead with a line break and a quote reads back unchanged;
- translatable text as `_("...")`, with the `gettext_lazy` import, an enum by member name
  and a class by name, each with its import;
- text the reader emptied as a `get_<attribute>()` method that returns nothing, and a value
  a view's own getter would not answer with as a method that returns it;
- context settings as a `get_context_data()` override that puts them in the context;
- on a model form or delete view, a `page_title` with each `%` doubled, because those views
  fill the title in with the model's name. The playground does the same, so the page draws
  the title as typed;
- no line for a value of a field with `attribute=False`.

With no changes the class has nothing to change and its body is `pass`. Pasted into a module
and routed, the class draws the same page as the configured playground.

`mvp.playground.source.python_source(value, imports=None)` writes one value this way, adding
the import lines it needs to the set `imports`. `mvp.playground.source.ViewSource(view)`
writes the whole class for a playground view: `ViewSource(view).render()` returns the code
the panel shows, and `get_playground_code()` is where a view can change it.

Each change redraws the page behind the panel without loading it again, and the panel stays
open with the focus on the control that was changed. A text box is sent once the reader
pauses typing. When a setting brings a script or stylesheet the current page does not have,
such as a different template, the page is loaded in full at the address that gives the same
settings, and the panel opens again. Screen readers are told each time the page was redrawn.

The panel closes on Escape, on a click outside it and with its close button. On a phone it
rises from the foot of the screen and closes when its grab bar is dragged down. Whether it is
open is remembered for the browser tab, so it is open again after a reload. The script and
the styles are in the package's own bundle and stylesheet.

The panel draws two Cotton components, `<c-mvp.playground>` and
`<c-mvp.playground.trigger>`, from `mvp/base.html`, and wraps the page in an element with the
id `mvp-playground-stage` so the page can be redrawn while the panel stays open. Both take the
`playground` context variable the mixin adds. A page draws them only when its view sets
`playground_form_class`, whatever else its context holds under that name. Override them as
any other component to change how they look.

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
