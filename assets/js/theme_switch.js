// A theme swap repaints the page at once, with no transitions.
//
// daisyUI's menu links and buttons transition their colours over 0.2s and
// some elements transition everything, while page text does not. Left alone, the
// background changes first and the rest trails behind it. Transitions are
// switched off for the swap only, the technique next-themes calls
// disableTransitionOnChange, and come back on the next frame.

const STYLE_ATTRIBUTE = "data-theme-switch";
const root = document.documentElement;

// Runs `change`, which sets the theme, with transitions off. With no change
// given, it holds them off for whatever sets the theme before the next frame.
export function withoutTransitions(change = () => {}) {
  const style = document.createElement("style");
  style.setAttribute(STYLE_ATTRIBUTE, "");
  style.textContent = "*,*::before,*::after{transition:none!important}";
  document.head.appendChild(style);

  change();

  // Reading a computed style forces the new theme to be applied while the
  // rule above is still in place, so no transition starts from the old one.
  // It is read again before the rule goes, for a theme set by someone else
  // after this call.
  getComputedStyle(root).color;
  requestAnimationFrame(() => {
    getComputedStyle(root).color;
    style.remove();
  });
}

// theme-change sets the attribute from its own click and change listeners.
// A capture listener on the document runs first, so the style is already in
// place when the library acts, and the attribute change lands inside it.
export function startThemeSwitch() {
  const controls = "[data-set-theme],[data-toggle-theme],select[data-choose-theme]";
  const prepare = (event) => {
    if (event.target.closest?.(controls)) {
      withoutTransitions();
    }
  };
  document.addEventListener("click", prepare, true);
  document.addEventListener("change", prepare, true);
}
