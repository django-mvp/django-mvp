/*
 * htmx's head-support extension, limited to the elements that ask for it.
 *
 * On its own, htmx carries only the new page's <title> across a boosted swap,
 * so a page that loads its own stylesheet or script in <head> loses it when it
 * is reached from a boosted link. head-support merges the new page's head into
 * the current one instead. The sidebar turns it on with hx-ext="head-support"
 * whenever MVP_CONFIG["layout"]["sidebar"]["boost"] is set, and a site that
 * boosts other links can do the same on any element.
 *
 * Once defined, the extension listens to every swap on the page, whatever
 * hx-ext says. The listener below cancels the merge unless the element that
 * made the request sits inside one that enables head-support, so a list
 * filter or any other partial swap leaves the head alone.
 */

import "htmx-ext-head-support";

function enablesHeadSupport(element) {
  const value = element.getAttribute("hx-ext") ?? element.getAttribute("data-hx-ext") ?? "";
  return value.split(",").some((name) => name.trim() === "head-support");
}

function requestedFromHeadSupport(element) {
  for (let node = element; node instanceof Element; node = node.parentElement) {
    if (node.hasAttribute("hx-ext") || node.hasAttribute("data-hx-ext")) {
      if (enablesHeadSupport(node)) return true;
    }
  }
  return false;
}

export function startHeadSupport() {
  document.addEventListener("htmx:beforeHeadMerge", (event) => {
    const requester = event.detail?.requestConfig?.elt;
    // Back and forward restore a page from history, with no requesting
    // element. Merge when the restored page enables head-support somewhere,
    // which is what a boosted sidebar on that page means.
    const enabled = requester
      ? requestedFromHeadSupport(requester)
      : document.querySelector('[hx-ext*="head-support"], [data-hx-ext*="head-support"]') !== null;
    if (!enabled) event.preventDefault();
  });
}
