"""The form fields of a playground's settings form.

Each field aims at one setting of the view and converts between the string the
form sends and the Python value the view holds.
"""

from __future__ import annotations

from typing import Any

from django import forms

#: Where a field sends its value by default: the view attribute of the same name.
SAME_NAME = object()


class SettingMixin:
    """What every playground field adds to a Django form field.

    Args:
        attribute: The view attribute the value is set on. Left out, a field sets
            the attribute of its own name when the view has one. ``False`` keeps
            the value for the view to read itself, from ``self.playground``.
        attributes: The value is a dict of several view attributes, set together.
            A choice between presets uses it.
        context: A template context variable the value is put in instead of an
            attribute.
        key: The value is one key of a dict attribute. Several fields can share
            the attribute, a key each.
        drops: Keys of that dict the field's key replaces, taken out when it is
            set.
        values: The Python value each submitted value stands for. It can be
            ``None``, a number, an enum member, a list, a dict or a class.
    """

    def __init__(
        self,
        *args,
        attribute: Any = SAME_NAME,
        attributes: bool = False,
        context: str | None = None,
        values: dict | None = None,
        key: str | None = None,
        drops: tuple | list = (),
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
        """Return the submitted value a Python value stands for, or ``None``."""
        for raw, python in self.values.items():
            if python == value:
                return raw
        offered = [str(code) for code, label in getattr(self, "choices", [])]
        if value is not None and str(value) in offered:
            return str(value)
        return None


class Choice(SettingMixin, forms.ChoiceField):
    """One of a few values, drawn as buttons or as a menu."""

    kind = "choice"


class Toggle(SettingMixin, forms.BooleanField):
    """On or off. ``values=(off, on)`` sets something other than a boolean."""

    kind = "toggle"

    def __init__(self, *args, values: tuple | None = None, **kwargs):
        mapping = (
            {"": values[0], "on": values[1]} if values else {"": False, "on": True}
        )
        super().__init__(*args, values=mapping, **kwargs)

    def to_python_value(self, raw):
        """Return the on or off value."""
        return self.values["on" if self.to_python(raw) else ""]

    def from_python_value(self, value):
        """Return ``"on"`` or ``""`` for a value the view holds, or ``None``."""
        if callable(value):
            return None
        for raw in ("on", ""):
            held = self.values[raw]
            if value == held and type(value) is type(held):
                return raw
        return "on" if bool(value) == bool(self.values["on"]) else ""


class Text(SettingMixin, forms.CharField):
    """A line of text. What it holds, empty included, is what the page draws."""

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
        return self.to_python(str(raw).strip())

    def from_python_value(self, value):
        """Return the number as text, or nothing for ``None``."""
        return "" if value is None else str(value)
