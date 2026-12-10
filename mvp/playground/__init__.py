"""Let a reader change a view's settings from the page and watch it redraw.

A playground is a django-mvp view with a Configure panel. The panel is a form
whose fields, ``Choice``, ``Toggle``, ``Text`` and ``Number``, are the view's
settings. ``PageSettings`` is a ready-made form with the settings every page
has.

It exists for documentation: a package's demo site, or a project's pattern
library. It is not meant for a production site.

Example::

    from mvp.playground import Choice, PageSettings, PlaygroundMixin, Toggle


    class ProductListSettings(PageSettings):
        paginate_by = Choice(
            label="Rows per page",
            choices=[("10", "10"), ("25", "25"), ("off", "All")],
            values={"10": 10, "25": 25, "off": None},
        )
        show_create_action = Toggle(label="Add button")

        sections = [*PageSettings.sections, ("List", ["paginate_by"])]
"""

from mvp.playground.fields import Choice, Number, Text, Toggle
from mvp.playground.forms import (
    PAGE_WIDTHS,
    TITLE_LAYOUTS,
    PageSettings,
    PlaygroundForm,
)
from mvp.playground.mixin import PlaygroundMixin

__all__ = [
    "PAGE_WIDTHS",
    "TITLE_LAYOUTS",
    "Choice",
    "Number",
    "PageSettings",
    "PlaygroundForm",
    "PlaygroundMixin",
    "Text",
    "Toggle",
]
