/*
 * The shipped front-end runtime.
 *
 * Everything the components need at page load is bundled here and built into
 * mvp/static/js/django-mvp.js, a committed artifact. Nothing is fetched from
 * a third party at run time, so a project that installs the package gets a
 * front end that works without depending on a CDN staying up or staying honest.
 *
 * The bundle is not configurable. These libraries are what the components are
 * written against, so a project cannot swap or drop one without breaking the
 * markup the package ships. A project adding its own Alpine plugins or htmx
 * extensions does so from its own base template, in `{% block head %}`.
 * htmx's head-support extension is bundled, so a project enables it with
 * hx-ext="head-support" rather than shipping a copy.
 *
 * Build:  npm run build:js        (readable, for local work)
 *         npm run build:js:prod   (minified, what ships)
 */

import Alpine from "alpinejs";
import persist from "@alpinejs/persist";
import htmx from "htmx.org";
import { themeChange } from "theme-change";

import { registerBreadcrumbs } from "./breadcrumbs.js";
import { startDropdowns } from "./dropdown.js";
import { startHeadSupport } from "./head_support.js";
import { registerFormset } from "./formset.js";
import { startHeaderHeight } from "./header_height.js";
import { registerInstallPage } from "./install.js";
import { startNavBranches } from "./nav_branch.js";
import { registerNavPicker } from "./nav_picker.js";
import { registerPageSide } from "./page_side.js";
import { registerPageSideColumn } from "./page_side_column.js";
import { startPlayground } from "./playground.js";
import { startRail } from "./rail.js";
import { registerReorder } from "./reorder.js";
import { registerRowActions } from "./row_actions.js";
import { startScrollers } from "./scroller.js";
import { startSearch } from "./search.js";
import { registerSheet } from "./sheet.js";
import { registerShare } from "./share.js";
import { startThemeColor } from "./theme_color.js";
import { startThemeCycle } from "./theme_cycle.js";
import { startThemeSwitch } from "./theme_switch.js";

// htmx reads hx-* attributes off the DOM itself; the global is what its own
// documentation, `hx-on:` handlers and browser-console debugging expect to find.
window.htmx = htmx;

// Merges a boosted page's <head> where hx-ext="head-support" asks for it,
// and nowhere else. See assets/js/head_support.js.
startHeadSupport();

// Attaches on DOMContentLoaded, which still fires since the tag is deferred.
// The inline script in base.html applies the stored theme before first
// paint; this call only wires the [data-*-theme] controls.
themeChange();

// Keeps a theme swap from animating, so the page changes at once. See
// assets/js/theme_switch.js.
startThemeSwitch();

// The light, dark and automatic button. See assets/js/theme_cycle.js.
startThemeCycle();

// Moves each dropdown panel into the top layer so it opens where there is
// room for it. See assets/js/dropdown.js for why this runs here rather
// than being written into the template.
startDropdowns();

// Sets the fades of a sideways-scrolling row where CSS cannot. See assets/js/scroller.js.
startScrollers();

// Keeps the browser toolbar the colour of the header in the applied theme.
startThemeColor();

// Deferred, so the header is already parsed. See header_height.js.
startHeaderHeight();

// Keeps the icon rail's tooltips and fly-outs beside their item. See rail.js.
startRail();

// Opens and closes the sidebar groups that link to a page of their own.
startNavBranches();

// The Configure panel of a playground view: open and close, copy, and the full load
// when a setting needs a script the page lacks. See assets/js/playground.js.
startPlayground();

// Opens the site search from the keyboard and moves through its results. See
// assets/js/search.js.
startSearch();

// theme-change can't notice controls added after it runs, and a boosted
// navigation swaps the body for identical markup with no listeners: the
// toggle renders but stops responding.
//
// Rebinding is safe only when *every* bound control went with the swap —
// a surviving one would get a second listener, and two clicks per click
// un-toggles the theme. A body-targeted swap is exactly that case.
//
// Dropdowns are rebound on the same terms: a narrower swap would leave
// already-upgraded panels for a second listener set to attach to.
document.addEventListener("htmx:afterSettle", (event) => {
  if (event.detail?.target === document.body) {
    themeChange(false);
    startDropdowns();
    startHeaderHeight();
  }
});

// Plugins must register before start(). Only persist is bundled — the CDN
// tags this replaces also loaded @alpinejs/sort, unused in the package and
// a quarter of the built output; a project wanting x-sort adds it itself.
Alpine.plugin(persist);

// The side panel's drawer and its button. See assets/js/page_side.js.
registerPageSide(Alpine);

// A tall sticky panel moving with the page. See assets/js/page_side_column.js.
registerPageSideColumn(Alpine);

// The install page's device detection and install button. See assets/js/install.js.
registerInstallPage(Alpine);

// The sheet and its trigger. See assets/js/sheet.js.
registerSheet(Alpine);

// The formset's add and remove controls. See assets/js/formset.js.
registerFormset(Alpine);

// The share sheet's Copy link row. See assets/js/share.js.
registerShare(Alpine);

// The reorderable list's drag and move buttons. See assets/js/reorder.js.
registerReorder(Alpine);

// A list row's actions: the buttons under it and its menu (row_actions.js).
registerRowActions(Alpine);

// The breadcrumb trail that folds to fit its box (breadcrumbs.js).
registerBreadcrumbs(Alpine);

// The nav picker's search over links a server finds (nav_picker.js).
registerNavPicker(Alpine);

// Any x-data in a consuming project's own templates reaches for the global.
window.Alpine = Alpine;

Alpine.start();
