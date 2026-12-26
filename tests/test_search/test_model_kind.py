"""Tests for ModelKind, the kind that searches a model modelsearch indexes.

Source: mvp/search/kinds.py
"""

import re

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.test import RequestFactory
from django.test.utils import CaptureQueriesContext

from mvp.search.model_kind import ModelKind
from tests.factories import NoteFactory
from tests.testapp_search.models import Note, PlainNote, ProxyNote


class NoteKind(ModelKind):
    name = "notes"
    label = "Notes"
    icon = "file-text"
    model = Note

    def get_queryset(self, request):
        return Note.objects.filter(public=True)


@pytest.fixture
def request_(db):
    return RequestFactory().get("/")


@pytest.mark.django_db
class TestModelKindVisibility:
    def test_only_the_visible_records_are_listed_and_counted(self, request_):
        NoteFactory(title="Heat flow", body="Seen")
        NoteFactory(title="Heat map", body="Seen", public=False)
        NoteFactory(title="Heat pump", body="Seen", public=False)

        group = NoteKind().group("heat", request_, 10)

        assert [result.title for result in group.results] == ["Heat flow"]
        assert group.total == 1

    def test_the_model_needs_no_special_manager(self, request_):
        NoteFactory(title="Heat flow")

        assert NoteKind().group("heat", request_, 10).total == 1

    def test_a_kind_without_get_queryset_raises_naming_the_kind(self, request_):
        class Unscoped(ModelKind):
            name = "unscoped"
            label = "Unscoped"
            icon = "x"
            model = Note

        with pytest.raises(ImproperlyConfigured, match="Unscoped"):
            Unscoped().group("heat", request_, 10)


@pytest.mark.django_db
class TestModelKindVisibilityQueryset:
    def test_a_queryset_of_another_model_raises_naming_both(self, request_):
        PlainNote.objects.create(pk=1, title="Open")
        NoteFactory(pk=1, title="Heat flow", public=False)

        class Mistaken(NoteKind):
            def get_queryset(self, request):
                return PlainNote.objects.all()

        with pytest.raises(ImproperlyConfigured, match=r"Mistaken.*PlainNote"):
            Mistaken().group("heat", request_, 10)

    def test_a_queryset_of_a_proxy_of_the_model_is_accepted(self, request_):
        NoteFactory(title="Heat flow")

        class ViaProxy(NoteKind):
            def get_queryset(self, request):
                return ProxyNote.objects.filter(public=True)

        assert ViaProxy().group("heat", request_, 10).total == 1


@pytest.mark.django_db
class TestModelKindSearchFields:
    def test_a_field_the_kind_leaves_out_is_not_matched(self, request_):
        NoteFactory(title="Field notes", body="Contains zirconium")

        class TitleOnly(NoteKind):
            search_fields = ["title"]

        assert TitleOnly().group("zirconium", request_, 10).total == 0
        assert NoteKind().group("zirconium", request_, 10).total == 1

    def test_a_field_the_kind_keeps_is_still_matched(self, request_):
        NoteFactory(title="Field notes", body="Contains zirconium")

        class TitleOnly(NoteKind):
            search_fields = ["title"]

        assert TitleOnly().group("field", request_, 10).total == 1

    def test_completion_searches_only_the_fields_the_kind_names(self, request_):
        NoteFactory(title="Zirconium notes", body="Seen")

        class BodyOnly(NoteKind):
            search_fields = ["body"]

        assert BodyOnly().group("zirc", request_, 10).total == 0


@pytest.mark.django_db
class TestModelKindMatching:
    def test_a_whole_word_in_the_body_is_found(self, request_):
        NoteFactory(title="Field notes", body="Measured the geothermal gradient")

        group = NoteKind().group("geothermal", request_, 10)

        assert [result.title for result in group.results] == ["Field notes"]

    def test_a_partly_typed_word_is_found_through_completion(self, request_):
        NoteFactory(title="Heat flow")

        group = NoteKind().group("hea", request_, 10)

        assert [result.title for result in group.results] == ["Heat flow"]

    def test_a_query_with_a_double_quote_returns_matches_and_does_not_raise(
        self, request_
    ):
        NoteFactory(title="Heat flow")

        group = NoteKind().group('"heat', request_, 10)

        assert [result.title for result in group.results] == ["Heat flow"]

    def test_nothing_found_is_an_empty_group(self, request_):
        NoteFactory(title="Heat flow")

        group = NoteKind().group("zzzz", request_, 10)

        assert group.results == []
        assert group.total == 0

    def test_the_results_are_limited_and_the_total_is_complete(self, request_):
        for n in range(3):
            NoteFactory(title=f"Heat {n}")

        group = NoteKind().group("heat", request_, 2)

        assert len(group.results) == 2
        assert group.total == 3
        assert group.more == 1


@pytest.mark.django_db
class TestModelKindQueries:
    def test_a_group_counts_and_slices_and_never_loads_every_match(self, request_):
        for n in range(30):
            NoteFactory(title=f"Heat {n}")

        with CaptureQueriesContext(connection) as captured:
            group = NoteKind().group("heat", request_, 4)

        statements = [query["sql"].upper() for query in captured.captured_queries]
        searches = [sql for sql in statements if "MATCH" in sql]
        counts = [sql for sql in searches if sql.startswith("SELECT COUNT(")]
        limited = [
            sql for sql in searches if re.search(r"LIMIT \d+( OFFSET \d+)?$", sql)
        ]
        assert group.total == 30
        assert len(group.results) == 4
        assert len(counts) == 1
        assert len(counts) + len(limited) == len(searches)


@pytest.mark.django_db
class TestModelKindResults:
    def test_the_defaults_come_from_the_record_and_the_model(self, request_):
        note = NoteFactory(title="Heat flow")

        result = NoteKind().group("heat", request_, 10).results[0]

        assert result.title == str(note)
        assert result.url == note.get_absolute_url()
        assert result.where == str(Note._meta.verbose_name)
        assert result.passage == ""

    def test_a_subclass_overrides_what_each_result_carries(self, request_):
        NoteFactory(title="Heat flow", body="Measured")

        class Custom(NoteKind):
            def title(self, obj):
                return f"T:{obj.title}"

            def url(self, obj):
                return "/custom/"

            def where(self, obj):
                return "Somewhere"

            def passage(self, obj):
                return obj.body

            def more_url(self, query):
                return f"/more/?q={query}"

        group = Custom().group("heat", request_, 10)

        result = group.results[0]
        assert (result.title, result.url, result.where, result.passage) == (
            "T:Heat flow",
            "/custom/",
            "Somewhere",
            "Measured",
        )
        assert group.more_url == "/more/?q=heat"
