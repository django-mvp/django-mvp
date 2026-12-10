"""Let a reader change a view's settings from the page and watch it redraw.

A playground is a view with a Configure panel. The panel is a Django form whose
fields are the view's settings: ``page_width``, ``paginate_by``,
``toolbar_filters`` and so on. Each change is sent with htmx, the view applies
the chosen values to itself for that request, and the page is drawn again
under the open panel. The panel also writes the Python that gives the page it
shows, so a reader can copy it into their own view.

It exists for documentation: a package's demo site, or a project's pattern
library. **It is not meant for a production site.** Every visitor can change
how the page draws, and a setting such as ``paginate_by`` changes how much
work the page does. The fields only take values the form allows, but put a
playground behind a login, or keep it off a public site, unless that is what
you want.

Example::

    from django import forms
    from mvp.playground import Choice, PageSettings, PlaygroundMixin, Toggle
    from mvp.views import MVPListView


    class ProductListSettings(PageSettings):
        paginate_by = Choice(
            label="Rows per page",
            choices=[("10", "10"), ("25", "25"), ("off", "All")],
            values={"10": 10, "25": 25, "off": None},
        )
        show_create_action = Toggle(label="Add button")

        sections = PageSettings.sections + [("List", ["paginate_by", "show_create_action"])]


    class ProductListPlayground(PlaygroundMixin, MVPListView):
        model = Product
        playground_form_class = ProductListSettings
"""

from __future__ import annotations

import enum
import inspect
from functools import cached_property
from typing import Any
from urllib.parse import urlencode

from django import forms
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _

from mvp.views.base import PageWidth

#: Where a field sends its value: a view attribute of the same name, unless
#: the field names another or says ``attribute=False``.
SAME_NAME = object()


class SettingMixin:
    """What every playground field adds to a Django form field.

    Args:
        attribute: The view attribute the value is set on. Left out, a
            field sets the attribute of its own name when the view has one.
            ``False`` keeps the value for the view to read itself, from
            ``self.playground``: demo data, such as how many records to show.
        attributes: The value is a dict of several view attributes, set
            together. A choice between presets uses it.
        context: A context variable the value is put in instead of an
            attribute, such as ``layout_view``.
        values: The Python value each submitted value stands for. A choice's
            values are strings in the form and the address, and can stand for
            ``None``, a number, a list or a dict on the view.
        help_text: A line under the control.
    """

    def __init__(
        self,
        *args,
        attribute: Any = SAME_NAME,
        attributes: bool = False,
        context: str | None = None,
        values: dict | None = None,
        **kwargs,
    ):
        kwargs.setdefault("required", False)
        super().__init__(*args, **kwargs)
        self.attribute = attribute
        self.attributes = attributes
        self.context = context
        self.values = values or {}

    def to_python_value(self, raw):
        """Return the value the view receives for a submitted value."""
        return self.values.get(raw, raw)

    def from_python_value(self, value):
        """Return the submitted value standing for a value the view holds, or None."""
        for raw, python in self.values.items():
            if python == value:
                return raw
        choices = [str(key) for key, _label in getattr(self, "choices", [])]
        if value is not None and str(value) in choices:
            return str(value)
        return None


class Choice(SettingMixin, forms.ChoiceField):
    """One of a few values. Drawn as joined buttons, or a menu past four."""

    kind = "choice"


class Toggle(SettingMixin, forms.BooleanField):
    """On or off. ``values=(off, on)`` sets something other than a boolean."""

    kind = "toggle"

    def __init__(self, *args, values: tuple | None = None, **kwargs):
        mapping = {"": values[0], "on": values[1]} if values else {"": False, "on": True}
        super().__init__(*args, values=mapping, **kwargs)

    def to_python_value(self, raw):
        """Return the on or off value."""
        return self.values["on" if raw else ""]

    def from_python_value(self, value):
        """Return "on" for a value that reads as on."""
        if callable(value):
            return None
        if value == self.values["on"]:
            return "on"
        if value == self.values[""]:
            return ""
        return "on" if value else ""


class Text(SettingMixin, forms.CharField):
    """A line of text, sent as the reader stops typing."""

    kind = "text"

    def from_python_value(self, value):
        """Return the text, or nothing for an empty value."""
        return "" if value is None else str(value)


class PlaygroundForm(forms.Form):
    """The settings a playground offers, grouped into sections.

    ``sections`` is a list of ``(title, [field names])``. A field in no
    section is shown last, under "More".
    """

    sections: list[tuple[str, list[str]]] = []

    def grouped(self):
        """Return the sections, each with its bound fields."""
        placed = {name for _, names in self.sections for name in names}
        groups = [
            (title, [self[name] for name in names if name in self.fields])
            for title, names in self.sections
        ]
        rest = [self[name] for name in self.fields if name not in placed]
        if rest:
            groups.append((_("More"), rest))
        return [(title, fields) for title, fields in groups if fields]


TITLE_LAYOUTS = [
    ("default", _("Default")),
    ("inline", _("Inline")),
    ("centred", _("Centred")),
    ("compact", _("Compact")),
]
PAGE_WIDTHS = [
    ("narrow", _("Narrow")),
    ("medium", _("Medium")),
    ("wide", _("Wide")),
    ("full", _("Full")),
]
LAYOUT_CODES = [
    ("lHh LpR lff", _("Sidebar full height")),
    ("hHh LpR fff", _("Header across the top")),
    ("hHh lpr fFf", _("Header and footer fixed")),
    ("lhh lpr lff", _("Nothing fixed")),
]


class PageSettings(PlaygroundForm):
    """The settings every django-mvp page has: its title, width and shell.

    Subclass it and add the settings of your own view.
    """

    page_title = Text(label=_("Title"))
    page_eyebrow = Text(label=_("Eyebrow"))
    page_lead = Text(label=_("Lead"), widget=forms.Textarea(attrs={"rows": 2}))
    page_title_layout = Choice(label=_("Title layout"), choices=TITLE_LAYOUTS)
    page_width = Choice(
        label=_("Width"),
        choices=PAGE_WIDTHS,
        values={width.value: width for width in PageWidth},
    )
    layout_view = Choice(
        label=_("Shell"),
        choices=LAYOUT_CODES,
        context="layout_view",
        help_text=_('The layout code: MVP_CONFIG["layout"]["view"].'),
    )

    sections = [
        (_("Title"), ["page_title", "page_eyebrow", "page_lead", "page_title_layout"]),
        (_("Page"), ["page_width", "layout_view"]),
    ]


def python_source(value: Any) -> str:
    """Write a value as it would appear in a view's source.

    Enums as ``PageWidth.NARROW``, classes by name, lazy text as text, and
    lists, tuples and dicts by their parts.
    """
    if isinstance(value, enum.Enum):
        return f"{type(value).__name__}.{value.name}"
    if inspect.isclass(value):
        return value.__name__
    if isinstance(value, Promise):
        value = str(value)
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(value, list):
        return "[" + ", ".join(python_source(item) for item in value) + "]"
    if isinstance(value, tuple):
        inner = ", ".join(python_source(item) for item in value)
        return f"({inner},)" if len(value) == 1 else f"({inner})"
    if isinstance(value, dict):
        inner = ", ".join(f"{python_source(k)}: {python_source(v)}" for k, v in value.items())
        return "{" + inner + "}"
    return repr(value)


class PlaygroundMixin:
    """Give a view a Configure panel that changes its settings live.

    Put it first among the view's bases, and set ``playground_form_class`` to
    a :class:`PlaygroundForm`. Each field names a setting of the view. The
    view's own value is the field's default, so a playground never repeats the
    view's settings.

    The chosen values are set on the view as the request starts, before
    anything reads them, so every method that reads an attribute sees the
    chosen value. Values a field keeps for the view (``attribute=False``) are
    in ``self.playground``.

    The choice is kept in the address, as the values that differ from the
    view's own, so a link reproduces it. It is kept in the session as well,
    so the page's own forms and links, which drop the address's query, keep
    it. ``?<prefix>-reset`` returns to the view's own settings.

    Not for a production site: see the module's notes.
    """

    playground_form_class: type[PlaygroundForm] | None = None
    #: Prefix of the panel's fields in the address, so they never meet the
    #: page's own parameters (``page``, ``q`` and the filters).
    playground_prefix = "set"
    playground_title = _("Configure this page")
    playground_lead = _("Changes apply as you make them. They change this demo only.")
    #: The class name the panel's code uses. Defaults to the view's own.
    playground_class_name: str | None = None

    def setup(self, request, *args, **kwargs):
        """Read the chosen settings and apply them before the view runs."""
        super().setup(request, *args, **kwargs)  # type: ignore[misc]
        self.playground = {}
        self.playground_context = {}
        if self.playground_form_class is None:
            return
        self._apply_playground()

    # -- reading the choice ---------------------------------------------------

    @property
    def playground_session_key(self) -> str:
        """The session key this page's choice is kept under."""
        return f"mvp.playground:{self.request.path}"  # type: ignore[attr-defined]

    def get_playground_form(self, data=None) -> PlaygroundForm:
        """Build the settings form, bound to ``data`` when given."""
        return self.playground_form_class(data=data, prefix=self.playground_prefix)  # type: ignore[misc]

    def get_playground_default(self, name: str, field) -> str:
        """Return the submitted value standing for the view's own setting."""
        if field.initial is not None:
            return field.initial
        if isinstance(field, Text):
            # Text starts empty, the view's own value shown as its placeholder.
            return ""
        target = self._target(name, field)
        if target and target[0] == "attribute":
            own = getattr(type(self), target[1], None)
            raw = None if inspect.isfunction(own) else field.from_python_value(own)
            if raw is not None:
                return raw
        if target and target[0] == "context":
            raw = self.get_playground_context_default(target[1], field)
            if raw is not None:
                return raw
        if isinstance(field, forms.ChoiceField) and field.choices:
            return str(list(field.choices)[0][0])
        return ""

    def get_playground_context_default(self, name: str, field):
        """Return the submitted value a context field starts at.

        ``layout_view`` starts at the project's own layout code.
        """
        if name == "layout_view":
            from mvp.config import MVP_CONFIG

            return field.from_python_value(MVP_CONFIG["layout"]["view"]) or MVP_CONFIG["layout"]["view"]
        return None

    def _target(self, name, field):
        if field.attributes:
            return ("attributes", None)
        if field.context:
            return ("context", field.context)
        if field.attribute is False:
            return None
        attribute = name if field.attribute is SAME_NAME else field.attribute
        if field.attribute is SAME_NAME and not hasattr(type(self), attribute):
            return None
        return ("attribute", attribute)

    @cached_property
    def playground_defaults(self) -> dict[str, str]:
        """Every field's submitted value for the view's own settings."""
        form = self.get_playground_form()
        return {name: self.get_playground_default(name, field) for name, field in form.fields.items()}

    def _submitted(self) -> dict[str, str] | None:
        prefix = f"{self.playground_prefix}-"
        query = self.request.GET  # type: ignore[attr-defined]
        found = {key[len(prefix) :]: query.getlist(key)[-1] for key in query if key.startswith(prefix)}
        found.pop("reset", None)
        return found or None

    def _apply_playground(self):
        request = self.request  # type: ignore[attr-defined]
        reset = f"{self.playground_prefix}-reset" in request.GET
        if reset:
            request.session.pop(self.playground_session_key, None)
        submitted = None if reset else self._submitted()
        if submitted is None and not reset:
            submitted = request.session.get(self.playground_session_key)
        raw = {**self.playground_defaults, **(submitted or {})}
        form = self.get_playground_form(
            data={f"{self.playground_prefix}-{name}": value for name, value in raw.items()}
        )
        form.is_valid()
        # A value the form refuses falls back to the view's own.
        for name in form.errors:
            raw[name] = self.playground_defaults[name]
        if form.errors:
            form = self.get_playground_form(
                data={f"{self.playground_prefix}-{name}": value for name, value in raw.items()}
            )
            form.is_valid()
        self.playground_form = form
        self.playground_raw = raw
        self.playground_changes = {
            name: value for name, value in raw.items() if value != self.playground_defaults.get(name)
        }
        request.session[self.playground_session_key] = self.playground_changes
        self.playground_code_lines = []
        for name, field in form.fields.items():
            value = field.to_python_value(raw[name])
            self.playground[name] = value
            target = self._target(name, field)
            changed = name in self.playground_changes
            # An unchanged setting is left to the view, so a value it works out
            # for itself (a title from the model, a layout from MVP_CONFIG) stays.
            if target is None or not changed:
                continue
            kind, where = target
            if kind == "attributes":
                for attribute, item in (value or {}).items():
                    setattr(self, attribute, item)
                    if changed:
                        self.playground_code_lines.append(f"{attribute} = {python_source(item)}")
            elif kind == "context":
                self.playground_context[where] = value
                if changed:
                    self.playground_code_lines.append(
                        f"# {field.label}: {python_source(value)} — {field.help_text or where}"
                    )
            else:
                setattr(self, where, value)
                if changed:
                    self.playground_code_lines.append(f"{where} = {python_source(value)}")

    # -- drawing the panel ----------------------------------------------------

    def get_playground_placeholder(self, name: str, field) -> str:
        """Return what a text field shows while it is empty: the page's own text."""
        if not isinstance(field, Text):
            return ""
        getter = getattr(self, f"get_{name}", None)
        if callable(getter) and name in self.playground_changes:
            return ""
        try:
            value = getter() if callable(getter) else getattr(self, name, "")
        except Exception:
            value = getattr(type(self), name, "")
        return "" if value is None else str(value)

    def get_playground_url(self, changes: dict[str, str] | None = None) -> str:
        """Return the page's address carrying a choice, the current one by default."""
        changes = self.playground_changes if changes is None else changes
        query = urlencode({f"{self.playground_prefix}-{k}": v for k, v in changes.items()})
        path = self.request.path  # type: ignore[attr-defined]
        return f"{path}?{query}" if query else path

    def get_playground_code(self) -> str:
        """Return the view class that draws the page as it is configured."""
        name = self.playground_class_name or type(self).__name__
        base = next(
            (
                klass.__name__
                for klass in type(self).__mro__[1:]
                if klass.__module__.startswith("mvp.views") and klass.__name__.startswith("MVP")
            ),
            "View",
        )
        lines = self.playground_code_lines or ["# No changes yet."]
        body = "\n".join(f"    {line}" for line in lines)
        return f"class {name}({base}):\n{body}"

    def get_context_data(self, **kwargs):
        """Add the panel, and any setting a field puts in the context."""
        context = super().get_context_data(**kwargs)  # type: ignore[misc]
        if self.playground_form_class is None:
            return context
        context.update(self.playground_context)
        form = self.playground_form
        sections = []
        for title, bound_fields in form.grouped():
            items = []
            for bound in bound_fields:
                field = bound.field
                raw = self.playground_raw[bound.name]
                items.append(
                    {
                        "field": bound,
                        "kind": field.kind,
                        "name": bound.html_name,
                        "id": bound.auto_id,
                        "label": field.label or bound.name.replace("_", " ").capitalize(),
                        "help": field.help_text,
                        "value": raw,
                        "changed": bound.name in self.playground_changes,
                        "demo_only": self._target(bound.name, field) is None,
                        "textarea": isinstance(field.widget, forms.Textarea),
                        "placeholder": self.get_playground_placeholder(bound.name, field),
                        "choices": [
                            {"value": str(value), "label": label, "checked": str(value) == raw}
                            for value, label in getattr(field, "choices", [])
                        ],
                        # Joined buttons fit a few short labels; more, or longer, get a menu.
                        "buttons": len(getattr(field, "choices", [])) <= 4
                        and sum(len(str(label)) for _value, label in getattr(field, "choices", [])) <= 32,
                        "on": raw == "on",
                    }
                )
            sections.append({"title": title, "fields": items})
        context["playground"] = {
            "title": self.playground_title,
            "lead": self.playground_lead,
            "sections": sections,
            "changes": len(self.playground_changes),
            "code": self.get_playground_code(),
            "url": self.get_playground_url(),
            "reset_url": f"{self.request.path}?{self.playground_prefix}-reset=1",  # type: ignore[attr-defined]
            "action": self.request.path,  # type: ignore[attr-defined]
            "prefix": self.playground_prefix,
        }
        return context

    def render_to_response(self, context, **response_kwargs):
        """Push the address of the choice when the panel asked for the page."""
        response = super().render_to_response(context, **response_kwargs)  # type: ignore[misc]
        if self.playground_form_class is not None and "X-MVP-Playground" in self.request.headers:  # type: ignore[attr-defined]
            response["HX-Push-Url"] = self.get_playground_url()
        return response
