// The fades of a scroller (<c-mvp.scroller>) where the browser has no scroll-driven
// animations. mvp/tailwind/scroller.css does this in CSS where it can; here each
// row's --fade-start and --fade-end are set from its scroll position instead.

const FADE = 20;

function mark(row) {
  const max = row.scrollWidth - row.clientWidth;
  const x = Math.abs(row.scrollLeft);
  row.style.setProperty("--fade-start", `${max > 1 ? Math.min(x, FADE) : 0}px`);
  row.style.setProperty("--fade-end", `${max > 1 ? Math.min(max - x, FADE) : 0}px`);
}

function markAll() {
  document.querySelectorAll(".mvp-scroller").forEach(mark);
}

// Marks the scrollers of content htmx just brought in, and those already there when the
// window is resized or a row is scrolled. Registered by index.js with onContent.
export function markScrollers(root = document) {
  if (window.CSS && CSS.supports("animation-timeline: scroll()")) return;
  root.querySelectorAll?.(".mvp-scroller").forEach(mark);
  if (root.matches?.(".mvp-scroller")) mark(root);
}

let started = false;

export function startScrollers() {
  if (started || (window.CSS && CSS.supports("animation-timeline: scroll()"))) return;
  started = true;
  document.addEventListener(
    "scroll",
    (event) => {
      if (event.target.classList?.contains("mvp-scroller")) mark(event.target);
    },
    true,
  );
  window.addEventListener("resize", markAll);
}
