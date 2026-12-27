"""The ``mvp`` package is a regular package, not an implicit namespace."""

from importlib.metadata import version

import mvp


class TestPackage:
    def test_is_a_regular_package(self):
        """A folder called ``mvp`` elsewhere on ``sys.path`` cannot merge into it."""
        assert mvp.__file__ is not None
        assert len(mvp.__path__) == 1

    def test_version_comes_from_the_installed_distribution(self):
        assert mvp.__version__ == version("django-mvp")
