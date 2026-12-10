"""Tests for the names ``mvp.playground`` exports.

Source: mvp/playground/__init__.py
"""

import importlib

import pytest

NAMES = [
    "Choice",
    "Toggle",
    "Text",
    "Number",
    "PlaygroundForm",
    "PageSettings",
    "TITLE_LAYOUTS",
    "PAGE_WIDTHS",
]


class TestPublicNames:
    @pytest.mark.parametrize("name", NAMES)
    def test_the_name_imports_from_the_package(self, name):
        package = importlib.import_module("mvp.playground")

        assert hasattr(package, name)
        assert name in package.__all__
