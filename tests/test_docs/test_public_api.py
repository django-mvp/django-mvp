"""Every name ``docs/reference/public-api.md`` lists exists, so a removal fails."""

import importlib
import re
from pathlib import Path

import pytest
from django.template import engines
from django.template.loader import get_template

import mvp
from mvp.config import packaged_defaults

PAGE = Path(mvp.__file__).parent.parent / "docs" / "reference" / "public-api.md"
PACKAGE = Path(mvp.__file__).parent
TOKEN = re.compile(r"`([^`]+)`")


def sections(heading_level, text):
    """Split ``text`` into ``{heading: body}`` at headings of ``heading_level``."""
    marker = "#" * heading_level + " "
    parts = re.split(rf"^{marker}(.+)$", text, flags=re.MULTILINE)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


@pytest.fixture(scope="module")
def page():
    return sections(2, PAGE.read_text(encoding="utf-8"))


def tokens(text):
    return TOKEN.findall(text)


def listed_python_names(page):
    for module, body in sections(3, page["Python names"]).items():
        for line in body.splitlines():
            if line.startswith("- "):
                head = line.split(": ", 1)[0]
                for name in tokens(head):
                    yield module.strip("`"), name


class TestPythonNames:
    def test_every_listed_name_imports_and_is_in_all(self, page):
        missing = []
        for module, name in listed_python_names(page):
            imported = importlib.import_module(module)
            if not hasattr(imported, name):
                missing.append(f"{module}.{name}")
            elif name not in getattr(imported, "__all__", []):
                missing.append(f"{module}.{name} (not in __all__)")

        assert missing == []

    def test_every_name_in_all_is_listed(self, page):
        listed = {}
        for module, name in listed_python_names(page):
            listed.setdefault(module, set()).add(name)
        unlisted = []
        for module, names in listed.items():
            imported = importlib.import_module(module)
            unlisted += [
                f"{module}.{name}"
                for name in getattr(imported, "__all__", [])
                if name not in names
            ]

        assert unlisted == []


def block_names(name):
    """Every block of a template and of the templates it extends."""
    found = set()
    seen = set()
    while name and name not in seen:
        seen.add(name)
        source = Path(get_template(name).origin.name).read_text(encoding="utf-8")
        found |= set(re.findall(r"{%\s*block\s+([\w.-]+)", source))
        parent = re.search(
            r"{%\s*extends\s+(?:\"([^\"]+)\"|[^%]*?\"([^\"]+)\")", source
        )
        name = parent and (parent.group(1) or parent.group(2))
    return found


class TestTemplates:
    def test_every_listed_template_loads_and_has_its_blocks(self, page):
        problems = []
        for line in page["Templates"].splitlines():
            if not line.startswith("- "):
                continue
            name = tokens(line)[0]
            try:
                blocks = block_names(name)
            except Exception as error:
                problems.append(f"{name}: {error}")
                continue
            described = re.search(r"Blocks (.*?)\.(?: |$)", line)
            wanted = [
                token
                for token in tokens(described.group(1) if described else "")
                if not token.endswith(".html")
            ]
            problems += [
                f"{name}: block {block}" for block in wanted if block not in blocks
            ]

        assert problems == []


class TestTagsAndFilters:
    def test_every_listed_tag_and_filter_is_in_its_library(self, page):
        missing = []
        for heading, body in sections(3, page["Template tags and filters"]).items():
            library = importlib.import_module(
                "mvp.templatetags." + re.search(r"load (\w+)", heading).group(1)
            ).register
            for line in body.splitlines():
                kind, _, names = line.partition(": ")
                registered = {"Tags": library.tags, "Filters": library.filters}.get(
                    kind
                )
                if registered is None:
                    continue
                missing += [
                    f"{heading} {name}"
                    for name in tokens(names)
                    if name not in registered
                ]

        assert missing == []

    def test_every_registered_tag_and_filter_is_on_the_page(self, page):
        on_page = set(tokens(page["Template tags and filters"]))
        undocumented = []
        for module in sorted((PACKAGE / "templatetags").glob("mvp*.py")):
            library = importlib.import_module(
                "mvp.templatetags." + module.stem
            ).register
            undocumented += [
                f"{module.stem} {name}"
                for name in sorted({*library.tags, *library.filters})
                if name not in on_page
            ]

        assert undocumented == []

    def test_a_template_loads_each_library_listed(self, page):
        libraries = re.findall(
            r"load (\w+)", " ".join(sections(3, page["Template tags and filters"]))
        )
        engine = engines["django"]

        for library in libraries:
            engine.from_string("{% load " + library + " %}")


def lookup(config, dotted):
    for part in dotted.split("."):
        config = config[part]
    return config


class TestSettingsKeys:
    def test_every_listed_key_is_in_the_defaults(self, page):
        missing = []
        for key in tokens(page["Settings keys"]):
            try:
                lookup(packaged_defaults(), key)
            except KeyError:
                missing.append(key)

        assert missing == []


class TestChecksAndHooks:
    def test_every_listed_check_id_is_reported_by_the_package(self, page):
        source = "\n".join(
            path.read_text(encoding="utf-8") for path in PACKAGE.rglob("*.py")
        )

        missing = [
            check
            for check in tokens(page["System checks"])
            if f'"{check}"' not in source
        ]

        assert missing == []

    def test_every_listed_event_and_data_attribute_is_in_the_package(self, page):
        section = page["JavaScript events and data attributes"]
        bundle = (PACKAGE / "static" / "js" / "django-mvp.js").read_text(
            encoding="utf-8"
        )
        everything = "\n".join(
            path.read_text(encoding="utf-8", errors="ignore")
            for path in PACKAGE.rglob("*")
            if path.is_file() and path.suffix in {".js", ".html", ".css", ".py"}
        )
        names = tokens(section)

        missing = [
            name for name in names if name.startswith("mvp:") and name not in bundle
        ]
        missing += [
            name
            for name in names
            if name.startswith("data-") and "*" not in name and name not in everything
        ]

        assert missing == []
