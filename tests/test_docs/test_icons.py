"""Every icon name an example gives is one the package defines, or one it registers.

A name the icon set lacks draws nothing while ``DEBUG`` is on and raises on every
page once it is off, so an example that copies one breaks a project only in
production. See docs/icons.md.
"""

import re

import pytest

from mvp.utils import BS5_ICONS
from tests.test_docs.documents import ROOT, code_blocks, current_documents

DEFINED = {name.strip() for key in BS5_ICONS for name in key.split(",")}

#: ``"icon": "name"`` in a dict, ``icon="name"`` on a component, and
#: ``<c-icon name="name">``.
GIVEN = re.compile(
    r"""(?:["']icon["']\s*:\s*["']|\bicon=["']|<c-icon\s+name=["'])([a-z][\w\-]*)["']"""
)
#: A name an example registers: ``"name, alias": "bi bi-…"``.
REGISTERED = re.compile(r"""["']([\w\-, ]+)["']\s*:\s*["']bi bi-""")

DOCUMENTS = current_documents()
SOURCES = sorted(
    path for path in (ROOT / "mvp").rglob("*.py") if "migrations" not in path.parts
)


def registered_in(example: str) -> set[str]:
    """Return the icon names an example registers for itself."""
    return {
        name.strip() for keys in REGISTERED.findall(example) for name in keys.split(",")
    }


def undefined(example: str) -> set[str]:
    """Return the icon names an example gives that nothing defines."""
    return {
        name
        for name in GIVEN.findall(example)
        if name not in DEFINED and name not in registered_in(example)
    }


class TestIconNames:
    @pytest.mark.parametrize(
        "path", DOCUMENTS, ids=[p.relative_to(ROOT).as_posix() for p in DOCUMENTS]
    )
    def test_every_icon_in_a_document_is_defined_or_registered_in_its_example(
        self, path
    ):
        text = path.read_text(encoding="utf-8")
        blocks = [source for _language, source in code_blocks(text)]
        prose = re.sub(r"^(```|~~~).*?^(```|~~~)\s*$", "", text, flags=re.M | re.S)
        found = set().union(*(undefined(block) for block in blocks), undefined(prose))

        assert not found, f"{path.name} gives icon names the package does not define"

    @pytest.mark.parametrize(
        "path", SOURCES, ids=[p.relative_to(ROOT).as_posix() for p in SOURCES]
    )
    def test_every_icon_in_a_docstring_is_defined_or_registered_in_its_example(
        self, path
    ):
        source = path.read_text(encoding="utf-8")
        docstrings = re.findall(r'"""(.*?)"""', source, flags=re.S)
        found = set().union(*(undefined(docstring) for docstring in docstrings), set())

        assert not found, f"{path.name} gives icon names the package does not define"
