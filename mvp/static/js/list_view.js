/**
 * The list page's filter form (list_view.html).
 *
 * The listeners sit on the document, and `formdata` in the capture phase: it
 * does not bubble, and capturing it there needs no element to exist when this
 * file runs.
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
 * click — on a phone the button marked [data-mvp-filter-row-toggle] opens and
 *   closes the filter row its aria-controls names: the row's data-collapsed
 *   is flipped and the button's aria-expanded follows it.
 */
(() => {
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

  const started = new WeakMap();

  const valueOf = (wrapper) => {
    const form = wrapper.closest("form");
    const name = wrapper.dataset.mvpToolbarField;
    return form ? new FormData(form).getAll(name).join("\u0000") : "";
  };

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
})();
