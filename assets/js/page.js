/*
 * How behaviour bound to the page's own markup starts, and starts again.
 *
 * A boosted navigation swaps the body for new markup. Alpine components start
 * and stop with their element, and a listener on `document` looks its element up
 * when the event fires, so neither needs help. Anything that walks the DOM once
 * and binds what it finds does: it ran against markup that is now gone.
 *
 * `onPage(fn)` runs `fn` when the page loads and again after every swap of the
 * body. Use it for what is bound to elements of the page: a library that attaches
 * listeners to the controls it finds, a measurement of the header.
 *
 * `onContent(fn)` runs `fn(root)` for each piece of new content htmx brings in,
 * the whole body on load included, and so also for the part of a page a filter,
 * a sort or a page change replaces. Use it for what upgrades elements in place and
 * can tell an element it has already upgraded.
 *
 * Every module that needs either registers here from index.js, so a module added
 * later works after a boosted navigation without a second list to remember.
 */

const pageHooks = [];
const contentHooks = [];

// One hook that throws must not stop the others, or the bundle that called it.
function guarded(fn, ...args) {
  try {
    fn(...args);
  } catch (error) {
    console.error(error);
  }
}

export function onPage(fn) {
  pageHooks.push(fn);
}

export function onContent(fn) {
  contentHooks.push(fn);
}

/** Runs the page hooks now and after each body swap, and the content hooks as content arrives. */
export function startPage() {
  const runPage = () => pageHooks.forEach((fn) => guarded(fn));
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", runPage, { once: true });
  } else {
    runPage();
  }
  document.addEventListener("htmx:afterSettle", (event) => {
    if (event.detail?.target === document.body) runPage();
  });
  document.addEventListener("htmx:load", (event) => {
    contentHooks.forEach((fn) => guarded(fn, event.target));
  });
}
