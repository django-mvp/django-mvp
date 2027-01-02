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
import { startCsrf } from "./csrf.js";
import { startDialogControls } from "./dialog.js";
import { upgradeDropdowns } from "./dropdown.js";
import { startHeadSupport } from "./head_support.js";
import { registerFormset } from "./formset.js";
import { registerInstallPage } from "./install.js";
import { startListView } from "./list_view.js";
import { startMainFocus } from "./main_focus.js";
import { startNavBranches } from "./nav_branch.js";
import { registerNavPicker } from "./nav_picker.js";
import { onContent, onPage, startPage } from "./page.js";
import { registerPageSide } from "./page_side.js";
import { registerPageSideColumn } from "./page_side_column.js";
import { restorePlayground, startPlayground } from "./playground.js";
import { startRail } from "./rail.js";
import { registerReorder } from "./reorder.js";
import { registerRowActions } from "./row_actions.js";
import { markScrollers, startScrollers } from "./scroller.js";
import { showModifier, startSearch } from "./search.js";
import { registerSheet } from "./sheet.js";
import { registerShare } from "./share.js";
import { startThemeColor } from "./theme_color.js";
import { startThemeCycle } from "./theme_cycle.js";
import { startThemeSwitch } from "./theme_switch.js";

// htmx reads hx-* attributes off the DOM itself; the global is what its own
// documentation, `hx-on:` handlers and browser-console debugging expect to find.
window.htmx = htmx;

// A boosted navigation swaps the body for new markup. What binds to the page's own
// elements starts through onPage (on load and after every body swap), and what
// upgrades elements in place through onContent (for every piece of new content, a
// list's toolbar after a filter included). A listener on the document binds once,
// below, and looks its element up when the event fires. See assets/js/page.js and
// docs/adr/0035.

// Sends the CSRF token with every htmx request that changes something. See
// assets/js/csrf.js.
startCsrf();

// Merges a boosted page's <head> where hx-ext="head-support" asks for it,
// and nowhere else. See assets/js/head_support.js.
startHeadSupport();

// Wires the [data-*-theme] controls. The inline script in base.html applies the
// stored theme before first paint. theme-change can't notice controls added after
// it runs, and rebinding is safe only when every bound control went with the swap:
// a surviving one would get a second listener, and two clicks per click un-toggles
// the theme. That is exactly what a body swap is.
onPage(() => themeChange(false));

// Keeps a theme swap from animating, so the page changes at once. See
// assets/js/theme_switch.js.
startThemeSwitch();

// The light, dark and automatic button. See assets/js/theme_cycle.js.
startThemeCycle();

// Moves each dropdown panel into the top layer so it opens where there is
// room for it. See assets/js/dropdown.js for why this runs here rather
// than being written into the template.
onContent(upgradeDropdowns);

// Sets the fades of a sideways-scrolling row where CSS cannot. See assets/js/scroller.js.
startScrollers();
onContent(markScrollers);

// Keeps the browser toolbar the colour of the header in the applied theme.
startThemeColor();

// Keeps the icon rail's tooltips and fly-outs beside their item. See rail.js.
startRail();

// Opens and closes the sidebar groups that link to a page of their own.
startNavBranches();

// The Configure panel of a playground view: open and close, copy, and the full load
// when a setting needs a script the page lacks. See assets/js/playground.js.
startPlayground();
onPage(restorePlayground);

// Opens the site search from the keyboard and moves through its results. See
// assets/js/search.js.
startSearch();
onPage(showModifier);

// The list page's filter form: the address it builds and when it submits. See
// assets/js/list_view.js.
startListView();

// Buttons that open and close a dialog, and the compact pager's page select, without
// inline handlers a Content-Security-Policy would block. See assets/js/dialog.js.
startDialogControls();

// Moves focus to the new page's main landmark after a boosted navigation. See
// assets/js/main_focus.js.
startMainFocus();

startPage();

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
