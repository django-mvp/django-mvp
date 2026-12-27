"""Each system check ID names one check, and the troubleshooting page lists them all."""

import ast
import re
from collections import defaultdict

from tests.test_docs.documents import ROOT

ID = re.compile(r"^mvp\.[EW]\d{3}$")


def ids_by_module() -> dict[str, set[str]]:
    """Map each check ID in the package to the modules that name it.

    A check, the function that builds its messages and the walk inside it all name
    the same ID, so the unit is the module: two modules naming one ID are two checks.
    """
    found: dict[str, set[str]] = defaultdict(set)
    for path in sorted((ROOT / "mvp").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and ID.match(node.value)
            ):
                found[node.value].add(path.relative_to(ROOT).as_posix())
    return found


class TestCheckIds:
    def test_the_package_names_some_check_ids(self):
        assert len(ids_by_module()) > 20

    def test_no_two_checks_share_an_id(self):
        shared = {
            check_id: sorted(modules)
            for check_id, modules in ids_by_module().items()
            if len(modules) > 1
        }

        assert not shared, f"these IDs belong to more than one check: {shared}"

    def test_the_troubleshooting_page_lists_every_id_once(self):
        page = (ROOT / "docs" / "troubleshooting.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| `(mvp\.[EW]\d{3})` \|", page, flags=re.M)

        assert sorted(rows) == sorted(set(rows)), "an ID is listed twice"
        assert set(rows) == set(ids_by_module())

    def test_the_adr_numbers_are_unique(self):
        numbers = [
            path.name.split("-")[0]
            for path in sorted((ROOT / "docs" / "adr").glob("0*.md"))
        ]

        assert len(numbers) == len(set(numbers))
