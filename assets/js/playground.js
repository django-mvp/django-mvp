// The Configure panel of a playground view (mvp/playground/, FS-023): opening and
// closing it, copying what it shows, and telling the page when a swap needs a full
// load. The form posts with htmx from its own attributes; this file holds the rest.

const STORAGE_KEY = "mvp-playground-open";

// From this width the panel is a card at the end of the screen, below it a sheet.
const WIDE_QUERY = "(min-width: 64rem)";

// A drag down on the grab bar or the heading by this many pixels closes the sheet.
const CLOSE_DRAG = 60;

// How long a button shows its confirmation before the label comes back.
const FLASH_MS = 1500;

const CONTROLS =
  "[data-playground-open], [data-playground-close], " +
  "[data-playground-copy], [data-playground-share]";

const HANDLES = ".mvp-playground-grab, .mvp-playground-head";

const FIELDS = "input:not([type=hidden]), select, textarea";

function panel() {
  return document.getElementById("mvp-playground");
}

function trigger() {
  return document.querySelector("[data-playground-open]");
}

function remember(open) {
  try {
    sessionStorage.setItem(STORAGE_KEY, open ? "1" : "");
  } catch {
    // Storage can be blocked; the panel then starts closed on each load.
  }
}

function remembered() {
  try {
    return sessionStorage.getItem(STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

// Brings the button and the stored state in step with the dialog.
function sync() {
  const dialog = panel();
  const open = Boolean(dialog?.open);
  trigger()?.setAttribute("aria-expanded", open ? "true" : "false");
  remember(open);
}

// A modal dialog: the page behind it cannot be used while it is open.
function setOpen(open, focus) {
  const dialog = panel();
  if (!dialog) return;
  if (open && !dialog.open) dialog.showModal();
  if (!open && dialog.open) dialog.close();
  sync();
  if (open && focus) dialog.querySelector(FIELDS)?.focus();
}

function flash(button, text) {
  const label = button.querySelector("span");
  if (!label) return;
  const before = label.textContent;
  label.textContent = text;
  setTimeout(() => {
    label.textContent = before;
  }, FLASH_MS);
}

// For a page that is not a secure context, where the clipboard API is absent.
function copyWithSelection(text) {
  const area = document.createElement("textarea");
  area.value = text;
  area.setAttribute("readonly", "");
  area.style.position = "fixed";
  area.style.opacity = "0";
  document.body.appendChild(area);
  area.select();
  try {
    document.execCommand("copy");
  } catch {
    // Nothing more to try: the text stays on screen to be copied by hand.
  }
  area.remove();
}

function copy(text, button) {
  const done = () => flash(button, button.dataset.copied || "Copied");
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done, () => {
      copyWithSelection(text);
      done();
    });
  } else {
    copyWithSelection(text);
    done();
  }
}

function onControl(event) {
  const target = event.target.closest(CONTROLS);
  if (!target) return;
  if (target.hasAttribute("data-playground-open")) {
    setOpen(!panel().open, true);
  } else if (target.hasAttribute("data-playground-close")) {
    setOpen(false, true);
  } else if (target.hasAttribute("data-playground-copy")) {
    const source = document.querySelector(target.dataset.playgroundCopy);
    if (source) copy(source.textContent, target);
  } else {
    const marker = document.querySelector("[data-playground-url]");
    const address = marker ? marker.dataset.playgroundUrl : location.pathname;
    copy(new URL(address, location.href).href, target);
  }
}

// A click on the backdrop lands on the dialog itself, outside its box.
function onBackdrop(event) {
  const dialog = panel();
  if (!dialog?.open || event.target !== dialog) return;
  const box = dialog.getBoundingClientRect();
  const inside =
    event.clientX >= box.left &&
    event.clientX <= box.right &&
    event.clientY >= box.top &&
    event.clientY <= box.bottom;
  if (!inside) setOpen(false, false);
}

// Drag the grab bar down on a phone to put the panel away.
function startDrag() {
  let startY = null;
  document.addEventListener("pointerdown", (event) => {
    const handle = event.target.closest(HANDLES);
    const sheet = !window.matchMedia(WIDE_QUERY).matches;
    startY = handle && sheet ? event.clientY : null;
  });
  document.addEventListener("pointerup", (event) => {
    if (startY !== null && event.clientY - startY > CLOSE_DRAG) setOpen(false, false);
    startY = null;
  });
}

function sources(root) {
  const found = new Set();
  const elements = root.querySelectorAll("script[src], link[rel=stylesheet][href]");
  for (const element of elements) {
    found.add(element.getAttribute("src") || element.getAttribute("href"));
  }
  return found;
}

function inlineSizes(root) {
  return [...root.querySelectorAll("script:not([src])")]
    .map((element) => element.textContent.length)
    .join();
}

// The address of the page the panel asked for, as the response states it.
function configuredAddress(xhr, incoming) {
  const marker = incoming.querySelector("[data-playground-url]");
  return xhr.getResponseHeader("HX-Push-Url") || marker?.dataset.playgroundUrl;
}

// A setting can bring a part whose script or style the page has not loaded, such as a
// row set's. The swap only replaces the stage, so the page is loaded whole instead and
// the panel opens again from the stored state.
function onBeforeSwap(event) {
  const { xhr, requestConfig, shouldSwap } = event.detail;
  if (!xhr || !shouldSwap || !requestConfig?.elt?.closest("#mvp-playground")) return;
  const incoming = new DOMParser().parseFromString(xhr.responseText, "text/html");
  const have = sources(document);
  const missing = [...sources(incoming.head)].some((source) => !have.has(source));
  const changed = inlineSizes(incoming.head) !== inlineSizes(document.head);
  const address = configuredAddress(xhr, incoming);
  if ((missing || changed) && address) {
    event.detail.shouldSwap = false;
    location.assign(address);
  }
}

// Tells assistive technology the page was redrawn: the message is cleared first so the
// same words are read again after the next change.
function announce() {
  const status = document.getElementById("mvp-playground-status");
  if (!status) return;
  const message = status.dataset.updated || "";
  status.textContent = "";
  requestAnimationFrame(() => {
    status.textContent = message;
  });
}

// Keeps the focus on the control the reader changed if a swap took it away.
function keepFocus() {
  let focused = null;
  document.addEventListener("htmx:beforeRequest", (event) => {
    if (!event.detail.elt?.closest?.("#mvp-playground")) return;
    focused = document.activeElement?.id || null;
  });
  document.addEventListener("htmx:afterSettle", () => {
    const dialog = panel();
    if (!focused || !dialog?.open) return;
    const control = document.getElementById(focused);
    if (control && document.activeElement !== control) control.focus();
  });
}

function onSettle(event) {
  const target = event.detail?.target;
  if (target !== document.body) sync();
  if (target?.id === "mvp-playground-stage") announce();
}

// The panel's stored state is applied to the page's own markup, on load and after a
// boosted navigation. Registered by index.js with onPage.
export function restorePlayground() {
  setOpen(remembered(), false);
}

export function startPlayground() {
  document.addEventListener("click", onControl);
  document.addEventListener("click", onBackdrop);
  // Escape closes the dialog natively; the stored state follows it.
  document.addEventListener(
    "close",
    (event) => {
      if (event.target === panel()) sync();
    },
    true
  );
  document.addEventListener("htmx:beforeSwap", onBeforeSwap);
  // The button is redrawn with the page, so it is told again whether the panel is open.
  document.addEventListener("htmx:afterSettle", onSettle);
  startDrag();
  keepFocus();
}
