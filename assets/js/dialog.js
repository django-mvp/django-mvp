// Opening and closing a <dialog> from a button, and going to the page a select
// names, from attributes in the markup rather than onclick or onchange. A site whose
// Content-Security-Policy leaves out 'unsafe-inline' refuses to run inline handlers,
// and these controls would do nothing there.
//
//   <button type="button" data-mvp-dialog-open="delete-order">  showModal() on #delete-order
//   <button type="button" data-mvp-dialog-close>                close() on the dialog it is in
//   <select data-mvp-navigate>                                  go to the chosen option's value
//
// A closing button stays type="button" rather than sitting in a <form method="dialog">:
// a dialog inside another form would lose that inner form to the parser, and its
// button would submit the outer form instead.
//
// One listener on the document, bound once, looks the control up when the event fires,
// so markup a body swap or an htmx response brings in works without being bound.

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
