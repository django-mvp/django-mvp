// Alpine.data("mvpShareCopy"), registered in index.js; the markup carries configuration
// only (docs/adr/0035-behaviour-lives-in-registered-alpine-components.md).
// The share sheet's Copy link row. The root element's data attributes hold the address
// and the two labels, so the translated words stay in the template.
//   data-url           the address to copy; the current page's when empty
//   data-copy-label    what the row says at rest
//   data-copied-label  what it says for a moment after copying
const CONFIRMATION_MS = 2000;

function shareCopy() {
  return {
    copied: false,
    timer: null,

    get label() {
      const { copyLabel, copiedLabel } = this.$root.dataset;
      return this.copied ? copiedLabel : copyLabel;
    },

    // What a screen reader is told: nothing until the address is copied.
    get status() {
      return this.copied ? this.$root.dataset.copiedLabel : "";
    },

    async copy() {
      await navigator.clipboard.writeText(this.$root.dataset.url || window.location.href);
      this.copied = true;
      clearTimeout(this.timer);
      this.timer = setTimeout(() => {
        this.copied = false;
      }, CONFIRMATION_MS);
    },

    destroy() {
      clearTimeout(this.timer);
    },
  };
}

export function registerShare(Alpine) {
  Alpine.data("mvpShareCopy", shareCopy);
}
