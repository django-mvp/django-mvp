"""Five playground views for the playground tests: page, list, form, detail, delete.

Each is a playground over ``PageSettings`` plus a few settings of its own, one for
every way a field can aim at a view.
"""

from django import forms

from mvp.playground import (
    Choice,
    Number,
    PageSettings,
    PlaygroundMixin,
    Text,
    Toggle,
)
from mvp.views import (
    MVPCreateView,
    MVPDeleteView,
    MVPDetailView,
    MVPListView,
    MVPTemplateView,
)
from tests.testapp_models.models import Product


class OwnSettings(PageSettings):
    """The page settings plus one setting of each kind of target."""

    rows = Number(label="Rows", attribute=False)
    density = Choice(
        label="Density",
        choices=[("tight", "Tight"), ("loose", "Loose")],
        attribute="density_value",
    )
    columns = Choice(
        label="Columns",
        choices=[("1", "1"), ("2", "2"), ("3", "3")],
        values={"1": 1, "2": 2, "3": 3},
        attribute="grid",
        key="cols",
        drops=["sm"],
    )
    preset = Choice(
        label="Preset",
        choices=[("one", "One"), ("two", "Two")],
        values={
            "one": {"preset_a": 1, "preset_b": 2},
            "two": {"preset_a": 3, "preset_b": 4},
        },
        attributes=True,
    )
    many = Choice(
        label="Many",
        choices=[(str(n), str(n)) for n in range(6)],
        attribute=False,
    )
    wordy = Choice(
        label="Wordy",
        choices=[("a", "A long first label"), ("b", "A long second label")],
        attribute=False,
    )
    hint = Toggle(label="Hint", context="show_hint")
    note = Text(label="Note", context="note_text")
    story = Text(label="Story", context="story_text", widget=forms.Textarea)
    sections = [
        *PageSettings.sections,
        (
            "Own",
            [
                "rows",
                "density",
                "columns",
                "preset",
                "many",
                "wordy",
                "hint",
                "note",
                "story",
            ],
        ),
    ]


class OwnAttributes:
    """The attributes the own settings aim at."""

    density_value = "tight"
    grid = {"sm": 1, "md": 2}
    preset_a = 0
    preset_b = 0
    playground_form_class = OwnSettings


class BasicPlayground(OwnAttributes, PlaygroundMixin, MVPTemplateView):
    template_name = "mvp/placeholder_view.html"
    page_title = "Basic"
    page_lead = "A lead"


class ListPlayground(OwnAttributes, PlaygroundMixin, MVPListView):
    model = Product
    list_item_template = "cards/product_card.html"


class FormPlayground(OwnAttributes, PlaygroundMixin, MVPCreateView):
    model = Product
    fields = ["name"]
    success_url = "/"


class DetailPlayground(OwnAttributes, PlaygroundMixin, MVPDetailView):
    model = Product


class DeletePlayground(OwnAttributes, PlaygroundMixin, MVPDeleteView):
    model = Product
    success_url = "/"


class GetterPlayground(BasicPlayground):
    """A view that works its lead out in a getter of its own."""

    def get_page_lead(self):
        return "Worked out"


class PresetPlayground(BasicPlayground):
    """A view that declares the attributes a preset sets."""

    preset_a = 1
    preset_b = 2


class InfoPlayground(BasicPlayground):
    """A view with info text of its own and a badge on one size."""

    page_info = {"text": "The view's own words"}

    def get_playground_badges(self):
        return {"page_width": {"narrow": "3"}}


class PlainBasic(MVPTemplateView):
    """The basic view with no mixin, to compare a page with and without."""

    template_name = "mvp/placeholder_view.html"
    page_title = "Basic"
    page_lead = "A lead"


class UnconfiguredBasic(PlaygroundMixin, PlainBasic):
    """The mixin with no settings form."""


class StrayContextBasic(PlainBasic):
    """A view with no mixin whose context has a key named ``playground``."""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["playground"] = {"title": "Not a panel"}
        return context


class ProductListSettings(PageSettings):
    """The settings form the playground guide shows."""

    paginate_by = Choice(
        label="Rows per page",
        choices=[("10", "10"), ("25", "25"), ("off", "All")],
        values={"10": 10, "25": 25, "off": None},
    )
    show_create_action = Toggle(label="Add button")

    sections = [*PageSettings.sections, ("List", ["paginate_by", "show_create_action"])]


class ProductListPlayground(PlaygroundMixin, MVPListView):
    """The playground view the guide shows."""

    model = Product
    list_item_template = "cards/product_card.html"
    playground_form_class = ProductListSettings

    def get_playground_badges(self):
        return {"paginate_by": {"off": str(Product.objects.count())}}


class TemplateSettings(PageSettings):
    """The page settings plus the choice of a template that adds a script."""

    page_template = Choice(
        label="Page template",
        choices=[
            ("plain", "The placeholder page, with no script of its own"),
            ("script", "The placeholder page, loading one more script"),
        ],
        values={
            "plain": "mvp/placeholder_view.html",
            "script": "testapp_account/playground_script.html",
        },
        attribute="template_name",
    )

    sections = [*PageSettings.sections, ("Template", ["page_template"])]


class TemplatePlayground(PlaygroundMixin, MVPTemplateView):
    """A view whose template can be switched to one that needs another script."""

    template_name = "mvp/placeholder_view.html"
    page_title = "Template"
    playground_form_class = TemplateSettings
