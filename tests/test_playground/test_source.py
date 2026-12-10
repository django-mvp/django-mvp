"""Tests for the code a playground writes.

Source: mvp/playground/source.py, mvp/playground/mixin.py
"""

import ast

import pytest
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from mvp.playground.source import python_source
from mvp.views.base import PageWidth
from tests.factories import ProductFactory
from tests.test_playground import views
from tests.test_playground.test_mixin import address

pytestmark = [pytest.mark.urls("tests.test_playground.urls"), pytest.mark.django_db]

LEAD = "First line\nsays \"hello\" and 'bye' 100%"


@pytest.fixture
def product():
    return ProductFactory()


def code_of(client, name, product, **sent):
    """The code a test view shows for the settings sent."""
    url = address(name, product)
    response = client.get(url, {f"set-{key}": value for key, value in sent.items()})
    return response.context["playground"]["code"]


def body_of(code):
    """The lines of the class body, without their indent."""
    tree = ast.parse(code)
    klass = next(node for node in tree.body if isinstance(node, ast.ClassDef))
    return [ast.get_source_segment(code, node) for node in klass.body]


class TestPythonSource:
    def test_text_reads_back_unchanged(self):
        assert ast.literal_eval(python_source(LEAD)) == LEAD

    def test_numbers_none_and_booleans_are_written_as_python(self):
        assert python_source([1, 2.5, None, True]) == "[1, 2.5, None, True]"

    def test_a_dict_and_a_tuple_are_written_by_their_parts(self):
        assert python_source({"sm": 1, "md": (2,)}) == "{'sm': 1, 'md': (2,)}"

    def test_an_enum_is_written_by_member_with_its_import(self):
        imports = set()

        written = python_source(PageWidth.NARROW, imports)

        assert written == "PageWidth.NARROW"
        assert imports == {"from mvp.views.base import PageWidth"}

    def test_a_class_is_written_by_name_with_its_import(self):
        imports = set()

        written = python_source(views.OwnSettings, imports)

        assert written == "OwnSettings"
        assert imports == {"from tests.test_playground.views import OwnSettings"}

    def test_a_builtin_class_needs_no_import(self):
        imports = set()

        assert python_source(dict, imports) == "dict"
        assert imports == set()

    def test_translatable_text_is_marked_with_its_import(self):
        imports = set()

        written = python_source(_("Hello"), imports)

        assert written == "_('Hello')"
        assert imports == {"from django.utils.translation import gettext_lazy as _"}

    def test_imports_are_optional(self):
        assert python_source(PageWidth.FILL) == "PageWidth.FILL"


class TestTheClass:
    def test_it_is_named_after_the_view_and_extends_the_django_mvp_view(
        self, client, product
    ):
        code = code_of(client, "basic", product, page_lead="X")

        assert "class BasicPlayground(MVPTemplateView):" in code
        assert "from mvp.views import MVPTemplateView" in code

    def test_the_view_can_choose_the_name(self, client, product, monkeypatch):
        monkeypatch.setattr(views.BasicPlayground, "playground_class_name", "Mine")

        code = code_of(client, "basic", product, page_lead="X")

        assert "class Mine(MVPTemplateView):" in code

    @pytest.mark.parametrize(
        ("name", "base"),
        [
            ("list", "MVPListView"),
            ("form", "MVPCreateView"),
            ("detail", "MVPDetailView"),
            ("delete", "MVPDeleteView"),
        ],
    )
    def test_each_view_names_its_own_base(self, client, product, name, base):
        code = code_of(client, name, product, page_lead="X")

        assert f"({base}):" in code

    def test_with_no_changes_there_is_nothing_to_change(self, client, product):
        code = code_of(client, "basic", product)

        assert body_of(code) == ["pass"]

    def test_it_is_python_that_parses(self, client, product):
        code = code_of(client, "list", product, page_lead="X", columns="3")

        ast.parse(code)


class TestDeclaredSettings:
    def test_the_settings_the_playground_class_declares_come_first(
        self, client, product
    ):
        code = code_of(client, "list", product, page_lead="X")

        assert body_of(code)[:2] == [
            "model = Product",
            "list_item_template = 'cards/product_card.html'",
        ]
        assert "from demo.models import Product" in code

    def test_the_forms_own_fields_are_written(self, client, product):
        code = code_of(client, "form", product, page_lead="X")

        assert "fields = ['name']" in body_of(code)
        assert "success_url = '/'" in body_of(code)

    def test_nothing_the_playground_adds_is_written(self, client, product):
        code = code_of(client, "basic", product, page_lead="X")

        assert "playground" not in code.replace("BasicPlayground", "")

    def test_methods_are_left_out(self, client, product):
        response = client.get(reverse("getter") + "?set-page_width=narrow")
        code = response.context["playground"]["code"]

        assert "get_page_lead" not in code

    def test_the_changed_values_follow_the_declared_ones(self, client, product):
        code = code_of(client, "list", product, page_lead="X")

        lines = body_of(code)
        assert lines.index("model = Product") < lines.index("page_lead = 'X'")


class TestChangedValues:
    def test_each_changed_attribute_is_one_line(self, client, product):
        code = code_of(client, "basic", product, page_lead="X", density="loose")

        assert "page_lead = 'X'" in body_of(code)
        assert "density_value = 'loose'" in body_of(code)

    def test_a_setting_with_one_value_per_member_is_written_by_member(
        self, client, product
    ):
        code = code_of(client, "basic", product, page_width="narrow")

        assert "page_width = PageWidth.NARROW" in body_of(code)
        assert "from mvp.views.base import PageWidth" in code

    def test_a_preset_is_one_line_for_each_attribute_it_sets(self, client, product):
        code = code_of(client, "basic", product, preset="two")

        assert {"preset_a = 3", "preset_b = 4"} <= set(body_of(code))

    def test_fields_sharing_a_dict_write_it_once_whole(self, client, product):
        code = code_of(client, "basic", product, columns="3")

        assert [line for line in body_of(code) if line.startswith("grid")] == [
            "grid = {'md': 2, 'cols': 3}"
        ]

    def test_a_value_kept_only_for_the_view_is_left_out(self, client, product):
        code = code_of(client, "basic", product, rows="3", many="2")

        assert "rows" not in code
        assert body_of(code) == ["pass"]

    def test_an_emptied_text_is_a_getter_that_returns_nothing(self, client, product):
        code = code_of(client, "basic", product, page_title="")

        function = next(
            node
            for node in ast.parse(code).body[-1].body
            if isinstance(node, ast.FunctionDef)
        )
        assert function.name == "get_page_title"
        assert ast.literal_eval(function.body[0].value) == ""
        assert "page_title = ''" not in body_of(code)

    def test_a_hidden_title_is_page_title_false(self, client, product):
        code = code_of(client, "basic", product, hide_title="on", page_title="X")

        assert "page_title = False" in body_of(code)
        assert "get_page_title" not in code

    def test_switching_the_info_on_writes_translatable_text(self, client, product):
        code = code_of(client, "basic", product, page_info="on")

        assert any(line.startswith("page_info = _(") for line in body_of(code))
        assert "from django.utils.translation import gettext_lazy as _" in code

    def test_context_settings_are_one_override_that_runs(self, client, product):
        code = code_of(client, "basic", product, hint="on", note="Hi there")

        class Base:
            def get_context_data(self, **kwargs):
                return {"kept": 1}

        namespace = {"MVPTemplateView": Base}
        source = code.replace("from mvp.views import MVPTemplateView", "")
        exec(source, namespace)  # noqa: S102

        context = namespace["BasicPlayground"]().get_context_data()
        assert context == {"kept": 1, "show_hint": True, "note_text": "Hi there"}

    def test_text_with_a_line_break_and_quotes_reads_back_unchanged(
        self, client, product
    ):
        code = code_of(client, "basic", product, page_lead=LEAD)

        nodes = [
            node
            for node in ast.parse(code).body[-1].body
            if isinstance(node, ast.Assign) and node.targets[0].id == "page_lead"
        ]
        node = nodes[-1]
        assert ast.literal_eval(node.value) == LEAD


class TestPercentSigns:
    @pytest.mark.parametrize("name", ["form", "delete"])
    def test_a_title_on_a_form_or_delete_view_has_its_percent_doubled(
        self, client, product, name
    ):
        code = code_of(client, name, product, page_title="100% sure")

        assert "page_title = '100%% sure'" in body_of(code)

    @pytest.mark.parametrize("name", ["basic", "list"])
    def test_a_title_elsewhere_is_written_as_it_is(self, client, product, name):
        code = code_of(client, name, product, page_title="100% sure")

        assert "page_title = '100% sure'" in body_of(code)

    def test_a_title_the_view_works_out_for_itself_is_a_getter(self, client, product):
        code = code_of(client, "detail", product, page_title="100% sure")

        assert "def get_page_title(self):" in code
        assert "return '100% sure'" in code

    def test_a_form_view_draws_the_percent_once(self, client, product):
        response = client.get(address("form", product, page_title="100% sure"))

        assert response.status_code == 200
        assert response.context["page"]["title"] == "100% sure"
