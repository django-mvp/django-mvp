/**
 * The list page's filter form (list_view.html).
 *
 * The listeners sit on the document and are bound once, from index.js, so a
 * boosted navigation that visits a list page again adds none. `formdata` is
 * listened for in the capture phase: it does not bubble, and capturing it there
 * needs no element to exist when this runs.
 *
 * formdata — a field nobody set stays out of the address. An entry is dropped
 *   when its value is empty, or when it is "unknown" from a <select>: that is
 *   the empty choice of Django's NullBooleanSelect. A search for the word
 *   "unknown" is typed, not chosen, so it is kept (FS-005).
 *
 * focusin/focusout — a toolbar field that holds several values is a
 *   [data-mvp-toolbar-field] wrapper naming its field. Its value is remembered
 *   when focus enters it, and the form is submitted when focus leaves it with
 *   a different value, so a list that opens applies once, on closing, and not
 *   at all when nothing changed (FS-005 US-3). The check waits a task: a
 *   widget may move focus inside itself through a moment where nothing in it
 *   has focus.
 *
 * change — a field a layout draws inline in the toolbar (inside
 *   `.mvp-toolbar-inline`, and in the filter form) submits the form when its
 *   value changes. A typed input (text, search, number, email, url, tel, a
 *   date or a time, or a textarea) is left out: it applies on Enter, through the form's hidden
 *   submit button, so typing is never cut short (FS-024 US-2).
 *
 * click — on a phone the button marked [data-mvp-filter-row-toggle] opens and
 *   closes the filter row its aria-controls names: the row's data-collapsed
 *   is flipped and the button's aria-expanded follows it.
 *
 * htmx:afterSettle — after the list region is swapped, the top of the list
 *   (the toolbar and the count) is brought back just under the header if the
 *   visitor had scrolled past it, and the page is left alone otherwise. The
 *   region says hx-swap="outerHTML show:none" and its controls inherit it,
 *   because the region is display: contents and htmx has no box to scroll to.
 *   The layout's header height, --mvpl-header-h, is the scroll margin of the
 *   region's children while the header stays in place, so scrolling the first
 *   child to its start clears a pinned header.
 */
const FORM_ID = "filterForm";

const chosenUnknown = (form) =>
  new Set(
    [...form.elements]
      .filter(
        (el) =>
          el.tagName === "SELECT" &&
          [...el.selectedOptions].some((option) => option.value === "unknown"),
      )
      .map((el) => el.name),
  );

const started = new WeakMap();

const valueOf = (wrapper) => {
  const form = wrapper.closest("form");
  const name = wrapper.dataset.mvpToolbarField;
  return form ? new FormData(form).getAll(name).join("\u0000") : "";
};

const TEXT_LIKE = [
  "text", "search", "number", "email", "url", "tel",
  "date", "time", "datetime-local", "month", "week",
];

/** Starts the list page's filter form. Call it once, when the script loads. */
export function startListView() {
  document.addEventListener(
    "formdata",
    (event) => {
      if (event.target.id !== FORM_ID) return;
      const data = event.formData;
      const fromSelect = chosenUnknown(event.target);
      const entries = [...data.entries()];
      for (const key of new Set(entries.map(([key]) => key))) data.delete(key);
      for (const [key, value] of entries) {
        if (value === "") continue;
        if (value === "unknown" && fromSelect.has(key)) continue;
        data.append(key, value);
      }
    },
    true,
  );


  document.addEventListener("focusin", (event) => {
    const wrapper = event.target.closest?.("[data-mvp-toolbar-field]");
    if (wrapper && !started.has(wrapper)) started.set(wrapper, valueOf(wrapper));
  });

  document.addEventListener("click", (event) => {
    const button = event.target.closest?.("[data-mvp-filter-row-toggle]");
    if (!button) return;
    const row = document.getElementById(button.getAttribute("aria-controls"));
    if (!row) return;
    const collapsed = row.toggleAttribute("data-collapsed");
    button.setAttribute("aria-expanded", String(!collapsed));
  });


  document.addEventListener("change", (event) => {
    const field = event.target;
    if (!field.closest?.(".mvp-toolbar-inline")) return;
    if (field.tagName === "TEXTAREA") return;
    if (field.tagName === "INPUT" && TEXT_LIKE.includes(field.type)) return;
    const form = field.form;
    if (form && form.id === FORM_ID) form.requestSubmit();
  });

  document.addEventListener("focusout", (event) => {
    const wrapper = event.target.closest?.("[data-mvp-toolbar-field]");
    if (!wrapper) return;
    setTimeout(() => {
      if (wrapper.contains(document.activeElement)) return;
      if (!started.has(wrapper)) return;
      const changed = started.get(wrapper) !== valueOf(wrapper);
      started.delete(wrapper);
      if (changed) wrapper.closest("form").requestSubmit();
    });
  });

  document.addEventListener("htmx:afterSettle", (event) => {
    const region = document.querySelector("[data-mvp-list-region]");
    if (!region || event.detail.target?.id !== region.id) return;
    const top = [...region.children].find((el) => el.getClientRects().length);
    if (!top) return;
    const clear = parseFloat(getComputedStyle(top).scrollMarginTop) || 0;
    if (top.getBoundingClientRect().top < clear - 1) top.scrollIntoView({ block: "start" });
  });
}
