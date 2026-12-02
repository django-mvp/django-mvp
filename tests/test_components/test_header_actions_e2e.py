"""The header's actions are drawn at one size, with a small gap between them.

Icon size and spacing are computed layout, so only a browser can settle them.
A project's own square button in the header's end region (a notifications bell,
say) sits outside the actions row and has to match it.
"""

import pytest

from tests.conftest import requires_browser

pytestmark = [pytest.mark.e2e, requires_browser]

PAGE = "/theme/"

ADD_A_SQUARE_BUTTON = """
    () => {
      const bell = document.createElement('button');
      bell.id = 'bell';
      bell.className = 'btn btn-ghost btn-square';
      bell.textContent = 'x';
      document.querySelector('.mvp-header .navbar-end').prepend(bell);
    }
"""


def _computed(page, selector, prop):
    return page.evaluate(
        """([selector, prop]) =>
          getComputedStyle(document.querySelector(selector))[prop]""",
        [selector, prop],
    )


def _icon_px(page, selector):
    """The icon size as whole pixels: 0.94rem draws at 15.04px."""
    return round(float(_computed(page, selector, "fontSize").removesuffix("px")))


@pytest.mark.django_db(transaction=True)
class TestHeaderActions:
    def test_actions_draw_their_icons_at_15px(self, page, live_server):
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{PAGE}")

        assert _icon_px(page, ".mvp-header .mvp-actions .btn") == 15

    def test_actions_sit_4px_apart(self, page, live_server):
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{PAGE}")

        assert _computed(page, ".mvp-header .mvp-actions", "columnGap") == "4px"

    def test_a_square_button_in_the_header_end_matches_the_actions(
        self, page, live_server
    ):
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{PAGE}")
        page.evaluate(ADD_A_SQUARE_BUTTON)

        assert _icon_px(page, "#bell") == 15

    def test_the_copy_under_the_sidebar_brand_matches_at_phone_width(
        self, page, live_server
    ):
        page.set_viewport_size({"width": 390, "height": 800})
        page.goto(f"{live_server.url}{PAGE}")
        # The packaged actions are small buttons, which the sidebar sizes by
        # its own text size unless the actions' rule outranks it.
        page.evaluate(
            "() => document.querySelectorAll('.mvp-sidebar-actions .btn')"
            ".forEach((btn) => btn.classList.add('btn-sm'))"
        )

        selector = ".mvp-sidebar-actions .btn"
        assert _icon_px(page, selector) == 15
        assert _computed(page, ".mvp-sidebar-actions", "columnGap") == "4px"
