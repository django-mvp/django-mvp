"""Contrast gate on the demo site's own two themes, ``mvp`` and ``mvp-dark``.

Source: demo/static/css/themes.css, demo/settings.py.

These carry django-mvp's branding and are loaded only by the demo, so nothing
here is a claim about the package (docs/adr/0016, docs/adr/0017). It is still
worth gating: the demo is the page a developer judges the package on. Ratios are
computed from the CSS rather than transcribed from a design note, so a later edit
to a colour is checked rather than trusted.
"""

import re
from pathlib import Path

import pytest
from coloraide import Color

from demo.settings import MVP_CONFIG as DEMO_MVP_CONFIG

THEME_CSS = (
    Path(__file__).resolve().parents[2] / "demo" / "static" / "css" / "themes.css"
)

THEME_NAMES = ("mvp", "mvp-dark")

#: WCAG 2.1 body-text floor. Every pairing below carries words somewhere in the
#: component set, so none qualifies for the looser allowance for large text.
AA_TEXT = 4.5

#: Pairings that fall below the floor today, each with the colour that fails.
#: They are expected failures, never a changed colour: a theme's colours are the
#: project's to choose, and a failure here asks for a new colour in its own change.
KNOWN_FAILURES: dict[tuple[str, str], str] = {
    (
        "mvp-dark",
        "border: base-300 on base-100",
    ): (
        "--color-base-300 (#0e1110) in demo/static/css/themes.css is 1.17:1 "
        "against base-100, below 1.3"
    ),
}

#: The floor for a border or divider, which carries no words: WCAG 1.4.11 asks 3:1
#: of a control's boundary, and this is the lower bar the demo has always held.
BORDER = 1.3

ROLES = (
    "primary",
    "secondary",
    "accent",
    "neutral",
    "info",
    "success",
    "warning",
    "error",
)
TEXT_ROLES = ("primary", "accent", "info", "success", "warning", "error")


def theme_properties(name: str) -> dict[str, str]:
    """Return the custom properties declared in the block that names a theme.

    Each block is read on its own: a scan of the whole file would let the last
    block's values overwrite the first, which reads as a clean pass over a theme
    nobody checked. A block may name several themes in one selector list.
    """
    source = THEME_CSS.read_text(encoding="utf-8")
    for selectors, block in re.findall(
        r"((?:\[data-theme=[^{]+?,?\s*)+)\{(.*?)\n\}", source, re.S
    ):
        if f'[data-theme="{name}"]' in selectors:
            found = dict(re.findall(r"^\s*(--[\w-]+):\s*([^;]+);", block, flags=re.M))
            return {key: value.strip() for key, value in found.items()}
    raise AssertionError(f"{THEME_CSS.name} declares no theme named {name!r}")


def contrast(foreground: str, background: str) -> float:
    """Return the WCAG contrast ratio of two CSS colours."""
    return Color(foreground).contrast(Color(background))


def pairs(props: dict[str, str]) -> dict[str, tuple[str, str, float]]:
    """Return each pairing the theme must keep readable: colours and the floor."""
    found = {
        "base-content on base-100": (
            props["--color-base-content"],
            props["--color-base-100"],
            AA_TEXT,
        )
    }
    for role in ROLES:
        found[f"{role}-content on {role}"] = (
            props[f"--color-{role}-content"],
            props[f"--color-{role}"],
            AA_TEXT,
        )
    for role in TEXT_ROLES:
        found[f"{role} as text on base-100"] = (
            props[f"--color-{role}"],
            props["--color-base-100"],
            AA_TEXT,
        )
    found["secondary as muted text on base-100"] = (
        props["--color-secondary"],
        props["--color-base-100"],
        AA_TEXT,
    )
    found["border: base-300 on base-100"] = (
        props["--color-base-300"],
        props["--color-base-100"],
        BORDER,
    )
    return found


CASES = [
    pytest.param(
        name,
        label,
        marks=(
            pytest.mark.xfail(reason=KNOWN_FAILURES[name, label], strict=True)
            if (name, label) in KNOWN_FAILURES
            else ()
        ),
        id=f"{name}: {label}",
    )
    for name in THEME_NAMES
    for label in pairs(theme_properties(name))
]


class TestDemoThemesAreWiredUp:
    def test_each_theme_is_defined(self):
        for name in THEME_NAMES:
            assert theme_properties(name)

    def test_the_site_opens_in_the_brand(self):
        assert DEMO_MVP_CONFIG["theme"]["default"] == "mvp"
        assert DEMO_MVP_CONFIG["theme"]["dark"] == "mvp-dark"


class TestDemoThemeContrast:
    @pytest.mark.parametrize(("name", "label"), CASES)
    def test_the_pairing_meets_its_floor(self, name, label):
        foreground, background, floor = pairs(theme_properties(name))[label]

        ratio = contrast(foreground, background)

        assert ratio >= floor, (
            f"{name}: {label} ({foreground} on {background}) is {ratio:.2f}:1, "
            f"below {floor}"
        )

    def test_the_contrast_helper_rejects_a_failing_pair(self):
        assert contrast("#8a8a8a", "#ffffff") < AA_TEXT
        assert contrast("#000000", "#ffffff") == pytest.approx(21.0, abs=0.01)
