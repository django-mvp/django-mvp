"""Every name, path, setting and link the documentation gives exists in the code.

These read the documents that describe the package as it is now, and fail with the
file and the name that does not resolve. History files are left out, see
``tests/test_docs/documents.py``.
"""

import importlib
import re
from pathlib import Path

import pytest
from django.template import TemplateDoesNotExist
from django.template.loader import get_template

from mvp.checks import REMOVED_KEYS
from mvp.config import MVP_CONFIG
from tests.test_docs.documents import (
    ROOT,
    anchors,
    code_blocks,
    current_documents,
    text_without_fences,
)

DOCUMENTS = current_documents()
IDS = [path.relative_to(ROOT).as_posix() for path in DOCUMENTS]

#: Components the documentation names that another package provides.
OTHER_PACKAGES_COMPONENTS = {"mvp-tables"}

#: Cotton's own tags, and names the documentation makes up to show a pattern.
NOT_COMPONENTS = {
    "vars",
    "slot",
    "component",
    "portal",
    "your-component",
    "my-page-widget",
}

#: Names a document gives as what a project must stop using, so it need not exist:
#: the document, then the name.
REMOVED_ON_PURPOSE = {
    ("skills/django-mvp/SKILL.md", "app"),
    ("skills/django-mvp/SKILL.md", "mvp.card"),
    ("skills/django-mvp/SKILL.md", "mvp.modal"),
    ("skills/django-mvp/SKILL.md", "mvp.integrations"),
    ("docs/views.md", "mvp.integrations.django_filters.views.MVPFilteredListView"),
    ("docs/integrations.md", "mvp.addons.django-table"),
    ("docs/integrations.md", "mvp.page.table.toolbar"),
    ("specs/004-form-pages/spec.md", "mvp.form"),
}

COMPONENT = re.compile(r"(?:<c-|`c-)([a-z][\w\-]*(?:\.[\w\-]+)*)")


def read(path: Path) -> str:
    """Return a document's text."""
    return path.read_text(encoding="utf-8")


def component_exists(name: str) -> bool:
    """Return whether some installed app has a Cotton component of this name."""
    stem = "cotton/" + name.replace(".", "/").replace("-", "_")
    for candidate in (f"{stem}.html", f"{stem}/index.html"):
        try:
            get_template(candidate)
        except TemplateDoesNotExist:
            continue
        return True
    return False


def resolves(dotted: str) -> bool:
    """Return whether a dotted name is a module, or an attribute of one."""
    parts = dotted.split(".")
    for end in range(len(parts), 0, -1):
        try:
            target = importlib.import_module(".".join(parts[:end]))
        except ImportError:
            continue
        for attribute in parts[end:]:
            if not hasattr(target, attribute):
                return False
            target = getattr(target, attribute)
        return True
    return False


#: A dotted path into the package, written as code. A trailing dot or a file
#: extension means it is a path or a sentence, so is left to its own check.
DOTTED = re.compile(r"`(mvp(?:\.[A-Za-z_]\w*)+)`")
FROM_IMPORT = re.compile(r"^\s*from (mvp(?:\.\w+)*) import \(?([\w, \t]+)", re.M)

#: Dotted names that are not importable, because they are a file, a setting key, a
#: template name or an ID, not Python.
NOT_PYTHON_SUFFIXES = (
    "html",
    "css",
    "js",
    "md",
    "svg",
    "py",
    "txt",
    "json",
    "webmanifest",
    "toml",
    "yml",
    "png",
)


def key_exists(keys: list[str]) -> bool:
    """Return whether a chain of keys exists in the defaults."""
    if any(tuple(keys[: len(gone)]) == gone for gone in REMOVED_KEYS):
        return True
    value = MVP_CONFIG
    for key in keys:
        if value in (False, None):
            return True  # a key of the dict an off-by-default setting takes
        if not isinstance(value, dict) or key not in value:
            return False
        value = value[key]
    return True


KEY_CHAIN = re.compile(r"MVP_CONFIG((?:\[\"[\w\-]+\"\])+)")


LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")


class TestReferences:
    @pytest.mark.parametrize("path", DOCUMENTS, ids=IDS)
    def test_every_component_a_document_names_has_a_template(self, path):
        text = read(path)
        missing = sorted(
            {
                match.group(1)
                for match in COMPONENT.finditer(text)
                if match.group(1) not in NOT_COMPONENTS
                and match.group(1).split(".")[0] not in OTHER_PACKAGES_COMPONENTS
                and text[match.end() : match.end() + 2] not in {".…", ".*", "..", ". "}
                and text[match.end() : match.end() + 1] != "."
                and (path.relative_to(ROOT).as_posix(), match.group(1))
                not in REMOVED_ON_PURPOSE
                and not component_exists(match.group(1))
            }
        )

        assert not missing, f"{path.name} names components nothing installed provides"

    @pytest.mark.parametrize("path", DOCUMENTS, ids=IDS)
    def test_every_mvp_path_a_document_names_resolves(self, path):
        text = read(path)
        named = {
            name
            for name in DOTTED.findall(text_without_fences(text))
            if name.rsplit(".", 1)[-1] not in NOT_PYTHON_SUFFIXES
            and not re.match(r"mvp\.[EW]\d+$", name)
            and not name.startswith(("mvp.actions.", "mvp.pwa.", "mvp.brand."))
            and (path.relative_to(ROOT).as_posix(), name) not in REMOVED_ON_PURPOSE
        }
        for _language, block in code_blocks(text):
            for module, names in FROM_IMPORT.findall(block):
                named.add(module)
                named.update(
                    f"{module}.{name.strip()}"
                    for name in names.split(",")
                    if name.strip()
                )

        missing = sorted(name for name in named if not resolves(name))

        assert not missing, f"{path.name} names paths that do not resolve"

    @pytest.mark.parametrize("path", DOCUMENTS, ids=IDS)
    def test_every_setting_a_document_names_is_in_the_defaults(self, path):
        text = read(path)
        missing = set()
        for chain in KEY_CHAIN.findall(text):
            keys = re.findall(r'"([\w\-]+)"', chain)
            if keys != ["table"] and not key_exists(keys):
                missing.add("".join(f'["{key}"]' for key in keys))

        assert not missing, f"{path.name} names MVP_CONFIG keys that do not exist"

    @pytest.mark.parametrize("path", DOCUMENTS, ids=IDS)
    def test_every_internal_link_and_anchor_resolves(self, path):
        broken = []
        for target in LINK.findall(text_without_fences(read(path))):
            if re.match(r"[a-z]+:|#$|mailto:", target):
                continue
            file_part, _, fragment = target.partition("#")
            linked = path if not file_part else (path.parent / file_part).resolve()
            if (file_part and not linked.exists()) or (
                fragment
                and linked.suffix == ".md"
                and linked.exists()
                and fragment not in anchors(read(linked))
            ):
                broken.append(target)

        assert not broken, f"{path.name} links to places that do not exist: {broken}"
