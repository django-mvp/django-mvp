"""Tests for the filters a list page's filterset declares its search and sort with.

Source: mvp/filters.py
"""

import django_filters
import pytest
from django.core.paginator import Paginator
from django.db.models.functions import Lower

from demo.models import Category, Product
from mvp.filters import OnOffToggle, SearchFilter, SortFilter, ToggleFilter
from tests.factories import CategoryFactory, ProductFactory


class ProductSearch(django_filters.FilterSet):
    q = SearchFilter(fields=["name", "description"])

    class Meta:
        model = Product
        fields: list[str] = []


class CategorySearch(django_filters.FilterSet):
    q = SearchFilter(fields=["name", "products__name"])

    class Meta:
        model = Category
        fields: list[str] = []


class ProductSort(django_filters.FilterSet):
    o = SortFilter(
        options=[
            ("name", "Name", Lower("name")),
            ("-name", "Name, reversed", "-name"),
            ("name_then_pk", "Name, newest first", [Lower("name"), "-pk"]),
        ]
    )

    class Meta:
        model = Product
        fields: list[str] = []


def names(filterset):
    return sorted(filterset.qs.values_list("name", flat=True))


@pytest.mark.django_db
class TestSearchFilter:
    def test_a_word_in_any_named_field_matches(self):
        ProductFactory(name="Alpha", description="")
        ProductFactory(name="Beta", description="has alpha inside")
        ProductFactory(name="Gamma", description="")

        filterset = ProductSearch({"q": "alpha"}, queryset=Product.objects.all())

        assert names(filterset) == ["Alpha", "Beta"]

    def test_any_word_of_the_term_matches(self):
        ProductFactory(name="Alpha", description="")
        ProductFactory(name="Beta", description="")
        ProductFactory(name="Gamma", description="")

        filterset = ProductSearch({"q": "alpha beta"}, queryset=Product.objects.all())

        assert names(filterset) == ["Alpha", "Beta"]

    def test_case_is_ignored(self):
        ProductFactory(name="Django Framework", description="")

        filterset = ProductSearch({"q": "DJANGO"}, queryset=Product.objects.all())

        assert names(filterset) == ["Django Framework"]

    def test_a_record_matching_in_two_fields_is_shown_once(self):
        ProductFactory(name="Python Widget", description="python tools")

        filterset = ProductSearch({"q": "python"}, queryset=Product.objects.all())

        assert filterset.qs.count() == 1

    def test_a_record_matching_across_a_join_is_shown_once(self):
        category = CategoryFactory(name="Tools")
        ProductFactory(name="Hammer one", category=category)
        ProductFactory(name="Hammer two", category=category)

        filterset = CategorySearch({"q": "hammer"}, queryset=Category.objects.all())

        assert list(filterset.qs) == [category]

    def test_only_the_first_ten_words_are_searched(self):
        ProductFactory(name="Alpha", description="")
        ProductFactory(name="Omega", description="")
        words = ["alpha", *[f"w{i}" for i in range(9)], "omega"]

        filterset = ProductSearch(
            {"q": " ".join(words)}, queryset=Product.objects.all()
        )

        assert names(filterset) == ["Alpha"]

    def test_max_words_raises_the_limit(self):
        ProductFactory(name="Omega", description="")

        class LongSearch(ProductSearch):
            q = SearchFilter(fields=["name"], max_words=50)

        words = [*[f"w{i}" for i in range(10)], "omega"]
        filterset = LongSearch({"q": " ".join(words)}, queryset=Product.objects.all())

        assert names(filterset) == ["Omega"]

    def test_an_empty_term_narrows_nothing(self):
        ProductFactory(name="Alpha", description="")
        ProductFactory(name="Beta", description="")

        filterset = ProductSearch({"q": "   "}, queryset=Product.objects.all())

        assert names(filterset) == ["Alpha", "Beta"]

    def test_no_fields_narrows_nothing(self):
        ProductFactory(name="Alpha", description="")
        ProductFactory(name="Beta", description="")

        class NoFields(ProductSearch):
            q = SearchFilter()

        filterset = NoFields({"q": "alpha"}, queryset=Product.objects.all())

        assert names(filterset) == ["Alpha", "Beta"]

    def test_a_label_it_is_given_is_kept(self):
        assert SearchFilter(fields=["name"], label="Find").label == "Find"


@pytest.mark.django_db
class TestSortFilter:
    def test_an_option_orders_by_its_column(self):
        ProductFactory(name="Beta")
        ProductFactory(name="alpha")
        ProductFactory(name="Gamma")

        filterset = ProductSort({"o": "name"}, queryset=Product.objects.all())

        assert [p.name for p in filterset.qs] == ["alpha", "Beta", "Gamma"]

    def test_the_key_need_not_name_the_column(self):
        ProductFactory(name="Beta")
        ProductFactory(name="Alpha")

        filterset = ProductSort({"o": "-name"}, queryset=Product.objects.all())

        assert [p.name for p in filterset.qs] == ["Beta", "Alpha"]

    def test_later_columns_decide_ties_so_each_record_is_on_exactly_one_page(self):
        tied = [ProductFactory(name="Same") for _ in range(5)]
        ProductFactory(name="After")

        filterset = ProductSort({"o": "name_then_pk"}, queryset=Product.objects.all())
        paginator = Paginator(filterset.qs, 3)
        seen = [p.pk for n in paginator.page_range for p in paginator.page(n)]

        assert sorted(seen) == sorted(Product.objects.values_list("pk", flat=True))
        assert seen[1:] == [p.pk for p in reversed(tied)]

    def test_an_unknown_key_is_invalid_for_the_field(self):
        filterset = ProductSort({"o": "price"}, queryset=Product.objects.all())

        assert filterset.form.has_error("o", code="invalid_choice")

    def test_an_unknown_key_leaves_the_queryset_unordered_by_it(self):
        ProductFactory(name="Beta")
        ProductFactory(name="Alpha")
        default = list(Product.objects.all())

        filterset = ProductSort({"o": "name; drop"}, queryset=Product.objects.all())

        assert list(filterset.qs) == default
        assert filterset.qs.query.order_by == Product.objects.all().query.order_by

    def test_it_offers_the_default_order_as_its_first_choice(self):
        filterset = ProductSort(queryset=Product.objects.all())

        keys = [key for key, _label in filterset.form.fields["o"].choices]
        assert keys == ["", "name", "-name", "name_then_pk"]

    def test_the_default_order_choice_leaves_the_queryset_unordered(self):
        ProductFactory(name="Beta")
        ProductFactory(name="alpha")
        default = list(Product.objects.all())

        filterset = ProductSort({"o": ""}, queryset=Product.objects.all())

        assert list(filterset.qs) == default
        assert filterset.qs.query.order_by == Product.objects.all().query.order_by


class ProductToggle(django_filters.FilterSet):
    is_featured = ToggleFilter()

    class Meta:
        model = Product
        fields: list[str] = []


@pytest.mark.django_db
class TestToggleFilter:
    def test_on_keeps_only_the_matching_records(self):
        ProductFactory(name="Alpha", is_featured=True)
        ProductFactory(name="Beta", is_featured=False)

        filterset = ProductToggle(
            {"is_featured": "true"}, queryset=Product.objects.all()
        )

        assert names(filterset) == ["Alpha"]

    def test_off_narrows_nothing(self):
        ProductFactory(name="Alpha", is_featured=True)
        ProductFactory(name="Beta", is_featured=False)

        filterset = ProductToggle({}, queryset=Product.objects.all())

        assert names(filterset) == ["Alpha", "Beta"]

    def test_a_no_in_the_address_is_read_as_not_set(self):
        ProductFactory(name="Alpha", is_featured=True)
        ProductFactory(name="Beta", is_featured=False)

        filterset = ProductToggle(
            {"is_featured": "false"}, queryset=Product.objects.all()
        )

        assert names(filterset) == ["Alpha", "Beta"]
        assert filterset.form.cleaned_data["is_featured"] is None

    def test_it_is_drawn_with_the_on_off_toggle(self):
        filterset = ProductToggle(queryset=Product.objects.all())

        assert isinstance(filterset.form.fields["is_featured"].widget, OnOffToggle)

    def test_a_widget_it_is_given_is_kept(self):
        class OwnWidget(OnOffToggle):
            pass

        assert isinstance(ToggleFilter(widget=OwnWidget).field.widget, OwnWidget)


class TestOnOffToggle:
    @pytest.mark.parametrize("sent", ["true", "True", "on", "1"])
    def test_a_ticked_box_reads_as_on(self, sent):
        assert OnOffToggle().value_from_datadict({"f": sent}, {}, "f") is True

    @pytest.mark.parametrize("data", [{}, {"f": ""}, {"f": "false"}, {"f": "0"}])
    def test_anything_else_reads_as_not_set(self, data):
        assert OnOffToggle().value_from_datadict(data, {}, "f") is None

    def test_on_is_drawn_ticked_and_sends_true(self):
        html = OnOffToggle().render("f", True)

        assert "checked" in html
        assert 'value="true"' in html

    def test_not_set_is_drawn_unticked_and_still_sends_true_when_ticked(self):
        html = OnOffToggle().render("f", None)

        assert "checked" not in html
        assert 'value="true"' in html
