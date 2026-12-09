/*
 * Opens and closes a sidebar group that has a page of its own.
 *
 * Such a group is a row holding the group's link and a toggle button, with
 * the pages under it in a list beside them (menus/sidebar/parent.html). The
 * button shows or hides that list and says which it is with aria-expanded.
 * The listener sits on the document, so a sidebar swapped in by a boosted
 * navigation needs nothing rebound.
 */

const TOGGLE = ".mvp-nav-branch-toggle";

function setOpen(toggle, open) {
  const list = document.getElementById(toggle.getAttribute("aria-controls"));
  toggle.setAttribute("aria-expanded", open ? "true" : "false");
  toggle.classList.toggle("is-open", open);
  if (list) {
    list.classList.toggle("menu-dropdown-show", open);
  }
}

export function startNavBranches() {
  document.addEventListener("click", (event) => {
    const toggle = event.target instanceof Element ? event.target.closest(TOGGLE) : null;
    if (!toggle) {
      return;
    }
    event.preventDefault();
    setOpen(toggle, toggle.getAttribute("aria-expanded") !== "true");
  });
}
