// Alpine.data("mvpNavPicker"), registered in index.js: a search box over
// links that a server finds. The markup (mvp/templates/cotton/nav_picker/
// index.html) carries the settings as data attributes and draws each row
// from the developer's Alpine template.
//
// The server is asked url?q=words, and once with no words when the page
// loads. It answers JSON in the shape of a paginated Django REST framework
// list: the links under results, the next page's address under next.

const DEBOUNCE_MS = 200;

function navPicker() {
  return {
    query: "",
    items: [],
    nextPage: null,
    loading: false,
    failed: false,
    asked: 0,

    init() {
      let timer;
      this.$watch("query", () => {
        clearTimeout(timer);
        timer = setTimeout(() => this.search(), DEBOUNCE_MS);
      });
      this.search();
    },

    // The links under a heading for each group, in the order the groups
    // first appear, so a page shown later adds to the headings above it.
    get sections() {
      const path = this.$root.dataset.group;
      const sections = new Map();
      for (const item of this.items) {
        const name = path
          ? (path.split(".").reduce((value, key) => value?.[key], item) ?? "")
          : "";
        if (!sections.has(name)) sections.set(name, { name, items: [] });
        sections.get(name).items.push(item);
      }
      return [...sections.values()];
    },

    search() {
      const { url, param } = this.$root.dataset;
      const address = new URL(url, window.location.href);
      if (this.query) address.searchParams.set(param, this.query);
      this.load(address, false);
    },

    more() {
      if (this.nextPage) this.load(this.nextPage, true);
    },

    async load(address, append) {
      const asked = ++this.asked;
      this.loading = true;
      this.failed = false;
      try {
        const response = await fetch(address, {
          headers: { Accept: "application/json" },
        });
        if (!response.ok) throw new Error(response.statusText);
        const answer = await response.json();
        if (asked !== this.asked) return; // A later search has been asked since.
        const { results, next } = this.$root.dataset;
        const found = answer[results] || [];
        this.items = append ? [...this.items, ...found] : found;
        this.nextPage = answer[next] || null;
      } catch {
        if (asked === this.asked) {
          this.failed = true;
          // The links listed belong to an earlier search, so offering
          // their next page under a new search would mix the two.
          if (!append) this.nextPage = null;
        }
      } finally {
        if (asked === this.asked) this.loading = false;
      }
    },
  };
}

export function registerNavPicker(Alpine) {
  Alpine.data("mvpNavPicker", navPicker);
}
