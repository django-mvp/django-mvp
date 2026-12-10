"""Write the view a reader's configuration describes, as Python source.

``python_source`` writes one value. ``ViewSource`` writes the class: the settings
the playground class declares, then each value the panel changed, then the
methods those values need.
"""

from __future__ import annotations

import enum
import inspect
import re
from typing import Any

from django.utils.functional import Promise

import mvp.views

LAZY_IMPORT = "from django.utils.translation import gettext_lazy as _"

QUOTE_OR_ESCAPE = re.compile(r'\\.|"')


def quoted(text: str) -> str:
    """Write text between double quotes, as the repository's style has it.

    Args:
        text: The text to write.

    Returns:
        A string literal that reads back as ``text``.
    """
    written = repr(text)
    if written.startswith('"'):
        return written

    def swap(match: re.Match) -> str:
        return {"\\'": "'", '"': '\\"'}.get(match.group(), match.group())

    return '"' + QUOTE_OR_ESCAPE.sub(swap, written[1:-1]) + '"'


def python_source(value: Any, imports: set[str] | None = None) -> str:
    """Write a value as it would appear in a view's source.

    Text is written in double quotes, so it reads back unchanged. Translatable
    text is marked with ``_()``, enums are written by member and classes by name.
    Each name that needs an import adds its import line to ``imports``.

    Args:
        value: The value to write.
        imports: A set the import lines the source needs are added to.

    Returns:
        The source of the value.
    """
    imports = set() if imports is None else imports
    if isinstance(value, enum.Enum):
        imports.add(f"from {type(value).__module__} import {type(value).__name__}")
        return f"{type(value).__name__}.{value.name}"
    if inspect.isclass(value):
        if value.__module__ != "builtins":
            imports.add(f"from {value.__module__} import {value.__name__}")
        return value.__name__
    if isinstance(value, Promise):
        imports.add(LAZY_IMPORT)
        return f"_({quoted(str(value))})"
    if isinstance(value, list):
        return "[" + ", ".join(python_source(item, imports) for item in value) + "]"
    if isinstance(value, tuple):
        inner = ", ".join(python_source(item, imports) for item in value)
        return f"({inner},)" if len(value) == 1 else f"({inner})"
    if isinstance(value, dict):
        inner = ", ".join(
            f"{python_source(key, imports)}: {python_source(item, imports)}"
            for key, item in value.items()
        )
        return "{" + inner + "}"
    if isinstance(value, str):
        return quoted(value)
    return repr(value)


class ViewSource:
    """The class a playground view's configuration comes to.

    Args:
        view: The playground view, once its values are applied.
    """

    def __init__(self, view):
        self.view = view
        self.imports: set[str] = set()

    def name(self) -> str:
        """Return the class name: the view's, or the one it chose."""
        return self.view.playground_class_name or type(self.view).__name__

    def base(self) -> str:
        """Return the django-mvp view the playground view extends, and import it."""
        for klass in type(self.view).__mro__[1:]:
            if klass.__module__.startswith("mvp.views") and klass.__name__.startswith(
                "MVP"
            ):
                home = "mvp.views" if hasattr(mvp.views, klass.__name__) else None
                self.imports.add(
                    f"from {home or klass.__module__} import {klass.__name__}"
                )
                return klass.__name__
        return "View"

    def writable(self, value: Any) -> bool:
        """Say whether a value can be written as source."""
        if isinstance(value, (list, tuple)):
            return all(self.writable(item) for item in value)
        if isinstance(value, dict):
            return all(self.writable(item) for item in value.values())
        return (
            value is None
            or inspect.isclass(value)
            or isinstance(value, (str, int, float, enum.Enum, Promise))
        )

    def declared(self) -> dict[str, str]:
        """Return the settings the playground class declares in its own body.

        Returns:
            The line that writes each setting, by the setting's name.
        """
        lines = {}
        for attribute, value in vars(type(self.view)).items():
            if attribute.startswith(("_", "playground_")) or not self.writable(value):
                continue
            lines[attribute] = f"{attribute} = {python_source(value, self.imports)}"
        return lines

    def changed(self) -> tuple[dict[str, str], list[str]]:
        """Return what the panel changed: its settings, then the methods it needs.

        Returns:
            The line that writes each changed setting, by the setting's name, and
            the methods that go with the settings.
        """
        view = self.view
        applied = view.playground_applied
        getters = {
            name: value()
            for name, value in applied.items()
            if name.startswith("get_") and self.needs_getter(name, value)
        }
        settings = {}
        methods = []
        for attribute, value in applied.items():
            if attribute in getters:
                methods.append(self.getter(attribute, getters[attribute]))
            elif attribute.startswith("get_") and callable(value):
                continue  # the attribute is enough: the view's getter answers it
            elif f"get_{attribute}" not in getters:
                settings[attribute] = (
                    f"{attribute} = {python_source(value, self.imports)}"
                )
        if view.playground_context:
            methods.append(self.context())
        return settings, methods

    def needs_getter(self, name: str, override) -> bool:
        """Say whether a value needs a getter in the code.

        It does when the view's own getter would not answer with it: emptied
        text, which the getter would replace with text of its own, or a getter
        that works its answer out without reading the attribute.

        Args:
            name: The getter's name, such as ``get_page_title``.
            override: The function the panel put in the getter's place.

        Returns:
            ``True`` when the code has to write the getter.
        """
        answer = override()
        if answer == "":
            return True
        view = self.view
        lifted = view.__dict__.pop(name)
        try:
            natural = getattr(type(view), name)(view)
        except Exception:  # a getter that cannot answer yet is no help
            return True
        finally:
            view.__dict__[name] = lifted
        return natural != answer or type(natural) is not type(answer)

    def getter(self, name: str, answer: Any) -> str:
        """Return a method that answers with a value."""
        written = python_source(answer, self.imports)
        return f"\ndef {name}(self):\n    return {written}"

    def context(self) -> str:
        """Return the override that puts the context settings in the context."""
        lines = [
            "def get_context_data(self, **kwargs):",
            "    context = super().get_context_data(**kwargs)",
        ]
        for name, value in self.view.playground_context.items():
            lines.append(
                f"    context[{python_source(name)}] = "
                f"{python_source(value, self.imports)}"
            )
        lines.append("    return context")
        return "\n" + "\n".join(lines)

    def render(self) -> str:
        """Return the class, with its imports."""
        base = self.base()
        settings, methods = self.changed()
        # A setting the panel changed replaces its declared line, so each
        # setting is written once, with the value the page uses.
        body = []
        if settings or methods:
            body = [*{**self.declared(), **settings}.values(), *methods]
        text = "\n".join(
            "    " + line if line else line
            for chunk in body or ["pass"]
            for line in chunk.split("\n")
        )
        header = "\n".join(sorted(self.imports))
        head = f"{header}\n\n\n" if header else ""
        return f"{head}class {self.name()}({base}):\n{text}"
