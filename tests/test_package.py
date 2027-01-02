"""The ``mvp`` package: how it is installed and what it imports."""

import ast
import re
import sys
import tomllib
from importlib.metadata import packages_distributions, version
from pathlib import Path

import mvp

PACKAGE = Path(mvp.__file__).parent
PYPROJECT = PACKAGE.parent / "pyproject.toml"

#: Modules that only ever load where the package they import is present.
#: ``mvp.fixtures`` is a pytest plugin (the ``pytest11`` entry point), so
#: pytest has imported it before it runs.
LOADED_ONLY_WITH = {"mvp/fixtures.py": {"pytest"}}

IMPORT_ERRORS = {"ImportError", "ModuleNotFoundError"}


def runtime_distributions():
    """Return the names of the distributions ``pyproject.toml`` requires."""
    requirements = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"][
        "dependencies"
    ]
    return {
        normalised(re.match(r"[A-Za-z0-9._-]+", requirement).group(0))
        for requirement in requirements
    }


def normalised(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def catches_import_errors(node):
    """Say whether ``node`` is a ``try`` with a handler for a failed import."""
    if not isinstance(node, ast.Try):
        return False
    for handler in node.handlers:
        if handler.type is None:
            return True
        caught = (
            handler.type.elts
            if isinstance(handler.type, ast.Tuple)
            else [handler.type]
        )
        if any(getattr(name, "id", None) in IMPORT_ERRORS for name in caught):
            return True
    return False


def is_type_checking_block(node):
    return isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test)


def imports(tree):
    """Yield each absolute import in ``tree`` with the nodes that enclose it."""

    def walk(node, parents):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node, parents
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module, node, parents
        for child in ast.iter_child_nodes(node):
            yield from walk(child, [*parents, node])

    yield from walk(tree, [])


class TestPackage:
    def test_is_a_regular_package(self):
        """A folder called ``mvp`` elsewhere on ``sys.path`` cannot merge into it."""
        assert mvp.__file__ is not None
        assert len(mvp.__path__) == 1

    def test_version_comes_from_the_installed_distribution(self):
        assert mvp.__version__ == version("django-mvp")


class TestOptionalImports:
    def test_every_import_of_an_optional_package_is_guarded(self):
        """A package ``pyproject.toml`` does not require is imported inside a
        ``try`` that catches the failed import, or only for type checking."""
        required = runtime_distributions()
        distributions = packages_distributions()
        unguarded = []
        for path in sorted(PACKAGE.rglob("*.py")):
            relative = path.relative_to(PACKAGE.parent).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for module, node, parents in imports(tree):
                top = module.split(".")[0]
                if top in sys.stdlib_module_names or top in {"mvp", "__future__"}:
                    continue
                if {normalised(name) for name in distributions.get(top, [])} & required:
                    continue
                if top in LOADED_ONLY_WITH.get(relative, set()):
                    continue
                if any(
                    catches_import_errors(parent) or is_type_checking_block(parent)
                    for parent in parents
                ):
                    continue
                unguarded.append(f"{relative}:{node.lineno} {module}")

        assert unguarded == []
