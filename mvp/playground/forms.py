"""The settings forms of a playground.

``PlaygroundForm`` groups a view's settings under headings. ``PageSettings`` is
the form of the settings every django-mvp page has: its title, its layout and
its size.
"""

from __future__ import annotations

from django import forms
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _

from mvp import utils
from mvp.playground.fields import Choice, Text, Toggle
from mvp.views.base import PageWidth

#: The title layouts the package ships, as the choices of a form field.
TITLE_LAYOUTS = [
    (name, _(name.capitalize()))
    for name in ("inline", *(n for n in utils.TITLE_LAYOUTS if n != "inline"))
]

#: Every size ``PageWidth`` has, as the choices of a form field. A member added to
#: ``PageWidth`` appears here with no edit.
PAGE_WIDTHS = [(width.value, _(width.name.capitalize())) for width in PageWidth]


class PlaygroundForm(forms.Form):
    """The settings a playground offers, grouped into sections.

    ``sections`` is a list of ``(title, [field names])``. A field in no section
    is shown in a last group of its own.
    """

    sections: list[tuple[str | Promise, list[str]]] = []

    def grouped(self):
        """Return the sections in order, each with its bound fields."""
        placed = {name for title, names in self.sections for name in names}
        groups = [
            (title, [self[name] for name in names if name in self.fields])
            for title, names in self.sections
        ]
        rest = [self[name] for name in self.fields if name not in placed]
        if rest:
            groups.append((_("More"), rest))
        return [(title, fields) for title, fields in groups if fields]


class PageSettings(PlaygroundForm):
    """The settings every django-mvp page has: its title and its size.

    Subclass it and add the settings of your own view. ``page_info`` declares the
    dictionary, with its ``text``, that the info button shows when the view has none
    of its own: replace the field in a subclass to change it.
    """

    page_title = Text(label=_("Title"))
    page_eyebrow = Text(label=_("Eyebrow"))
    page_lead = Text(label=_("Lead"), widget=forms.Textarea(attrs={"rows": 2}))
    page_title_layout = Choice(label=_("Title layout"), choices=TITLE_LAYOUTS)
    page_width = Choice(
        label=_("Size"),
        help_text=_("Fill takes the whole screen, its height too."),
        choices=PAGE_WIDTHS,
        values={width.value: width for width in PageWidth},
    )
    page_info = Toggle(
        label=_("Info button"),
        values=({}, {"text": _("What this page is for, in a few lines.")}),
    )
    # Declared after page_title so it is applied after it: hidden wins.
    hide_title = Toggle(
        label=_("Hide page title"),
        attribute="page_title",
        values=(None, False),
        help_text=_("page_title = False: the page draws no title at all."),
    )

    sections = [
        (
            _("Page title"),
            [
                "hide_title",
                "page_eyebrow",
                "page_title",
                "page_lead",
                "page_title_layout",
                "page_info",
            ],
        ),
        (_("Page"), ["page_width"]),
    ]
