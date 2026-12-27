"""Tests for ``mvp.templatetags.mvp_filtering``."""

from crispy_forms.layout import Fieldset, Layout
from django import forms
from django.template import Context, Template
from mvp_forms.layout import ToolbarDropdown


def _render(template_str, context_dict=None):
    """Render a template fragment with {% load mvp %} prepended."""
    t = Template(f"{{% load mvp %}}{template_str}")
    return t.render(Context(context_dict or {}))


class TestMvpFilterLayout:
    class SampleForm(forms.Form):
        status = forms.ChoiceField(choices=[("a", "Active"), ("b", "Blocked")])
        price = forms.CharField()

    def draw(self, layout):
        form = self.SampleForm()
        template = Template("{% load mvp %}{% mvp_filter_layout layout form %}")
        return template.render(Context({"layout": layout, "form": form}))

    def test_a_layout_is_drawn_without_a_form_tag(self):
        html = self.draw(Layout("price"))

        assert 'name="price"' in html
        assert "<form" not in html

    def test_a_fieldset_keeps_its_legend(self):
        html = self.draw(Layout(Fieldset("Cost", "price")))

        assert "<legend" in html
        assert "Cost" in html

    def test_one_layout_object_is_drawn_as_it_is(self):
        html = self.draw(ToolbarDropdown("status", label="Pick"))

        assert "Pick" in html
        assert 'name="status"' in html
        assert "<form" not in html
