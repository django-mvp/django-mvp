"""Fixtures for the tests of the demo itself.

These tests serve the demo's own URLconf and build the demo's own models, which
the rest of the suite no longer uses.
"""

import pytest

from tests.test_demo.factories import ArticleFactory, CategoryFactory, ProductFactory


@pytest.fixture(autouse=True)
def demo_urls(settings):
    settings.ROOT_URLCONF = "demo.urls"


@pytest.fixture
def category(db):
    return CategoryFactory()


@pytest.fixture
def product(db):
    return ProductFactory()


@pytest.fixture
def article(db):
    return ArticleFactory()
