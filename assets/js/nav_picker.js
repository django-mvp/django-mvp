// Alpine.data("mvpNavPicker"), registered in index.js: a search box over a
// list of links. The markup (mvp/templates/cotton/nav_picker/index.html)
// carries the settings as JSON and draws each row from an Alpine template.
//
// Links come from two places. Items written into the page are searched here,
// word by word, across the fields named in search. A url is asked as the
// person types, and its results follow the matching items, one link once.
//
// Focus stays in the search box, as the ARIA combobox pattern asks: the arrow
// keys move the active row, Enter follows it and Ctrl or Cmd with Enter opens
// it in a new tab. Escape empties the search, and once it is empty lets the
// key through to close whatever the picker sits in. Every row is a real link,
// so a middle click and "Open in new tab" work as they do anywhere.
//
// Before leaving the page the picker sends mvp-nav-picker-go, which carries
// the address and can be cancelled, so a page can go there its own way.

const DEBOUNCE_MS = 200;

function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function words(query) {
  return query.toLowerCase().split(/\s+/).filter(Boolean);
}

// The value at a dotted path of an object: "data.results".
function pluck(object, path) {
  if (!path) return object;
  return path.split(".").reduce((value, key) => (value == null ? value : value[key]), object);
}

function navPicker(config) {
  return {
    query: "",
    active: -1,
    expanded: false,
    loading: false,
    failed: false,
    remote: [],
    items: config.items || [],
    hrefField: config.href || "url",
    labelField: config.label || "label",
    searchFields: config.search || ["label", "description"],
    current: config.current || "",
    show: config.show || 0,
    url: config.url || "",
    resultsPath: config.results ?? "results",
    timer: null,
    request: 0,

    init() {
      this.$watch("query", () => this.searched());
      // A url with no items written into the page lists what it answers to
      // an empty search, so the picker is never blank before typing.
      if (this.url && !this.items.length) this.fetch("");
      this.reset();
      this.watchContainer();
    },

    // Items whose fields hold every word typed, those whose name starts
    // with the first word first, then whatever the url answered.
    get matches() {
      const typed = words(this.query);
      let local = this.items;
      if (typed.length) {
        local = local.filter((item) => {
          const haystack = this.searchFields
            .map((field) => String(item[field] ?? ""))
            .join(" ")
            .toLowerCase();
          return typed.every((word) => haystack.includes(word));
        });
        const first = typed[0];
        const starts = (item) =>
          String(item[this.labelField] ?? "")
            .toLowerCase()
            .replace(/^.*\//, "")
            .startsWith(first);
        local = [...local.filter(starts), ...local.filter((item) => !starts(item))];
      }
      if (!this.url || !this.query) return local;
      const seen = new Set(local.map((item) => item[this.hrefField]));
      return [...local, ...this.remote.filter((item) => !seen.has(item[this.hrefField]))];
    },

    // The rows drawn: every match, or before anything is typed the first
    // `show` of them and the current page, with a heading wherever the
    // group changes.
    get rows() {
      let shown = this.matches;
      if (this.show && !this.expanded && !this.query && shown.length > this.show) {
        shown = shown.filter((item, index) => index < this.show || this.isCurrent(item));
      }
      const rows = [];
      let group;
      shown.forEach((item, index) => {
        const heading = item.group || null;
        if (heading && heading !== group) rows.push({ key: `group:${heading}`, heading });
        group = heading;
        rows.push({ key: `item:${item[this.hrefField]}`, item, index });
      });
      return rows;
    },

    get options() {
      return this.rows.filter((row) => !row.heading).map((row) => row.item);
    },

    // A tick column only when some row is the page being looked at.
    get ticks() {
      return [...this.items, ...this.remote].some((item) => this.isCurrent(item));
    },

    get hidden() {
      return this.query ? 0 : this.matches.length - this.options.length;
    },

    isCurrent(item) {
      return Boolean(item.current) || (this.current !== "" && item[this.hrefField] === this.current);
    },

    initials(item) {
      return String(item[this.labelField] ?? "?").replace(/^.*\//, "").slice(0, 1).toUpperCase();
    },

    // The text with each word typed in bold, safe to put in x-html.
    mark(text) {
      const safe = escapeHtml(text);
      const typed = words(this.query).map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
      if (!typed.length) return safe;
      return safe.replace(new RegExp(`(${typed.map(escapeHtml).join("|")})`, "gi"), "<mark>$1</mark>");
    },

    searched() {
      this.active = this.query ? 0 : -1;
      if (!this.query) this.reset();
      if (!this.url) return;
      clearTimeout(this.timer);
      if (!this.query) {
        this.remote = [];
        this.loading = false;
        return;
      }
      this.loading = true;
      this.timer = setTimeout(() => this.fetch(this.query), DEBOUNCE_MS);
    },

    async fetch(query) {
      const asked = ++this.request;
      this.loading = true;
      this.failed = false;
      const address = new URL(this.url, window.location.href);
      address.searchParams.set("q", query);
      try {
        const response = await window.fetch(address, { headers: { Accept: "application/json" } });
        if (!response.ok) throw new Error(response.statusText);
        const answer = await response.json();
        if (asked !== this.request) return; // A later search has been asked since.
        const list = pluck(answer, this.resultsPath) || [];
        if (query) {
          this.remote = list;
        } else {
          this.items = list;
          this.reset();
        }
        if (this.query && this.active < 0) this.active = 0;
      } catch {
        if (asked === this.request) this.failed = true;
      } finally {
        if (asked === this.request) this.loading = false;
      }
    },

    // Back to how the picker opens: nothing typed, the rest folded away and
    // only the current page marked.
    reset() {
      this.expanded = false;
      this.active = this.options.findIndex((item) => this.isCurrent(item));
      this.$nextTick(() => this.reveal());
    },

    // Scrolls the list, never the page, so the active row is in view.
    reveal() {
      const list = this.$refs.list;
      const row = list?.querySelector(".is-active");
      if (!row) return;
      const top = row.offsetTop; // The list is positioned, so this is from its top.
      if (top < list.scrollTop) {
        list.scrollTop = top;
      } else if (top + row.offsetHeight > list.scrollTop + list.clientHeight) {
        list.scrollTop = top + row.offsetHeight - list.clientHeight;
      }
    },

    move(step) {
      const count = this.options.length;
      if (!count) return;
      if (this.active < 0) {
        this.active = step > 0 ? 0 : count - 1;
      } else {
        this.active = Math.min(Math.max(this.active + step, 0), count - 1);
      }
      this.$nextTick(() => this.reveal());
    },

    key(event) {
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        event.preventDefault();
        this.move(event.key === "ArrowDown" ? 1 : -1);
      } else if (event.key === "Home" && this.options.length) {
        event.preventDefault();
        this.active = 0;
        this.$nextTick(() => this.reveal());
      } else if (event.key === "End" && this.options.length) {
        event.preventDefault();
        this.active = this.options.length - 1;
        this.$nextTick(() => this.reveal());
      } else if (event.key === "Enter") {
        const item = this.options[this.active];
        if (!item) return;
        event.preventDefault();
        this.go(item[this.hrefField], event.ctrlKey || event.metaKey);
      } else if (event.key === "Escape" && this.query) {
        // Emptying the search is this Escape's whole job: the dialog or
        // panel around the picker stays open.
        event.preventDefault();
        event.stopPropagation();
        this.query = "";
      }
    },

    // A click with a modifier, or with the middle button, is the browser's.
    click(event, item) {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      this.go(item[this.hrefField], false);
    },

    go(href, newTab) {
      const sent = this.$el.closest(".mvp-nav-picker") || this.$root;
      const allowed = sent.dispatchEvent(
        new CustomEvent("mvp-nav-picker-go", {
          bubbles: true,
          cancelable: true,
          detail: { href, newTab },
        }),
      );
      if (!allowed) return;
      if (newTab) {
        window.open(href, "_blank", "noopener");
      } else {
        window.location.assign(href);
      }
    },

    // A picker inside a popover, a dialog or a details opens ready to type
    // into. One sitting on the page leaves the focus where it is.
    watchContainer() {
      const container = this.$root.parentElement?.closest("[popover], dialog, details, .dropdown");
      if (!container) return;
      const opened = () => {
        this.query = "";
        this.reset();
        // The panel is drawn before it can take focus.
        requestAnimationFrame(() => this.$refs.input.focus());
      };
      container.addEventListener("toggle", (event) => {
        if (event.newState === "open" || container.open) opened();
      });
      // A dialog opened with showModal() sends no toggle event in every browser.
      if (container.tagName === "DIALOG") {
        new MutationObserver(() => {
          if (container.open) opened();
        }).observe(container, { attributes: true, attributeFilter: ["open"] });
      }
      // dropdown.js makes the panel a popover once the page is live, after
      // this runs, so the toggle is heard on the panel itself.
      const panel = this.$root.closest(".dropdown-content");
      if (panel && panel !== container) {
        panel.addEventListener("toggle", (event) => {
          if (event.newState === "open") opened();
        });
      }
    },
  };
}

export function registerNavPicker(Alpine) {
  Alpine.data("mvpNavPicker", navPicker);
}
