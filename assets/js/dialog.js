// Buttons that open and close a <dialog>, and a select that goes to the page it names,
// driven by data attributes rather than onclick or onchange, which a Content-Security-Policy
// without 'unsafe-inline' refuses to run. Closing stays type="button": see the c-modal docs.

const OPEN = "[data-mvp-dialog-open]";
const CLOSE = "[data-mvp-dialog-close]";
const NAVIGATE = "select[data-mvp-navigate]";

function onClick(event) {
  const opener = event.target.closest(OPEN);
  if (opener) {
    document.getElementById(opener.dataset.mvpDialogOpen)?.showModal();
    return;
  }
  event.target.closest(CLOSE)?.closest("dialog")?.close();
}

function onChange(event) {
  if (event.target.matches(NAVIGATE)) {
    window.location.assign(event.target.value);
  }
}

export function startDialogControls() {
  document.addEventListener("click", onClick);
  document.addEventListener("change", onChange);
}
