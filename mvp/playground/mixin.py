"""The mixin that turns a view into a playground.

``PlaygroundMixin`` applies the values a reader sends before the view reads its
settings, works out the value each field starts at, and puts the panel's data in
the template context.
"""

from __future__ import annotations

import contextlib
import inspect
from typing import Any
from urllib.parse import urlencode

from django import forms
from django.utils.encoding import escape_uri_path
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _

from mvp.playground.fields import SAME_NAME, Text
from mvp.playground.forms import PlaygroundForm
from mvp.playground.source import ViewSource
from mvp.views.edit import MVPModelFormBase

#: The most options a choice can have and still be drawn as buttons.
MAX_BUTTONS = 5

#: The most characters the labels of those options can total.
MAX_BUTTON_LABEL_LENGTH = 32


class PlaygroundMixin:
    """Give a view a Configure panel that changes its settings live.

    Put it first among the view's bases and set ``playground_form_class`` to a
    :class:`~mvp.playground.PlaygroundForm`. Each field names a setting of the
    view and starts at what the page draws without the panel: the attribute's
    value, or what its getter (``get_page_title()`` and the like) works out.

    A value the reader sends is what the page uses, empty text included: an
    emptied title leaves the title out, where setting the attribute to an empty
    string would fall back to the view's own. Values a field keeps for the view
    (``attribute=False``) are in ``self.playground``.

    The values that differ from the view's own are kept in the address, so a link
    reproduces them, and in the session, so the page's own forms and links, which
    drop the address's query, keep them. A site with no session support works from
    the address alone.

    Only fields the form declares are read from the request. Nothing else a
    reader sends reaches the view or the template context.

    Not for a production site: see :mod:`mvp.playground`.

    Attributes:
        playground_form_class: The settings form. Without one the view is drawn as
            it would be without the mixin.
        playground_prefix: The prefix of the panel's fields in the address, so
            they never meet the page's own parameters.
        playground_title: The heading of the panel.
        playground_class_name: The name the code shown gives the class. Left
            out, it is the view's own name.
    """

    playground_form_class: type[PlaygroundForm] | None = None
    playground_prefix = "set"
    playground_title = _("Configure this page")
    playground_class_name: str | None = None

    def setup(self, request, *args, **kwargs):
        """Apply the values the reader sent before the view runs."""
        super().setup(request, *args, **kwargs)  # type: ignore[misc]
        self.playground = {}
        self.playground_context = {}
        self.playground_applied: dict[str, Any] = {}
        self.playground_sent: dict[str, str] = {}
        if self.playground_form_class is not None:
            self.playground_apply()

    # -- reading what was sent ------------------------------------------------

    @property
    def playground_session_key(self) -> str:
        """The session key this page's configuration is kept under."""
        return f"mvp.playground:{self.request.path}"  # type: ignore[attr-defined]

    def get_playground_form(self, data=None) -> PlaygroundForm:
        """Return the settings form, bound to ``data`` when given."""
        return self.playground_form_class(  # type: ignore[misc]
            data=data, prefix=self.playground_prefix
        )

    def playground_session(self):
        """Return the session, or ``None`` on a site with no session support."""
        return getattr(self.request, "session", None)  # type: ignore[attr-defined]

    def playground_target(self, name, field):
        """Return where a field's value goes, as ``(kind, where)``, or ``None``.

        ``None`` means the field aims at no setting: its value is only kept in
        ``self.playground`` for the view's own code.

        Args:
            name: The field's name in the form.
            field: The form field.

        Returns:
            ``("attributes", None)``, ``("context", name)``, ``("attribute", name)``
            or ``None``.
        """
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

    def playground_sent_values(self) -> dict[str, str]:
        """Return the raw values the reader sent, or the ones the session kept.

        Values in the address replace the session's. Of a value sent twice, the
        last counts. Reset, sent with any other value, wins: the view's own
        settings are drawn and the session's are not read.

        Returns:
            The raw values by field name, without the prefix.
        """
        query = self.request.GET  # type: ignore[attr-defined]
        prefix = f"{self.playground_prefix}-"
        found = {
            key[len(prefix) :]: query.getlist(key)[-1]
            for key in query
            if key.startswith(prefix)
        }
        if f"{prefix}reset" in query:
            return {}
        if found:
            return found
        session = self.playground_session()
        return dict(session.get(self.playground_session_key, {})) if session else {}

    def playground_fixed_default(self, field) -> str:
        """Return the value a field starts at when it has no setting to read."""
        if field.initial is not None:
            return field.initial
        choices = list(getattr(field, "choices", []))
        if isinstance(field, forms.ChoiceField) and choices:
            return str(choices[0][0])
        return ""

    # -- applying it ----------------------------------------------------------

    def playground_apply(self):
        """Validate what was sent and set it on the view."""
        form = self.get_playground_form()
        self.playground_form = form
        for name, raw in self.playground_sent_values().items():
            field = form.fields.get(name)
            if field is None:
                continue
            try:
                field.clean(raw)
            except forms.ValidationError:
                continue  # a value the form refuses is left to the view
            if field.kind == "toggle":
                raw = "on" if field.to_python(raw) else ""
            if raw != self.playground_own_value(name, field):
                self.playground_sent[name] = raw
        for name, field in form.fields.items():
            target = self.playground_target(name, field)
            if name not in self.playground_sent:
                if target is None or target[0] == "attributes":
                    self.playground[name] = field.to_python_value(
                        self.playground_fixed_default(field)
                    )
                continue
            value = field.to_python_value(self.playground_sent[name])
            self.playground[name] = value
            if target is not None:
                self.playground_aim(field, target, value)

    def playground_aim(self, field, target, value):
        """Put one value where its field aims it."""
        kind, where = target
        if kind == "attributes":
            for attribute, item in (value or {}).items():
                self.playground_set(attribute, item)
        elif kind == "context":
            self.playground_context[where] = value
        elif field.key:
            current = dict(getattr(self, where, None) or {})
            for dropped in field.drops:
                current.pop(dropped, None)
            current[field.key] = value
            self.playground_set(where, current)
        elif field.kind == "toggle" and self.playground_keeps_text(where, value):
            return
        else:
            self.playground_set(where, self.playground_escaped(where, value))
            getter = f"get_{where}"
            if (isinstance(field, Text) or value is False) and callable(
                getattr(type(self), getter, None)
            ):
                # A getter falls back to the view's own text when the attribute is
                # empty, so it answers with the value itself.
                self.playground_set(getter, lambda: value)

    def playground_escaped(self, attribute, value):
        """Return the value to set, with ``%`` doubled where the view formats it.

        A model form or delete view fills the title in with the model's name, so
        a ``%`` the reader typed is doubled to stay as typed.

        Args:
            attribute: The view attribute the value is about to be set on.
            value: The value the field stands for.

        Returns:
            The value, escaped when it is a title on a model form or delete view.
        """
        if (
            attribute == "page_title"
            and isinstance(value, str)
            and isinstance(self, MVPModelFormBase)
        ):
            return value.replace("%", "%%")
        return value

    def playground_keeps_text(self, attribute, value) -> bool:
        """Say whether a switch's text would replace text the view already has.

        Switching an info button on shows the text the form declares only when the
        view has none of its own.

        Args:
            attribute: The view attribute a value is about to be set on.
            value: The value the field stands for.

        Returns:
            ``True`` when the view already has text there and ``value`` is text, or a
            dictionary whose ``text`` is.
        """
        text = value.get("text") if isinstance(value, dict) else value
        return (
            isinstance(text, (str, Promise))
            and bool(text)
            and bool(getattr(self, attribute, None))
        )

    def playground_set(self, attribute, value):
        """Set an attribute on the view, remembering that the panel did."""
        self.playground_applied[attribute] = value
        setattr(self, attribute, value)

    # -- the view's own values ------------------------------------------------

    def playground_own_value(self, name, field) -> str:
        """Return the raw value standing for what the page draws without the panel."""
        target = self.playground_target(name, field)
        if target is None or target[0] in {"attributes", "context"}:
            return self.playground_fixed_default(field)
        attribute = target[1]
        # Lift the panel's values off the view for a moment, so its getters answer
        # as the view alone would.
        lifted = {
            key: self.__dict__.pop(key)
            for key in self.playground_applied
            if key in self.__dict__
        }
        try:
            value = getattr(type(self), attribute, None)
            getter = getattr(type(self), f"get_{attribute}", None)
            if callable(getter) and list(inspect.signature(getter).parameters) == [
                "self"
            ]:
                # A getter this view can't answer yet leaves the attribute's value.
                with contextlib.suppress(Exception):
                    value = getter(self)
        finally:
            self.__dict__.update(lifted)
        if inspect.isfunction(value):
            return self.playground_fixed_default(field)
        if field.key:
            own = dict(value or {})
            found = [own[key] for key in (field.key, *field.drops) if key in own]
            value = max(found) if found else None
        if isinstance(field, Text):
            return "" if value is None else str(value)
        raw = field.from_python_value(value)
        return self.playground_fixed_default(field) if raw is None else raw

    def playground_resolve(self):
        """Work out each field's value and what changed, and keep the changes."""
        form = self.playground_form
        self.playground_own = {
            name: self.playground_own_value(name, field)
            for name, field in form.fields.items()
        }
        self.playground_raw = {**self.playground_own, **self.playground_sent}
        self.playground_changes = {
            name: raw
            for name, raw in self.playground_sent.items()
            if raw != self.playground_own[name]
        }
        session = self.playground_session()
        if session is None:
            return
        key = self.playground_session_key
        if self.playground_changes:
            if session.get(key) != self.playground_changes:
                session[key] = self.playground_changes
        elif key in session:
            del session[key]

    # -- drawing the panel ----------------------------------------------------

    def get_playground_badges(self) -> dict[str, dict[str, Any]]:
        """Return a badge for some choices, as ``{field: {value: badge}}``.

        A count beside "All", for instance, tells the reader how many records
        there are.

        Returns:
            A dict of dicts, by field name and then by the choice's value.
        """
        return {}

    def get_playground_query(self, changes: dict[str, str] | None = None) -> str:
        """Return the changes as a query string, with the prefix on each name."""
        changes = self.playground_changes if changes is None else changes
        return urlencode(
            {f"{self.playground_prefix}-{key}": value for key, value in changes.items()}
        )

    def get_playground_url(self, changes: dict[str, str] | None = None) -> str:
        """Return the page's address carrying the changes, or the current ones."""
        query = self.get_playground_query(changes)
        path = self.request.path  # type: ignore[attr-defined]
        return f"{path}?{query}" if query else path

    def get_playground_code(self) -> str:
        """Return the view class that draws the page as it is configured."""
        return ViewSource(self).render()

    def playground_item(self, bound, badges) -> dict[str, Any]:
        """Return what the panel draws for one field."""
        field = bound.field
        raw = self.playground_raw[bound.name]
        choices = list(getattr(field, "choices", []))
        return {
            "kind": field.kind,
            "name": bound.html_name,
            "id": bound.auto_id,
            "label": field.label or bound.name.replace("_", " ").capitalize(),
            "help": field.help_text,
            "value": raw,
            "changed": bound.name in self.playground_changes,
            "demo_only": self.playground_target(bound.name, field) is None,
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
            "buttons": len(choices) <= MAX_BUTTONS
            and sum(len(str(label)) for value, label in choices)
            <= MAX_BUTTON_LABEL_LENGTH,
            "on": raw == "on",
        }

    def get_context_data(self, **kwargs):
        """Add the panel, and any setting a field puts in the context."""
        context = super().get_context_data(**kwargs)  # type: ignore[misc]
        if self.playground_form_class is None:
            return context
        context.update(self.playground_context)
        self.playground_resolve()
        badges = self.get_playground_badges()
        path = self.request.path  # type: ignore[attr-defined]
        context["playground"] = {
            "title": self.playground_title,
            "sections": [
                {
                    "title": title,
                    "fields": [self.playground_item(bound, badges) for bound in fields],
                }
                for title, fields in self.playground_form.grouped()
            ],
            "changes": len(self.playground_changes),
            "code": self.get_playground_code(),
            "url": self.get_playground_url(),
            "reset_url": f"{path}?{self.playground_prefix}-reset=1",
            "action": path,
            "prefix": self.playground_prefix,
        }
        return context

    def render_to_response(self, context, **response_kwargs):
        """Push the address of the configuration when the panel asked for the page.

        The address is relative, a query on the page the reader is on, so it
        holds the changed values and nothing of the path.

        Args:
            context: The template context.
            **response_kwargs: Passed on to the response.

        Returns:
            The response, with ``HX-Push-Url`` when the panel asked for the page.
        """
        response = super().render_to_response(  # type: ignore[misc]
            context, **response_kwargs
        )
        request = self.request  # type: ignore[attr-defined]
        if (
            self.playground_form_class is not None
            and "X-MVP-Playground" in request.headers
        ):
            query = self.get_playground_query()
            response["HX-Push-Url"] = (
                f"?{query}" if query else escape_uri_path(request.path)
            )
        return response
