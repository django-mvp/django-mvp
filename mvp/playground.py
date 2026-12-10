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
            attribute, such as ``local_menu``.
        key: The value is one key of a dict attribute, such as ``"cols"`` of
            ``grid``. Several fields can share the attribute, a key each.
        drops: Keys of that dict the field's key replaces, taken out when it
            is set: a desktop column count set at ``lg`` drops ``md`` and ``xl``.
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
        key: str | None = None,
        drops: tuple = (),
        **kwargs,
    ):
        kwargs.setdefault("required", False)
        super().__init__(*args, **kwargs)
        self.attribute = attribute
        self.attributes = attributes
        self.context = context
        self.values = values or {}
        self.key = key
        self.drops = tuple(drops)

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
        if value == self.values["on"] and type(value) is type(self.values["on"]):
            return "on"
        if value == self.values[""] and type(value) is type(self.values[""]):
            return ""
        # Anything else reads as on when it is as truthy as the on value.
        return "on" if bool(value) == bool(self.values["on"]) else ""


class Text(SettingMixin, forms.CharField):
    """A line of text, sent as the reader stops typing.

    It starts filled with the page's own text, and what it holds is always
    what the page draws: emptied, that part of the page is left out.
    """

    kind = "text"

    def from_python_value(self, value):
        """Return the text, or nothing for an empty value."""
        return "" if value is None else str(value)


class Number(SettingMixin, forms.IntegerField):
    """A whole number. Left empty, the view gets ``None``."""

    kind = "number"

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("min_value", 1)
        super().__init__(*args, **kwargs)

    def to_python_value(self, raw):
        """Return the number, or ``None`` for an empty box."""
        return int(raw) if str(raw).strip() else None

    def from_python_value(self, value):
        """Return the number as text, or nothing for ``None``."""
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
    ("inline", _("Inline")),
    ("default", _("Default")),
    ("centred", _("Centred")),
    ("compact", _("Compact")),
]
PAGE_WIDTHS = [
    ("narrow", _("Narrow")),
    ("medium", _("Medium")),
    ("wide", _("Wide")),
    ("full", _("Full")),
    ("fill", _("Fill")),
]


class PageSettings(PlaygroundForm):
    """The settings every django-mvp page has: its title and its size.

    Subclass it and add the settings of your own view.
    """

    page_title = Text(label=_("Title"))
    page_eyebrow = Text(label=_("Eyebrow"))
    page_lead = Text(label=_("Lead"), widget=forms.Textarea(attrs={"rows": 2}))
    page_title_layout = Choice(label=_("Title layout"), choices=TITLE_LAYOUTS)
    page_width = Choice(
        label=_("Size"),
        help_text=_("Fill takes the whole screen, its height too."),
        choices=PAGE_WIDTHS,
        values={width.value: width for width in PageWidth},
    )

    page_info = Toggle(label=_("Info button"), values=("", _("What this page is for, in a few lines.")))
    # Declared last so it is applied last: hidden wins over any title text.
    hide_title = Toggle(
        label=_("Hide page title"),
        attribute="page_title",
        values=(None, False),
        help_text=_("page_title = False: the page draws no title at all."),
    )

    sections = [
        (
            _("Page title"),
            ["hide_title", "page_eyebrow", "page_title", "page_lead", "page_title_layout", "page_info"],
        ),
        (_("Page"), ["page_width"]),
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
    a :class:`PlaygroundForm`. Each field names a setting of the view, and
    starts at what the page draws without the panel: the attribute's value,
    or what its getter (``get_page_title()`` and the like) works out. So a
    playground never repeats the view's settings, and the panel always shows
    what the page uses.

    A value the reader sends is what the page uses, empty text included: an
    emptied title leaves the title out, where setting the attribute to an
    empty string would fall back to the view's own. Values a field keeps for
    the view (``attribute=False``) are in ``self.playground``.

    The values that differ from the view's own are kept in the address, so a
    link reproduces them, and in the session, so the page's own forms and
    links, which drop the address's query, keep them. ``?<prefix>-reset``
    returns to the view's own settings.

    Not for a production site: see the module's notes.
    """

    playground_form_class: type[PlaygroundForm] | None = None
    #: Prefix of the panel's fields in the address, so they never meet the
    #: page's own parameters (``page``, ``q`` and the filters).
    playground_prefix = "set"
    playground_title = _("Configure this page")
    #: The class name the panel's code uses. Defaults to the view's own.
    playground_class_name: str | None = None

    def setup(self, request, *args, **kwargs):
        """Apply the values the reader sent before the view runs."""
        super().setup(request, *args, **kwargs)  # type: ignore[misc]
        self.playground = {}
        self.playground_context = {}
        self._playground_applied: dict[str, Any] = {}
        if self.playground_form_class is None:
            return
        self._apply_playground()

    # -- reading what was sent ------------------------------------------------

    @property
    def playground_session_key(self) -> str:
        """The session key this page's choice is kept under."""
        return f"mvp.playground:{self.request.path}"  # type: ignore[attr-defined]

    def get_playground_form(self, data=None) -> PlaygroundForm:
        """Build the settings form, bound to ``data`` when given."""
        return self.playground_form_class(data=data, prefix=self.playground_prefix)  # type: ignore[misc]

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

    def _sent(self) -> dict[str, str]:
        request = self.request  # type: ignore[attr-defined]
        prefix = f"{self.playground_prefix}-"
        if f"{prefix}reset" in request.GET:
            request.session.pop(self.playground_session_key, None)
            return {}
        query = request.GET
        found = {key[len(prefix) :]: query.getlist(key)[-1] for key in query if key.startswith(prefix)}
        if found:
            return found
        return dict(request.session.get(self.playground_session_key, {}))

    def _fixed_default(self, field) -> str:
        """The starting value of a field that sets no attribute, or a preset."""
        if field.initial is not None:
            return field.initial
        if isinstance(field, forms.ChoiceField) and field.choices:
            return str(list(field.choices)[0][0])
        return ""

    def _apply_playground(self):
        form = self.get_playground_form()
        self.playground_form = form
        self.playground_sent = {}
        for name, raw in self._sent().items():
            field = form.fields.get(name)
            if field is None:
                continue
            try:
                field.clean(raw)
            except forms.ValidationError:
                continue  # a value the form refuses is left to the view
            self.playground_sent[name] = raw
        for name, field in form.fields.items():
            target = self._target(name, field)
            if name not in self.playground_sent:
                if target is None or target[0] == "attributes":
                    self.playground[name] = field.to_python_value(self._fixed_default(field))
                continue
            value = field.to_python_value(self.playground_sent[name])
            self.playground[name] = value
            if target is None:
                continue
            kind, where = target
            if kind == "attributes":
                for attribute, item in (value or {}).items():
                    self._set(attribute, item)
            elif kind == "context":
                self.playground_context[where] = value
            elif field.key:
                current = dict(getattr(self, where, None) or {})
                for dropped in field.drops:
                    current.pop(dropped, None)
                current[field.key] = value
                self._set(where, current)
            else:
                self._set(where, value)
                getter = f"get_{where}"
                if (isinstance(field, Text) or value is False) and callable(getattr(type(self), getter, None)):
                    # A getter falls back to the view's own text when the
                    # attribute is empty, so it answers with the text itself.
                    self._set(getter, lambda value=value: value)

    def _set(self, attribute, value):
        self._playground_applied[attribute] = value
        setattr(self, attribute, value)

    # -- the view's own values ------------------------------------------------

    def _own_value(self, name, field):
        """Return the raw value standing for what the page draws without the panel."""
        target = self._target(name, field)
        if target is None or target[0] == "attributes":
            return self._fixed_default(field)
        if target[0] == "context":
            return self._fixed_default(field)
        attribute = target[1]
        # Lift the panel's values off the view for a moment, so its getters
        # answer as the view alone would.
        lifted = {key: self.__dict__.pop(key) for key in self._playground_applied if key in self.__dict__}
        try:
            value = getattr(type(self), attribute, None)
            getter = getattr(type(self), f"get_{attribute}", None)
            if callable(getter):
                try:
                    if list(inspect.signature(getter).parameters) == ["self"]:
                        value = getter(self)
                except Exception:  # noqa: BLE001 - a getter this view can't answer yet
                    pass
        finally:
            self.__dict__.update(lifted)
        if inspect.isfunction(value):
            return self._fixed_default(field)
        if field.key:
            own = dict(value or {})
            found = [own[k] for k in (field.key, *field.drops) if k in own]
            value = max(found) if found else None
        if isinstance(field, Text):
            return "" if value is None else str(value)
        raw = field.from_python_value(value)
        return self._fixed_default(field) if raw is None else raw

    def _resolve_playground(self):
        """Work out every field's value, what changed, and the code, once the view has run."""
        form = self.playground_form
        self.playground_own = {name: self._own_value(name, field) for name, field in form.fields.items()}
        self.playground_raw = {**self.playground_own, **self.playground_sent}
        self.playground_changes = {
            name: raw for name, raw in self.playground_sent.items() if raw != self.playground_own[name]
        }
        self.request.session[self.playground_session_key] = self.playground_changes  # type: ignore[attr-defined]
        lines = []
        keyed_written = set()
        for name, raw in self.playground_changes.items():
            field = form.fields[name]
            target = self._target(name, field)
            if target is None:
                continue
            if field.key:
                if target[1] not in keyed_written:
                    keyed_written.add(target[1])
                    lines.append(f"{target[1]} = {python_source(getattr(self, target[1]))}")
                continue
            value = field.to_python_value(raw)
            kind, where = target
            if kind == "attributes":
                lines += [f"{attribute} = {python_source(item)}" for attribute, item in (value or {}).items()]
            elif kind == "context":
                lines.append(f"# {where} = {python_source(value)} in the template context")
            elif where == "page_title" and name != "hide_title" and "hide_title" in self.playground_changes:
                continue  # a hidden title's text doesn't matter
            elif isinstance(field, Text) and value == "":
                lines.append(f'def get_{where}(self):\n        return ""')
            else:
                lines.append(f"{where} = {python_source(value)}")
        self.playground_code_lines = lines

    # -- drawing the panel ----------------------------------------------------

    def get_playground_badges(self) -> dict[str, dict[str, Any]]:
        """Return a badge for some choices, as ``{field: {value: badge}}``.

        A count beside "All", for instance, so the reader knows how many
        records there are.
        """
        return {}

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
        self._resolve_playground()
        badges = self.get_playground_badges()
        sections = []
        for title, bound_fields in self.playground_form.grouped():
            items = []
            for bound in bound_fields:
                field = bound.field
                raw = self.playground_raw[bound.name]
                choices = list(getattr(field, "choices", []))
                items.append(
                    {
                        "kind": field.kind,
                        "name": bound.html_name,
                        "id": bound.auto_id,
                        "label": field.label or bound.name.replace("_", " ").capitalize(),
                        "help": field.help_text,
                        "value": raw,
                        "changed": bound.name in self.playground_changes,
                        "demo_only": self._target(bound.name, field) is None,
                        "textarea": isinstance(field.widget, forms.Textarea),
                        "choices": [
                            {
                                "value": str(value),
                                "label": label,
                                "checked": str(value) == raw,
                                "badge": badges.get(bound.name, {}).get(str(value)),
                            }
                            for value, label in choices
                        ],
                        # Joined buttons fit a few short labels; more, or longer, get a menu.
                        "buttons": len(choices) <= 5 and sum(len(str(label)) for _v, label in choices) <= 32,
                        "on": raw == "on",
                    }
                )
            sections.append({"title": title, "fields": items})
        context["playground"] = {
            "title": self.playground_title,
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
