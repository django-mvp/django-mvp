/*
 * Focus after a boosted navigation.
 *
 * A full page load starts focus at the top of the document, so the skip link is
 * the first thing a keyboard user reaches. A boosted navigation swaps the body and
 * leaves focus on the link that was clicked, which is gone, so the browser drops
 * it to the body and a screen reader announces nothing of the new page. Moving
 * focus to the new page's <main id="mvp-main"> (tabindex="-1", so only a script or
 * the skip link can focus it) starts the reader at the content, as the skip link
 * would. `preventScroll` leaves the scroll position to htmx.
 */

export function startMainFocus() {
  document.addEventListener("htmx:afterSettle", (event) => {
    if (event.detail?.target !== document.body) return;
    document.getElementById("mvp-main")?.focus({ preventScroll: true });
  });
}
