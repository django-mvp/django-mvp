"""Made-up projects for the nav-picker page, held in lists so no model is needed."""

from django.http import JsonResponse
from django.urls import reverse

# The projects a person works on, newest first: what a switcher lists.
MINE = [
    ("geo-lab", "heat-flow-portal", "Heat flow measurements from boreholes worldwide", True),
    ("geo-lab", "sample-catalogue", "Rock and core samples with their storage locations", True),
    ("geo-lab", "field-notebook", "Notes, photos and sketches from fieldwork", False),
    ("field-station", "weather-logger", "Readings from the station's automatic sensors", False),
    ("geo-lab", "thin-section-atlas", "Microscope images of thin sections, by mineral", True),
    ("core-team", "lab-booking", "Book instruments and rooms in the lab", True),
    ("geo-lab", "isotope-results", "Isotope ratios from the mass spectrometer", False),
    ("core-team", "style-guide", "How our pages, forms and charts should look", False),
    ("field-station", "trail-cameras", "Images from the cameras along the valley trail", False),
    ("geo-lab", "seismic-archive-of-the-northern-valley-monitoring-network",
     "Every recording the valley network has made since it was installed, by station and day", True),
    ("core-team", "onboarding", "Everything a new member of the group needs in the first week", False),
    ("geo-lab", "drill-logs", "Daily logs from the drilling campaigns", True),
]  # fmt: skip

# Many more, for the example that searches the server.
_WORDS = [
    "basin", "crust", "delta", "fault", "glacier", "karst", "lava", "mantle",
    "moraine", "plume", "reef", "rift", "shelf", "slope", "terrace", "trench",
]  # fmt: skip
_KINDS = ["survey", "model", "archive", "atlas", "dataset", "toolkit", "map", "pipeline"]
_OWNERS = ["geo-lab", "field-station", "core-team", "ocean-group", "ice-lab"]
EVERYTHING = MINE + [
    (
        _OWNERS[(i + j) % len(_OWNERS)],
        f"{word}-{kind}",
        f"The {kind} of {word} work in the {_OWNERS[(i + j) % len(_OWNERS)]} group",
        (i + j) % 3 == 0,
    )
    for i, word in enumerate(_WORDS)
    for j, kind in enumerate(_KINDS)
]


def project_link(owner, name):
    """The nav-picker page about one project."""
    return f"{reverse('component-doc', args=['nav-picker'])}?project={owner}/{name}"


def as_item(row, chosen=None, group=False):
    """One project in the shape the picker reads."""
    owner, name, description, private = row
    item = {
        "url": project_link(owner, name),
        "label": f"{owner}/{name}",
        "name": name,
        "owner": owner,
        "description": description,
        "private": private,
        "current": chosen == (owner, name),
    }
    if group:
        item["group"] = owner
    return item


def nav_picker_context(request):
    """The project being looked at and the lists each example draws."""
    owner, _, name = request.GET.get("project", "").partition("/")
    found = next(
        (row for row in EVERYTHING if (row[0], row[1]) == (owner, name)), MINE[0]
    )
    chosen = (found[0], found[1])
    return {
        "project": as_item(found, chosen),
        "my_projects": [as_item(row, chosen) for row in MINE],
        "grouped_projects": [
            as_item(row, chosen, group=True)
            for row in sorted(MINE, key=lambda row: row[0])
        ],
        "recent_projects": [as_item(row, chosen) for row in MINE[:4]],
    }


def project_search(request):
    """Every project whose name or description holds each word of q, as JSON."""
    words = request.GET.get("q", "").lower().split()
    found = [
        row
        for row in EVERYTHING
        if all(word in f"{row[0]}/{row[1]} {row[2]}".lower() for word in words)
    ]
    return JsonResponse({"results": [as_item(row) for row in found[:20]]})
