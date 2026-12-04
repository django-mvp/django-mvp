"""Registry of documented core components.

A single source of truth shared by the documentation views (``views.py``), the
URL configuration (``urls.py``), and the sidebar navigation (``menus.py``). Each
entry drives one documentation page at ``components/<slug>/``.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ComponentDoc:
    """Metadata for a single component documentation page."""

    slug: str
    label: str
    icon: str
    description: str


# Core, developer-facing components — the building blocks for page content.
# Deliberately excludes layout primitives (container/grid/group/section) and app
# chrome (navbar/sidebar/dock/breadcrumbs/menus), which pages provide already.
COMPONENTS = [
    ComponentDoc(
        "text", "Text", "newspaper", "Paragraph text with tone and emphasis modifiers."
    ),
    ComponentDoc("card", "Card", "grid", "A padded surface for grouping content."),
    ComponentDoc("icon", "Icon", "star", "Render any registered icon by name."),
    ComponentDoc(
        "avatar",
        "Avatar",
        "person-circle",
        "User pictures and status dots from this package, and the avatar group "
        "from daisy-cotton.",
    ),
    ComponentDoc(
        "data-field",
        "Data Field",
        "list-ul",
        "A labelled read-only value for detail pages.",
    ),
    ComponentDoc(
        "formset",
        "Formset",
        "list-ul",
        "A whole Django formset: management form, one row per form, and add/remove controls.",
    ),
    ComponentDoc(
        "reorder",
        "Reorder",
        "list-ul",
        "A list a person puts in their own order by dragging or with buttons.",
    ),
    ComponentDoc(
        "list-row",
        "List row",
        "list-ul",
        "A list row that offers its actions once, by swipe on a touch screen and "
        "from a menu.",
    ),
    ComponentDoc(
        "dropdown", "Dropdown", "list", "A trigger that reveals a floating panel."
    ),
    ComponentDoc(
        "nav-picker",
        "Nav picker",
        "search",
        "A search box over a list of links, for a dropdown, a card, a sidebar or a "
        "dialog.",
    ),
    ComponentDoc("modal", "Modal", "layout", "A dialog overlay opened via JavaScript."),
    ComponentDoc(
        "sheet",
        "Sheet",
        "layout",
        "A dialog that rises from the foot of a phone's screen and is centred on a "
        "wider one.",
    ),
    ComponentDoc(
        "placeholder",
        "Placeholder",
        "grid",
        "Empty-state stand-ins for pending content.",
    ),
]

COMPONENTS_BY_SLUG = {c.slug: c for c in COMPONENTS}
