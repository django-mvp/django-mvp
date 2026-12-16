# FS-015 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/031-installable-app/decisions.md

Rationale too long to carry inline in `spec.md`, plus every ambiguity resolved without
escalation. Every question raised while specifying was answered in the spec's own
Clarifications section and integrated into the requirement it affects, so this file starts
empty. Planning adds to it.

## D1 — Pages keep rendering when the addresses can't be found

**Ambiguous because** the head needs the manifest and worker URLs, and a reverse that fails
raises. Turning the feature on in a project that doesn't mount `mvp.urls` would then break every
page.

**Chosen**: the head uses `{% url … as … %}`, which yields nothing instead of raising, and omits
the manifest link and the registration script. Nothing warns about it.

**Why**: a raising reverse would take a live site down over a missing line of URL
configuration. A startup check was built for this and removed at the walkthrough as noise.

**ADR:** none — a local failure mode of this feature, recorded in its docs and tests.

## D2 — The theme colour comes from configuration only

**Chosen**: `MVP_CONFIG["pwa"]["theme_color"]`. No colour is derived from any theme. See
research R4.

**Why**: the server never reads a theme's CSS. The package's own copy of a shipped theme is
wrong as soon as a project recolours it, so a derived colour is right only for projects that
never touched their theme. A stated colour is always right. Decided with the maintainer at the
walkthrough.

**ADR:** none — local to this feature.

## D3 — The head template is plain template code

**Chosen**: no custom template tag. The URLs, the name, the colour and the icon are all
expressible with `{% url … as %}`, `{% firstof %}`, `mvp_config` and `{% static %}`. See
research R8.

**Why**: once the colour stopped being derived, nothing in the head needed Python. A tag would
be one more public name to document and keep.

**ADR:** none — local to this feature.

## D6 — The installable-app addresses are part of `mvp.urls`

**Chosen**: `manifest.webmanifest` and `sw.js` are registered in `mvp/urls.py`, and the worker
sends `Service-Worker-Allowed` so it controls the whole site from under that prefix. See research
R2.

**Why**: every project already mounts `mvp.urls` for the Account Center. A second include that
had to sit at the site root was setup a project could get wrong, and the header is the web
platform's own mechanism for exactly this case. Decided with the maintainer at the walkthrough.

**ADR:** none — local to this feature.

## D4 — The packaged worker has no fetch listener

**Chosen**: install and activate listeners only. See research R9.

**Why**: with no fetch listener, the browser sends every request to the network untouched, which
is what FR-009 asks for. Chromium's install criteria no longer require a fetch handler. This
could not be checked against a live browser while planning.

**Revisit if**: a supported browser declines to offer installation because there is no fetch
handler. Then add a listener that returns without calling `respondWith`. That still leaves every
response to the network, so FR-009 holds.

**ADR:** none — the worker is a template a project can override, and this choice is expected to
change when offline support arrives.

## D5 — `resvg_py` is listed under DEP004, not DEP001

**Decision**: the deptry allowance for `resvg_py` sits in `DEP004`, with its reason beside the
existing entries. `DEP001` does not list it.

**Why**: the package is installed (test group), so deptry does not call it missing (DEP001). It
reports the lazy import inside the packaged command as a development dependency imported from
package code (DEP004), the same case as `markdown_it`. The brief named DEP001; that entry made
`poetry run deptry .` fail with DEP004, so the entry went where the rule fires.

**Revisit if**: `resvg-py` becomes a declared optional extra, which would drop the need for an
allowance.

**ADR:** none — local to this feature.

## D7 — The routes exist only while the feature is on

**Chosen**: `mvp/urls.py` adds `manifest.webmanifest` and `sw.js` only when `MVP_CONFIG["pwa"]`
is set, the same way it adds the sign-in pages only when allauth is absent. The setting is a
colour or nothing, and it is read directly, with no wrapper.

**Why**: a project that hasn't turned the feature on should not serve its files. Decided with the
maintainer at the walkthrough.

**ADR:** none — local to this feature.

## Where the code differs

- **Research R2 and D6, where the files are served from.** R2 describes the manifest and the worker served under the Account Center's prefix, with a worker at `/account/sw.js`, and D6 gives the reason as every project already mounting `mvp.urls` for the Account Center. On `main`, a project includes `mvp.urls` at the site root (`path("", include("mvp.urls"))`), and `mvp/urls.py` serves `manifest.webmanifest` and `sw.js` at `/manifest.webmanifest` and `/sw.js`. The Account Center's pages keep their `account/` addresses because each route in `mvp/urls.py` now chooses its own. `service_worker()` in `mvp/pwa/views.py` still sends `Service-Worker-Allowed: <script prefix>`, so the worker covers the whole site if a project includes the URLconf somewhere other than the root. The change came with #398 and is recorded in `docs/adr/0027-the-package-urlconf-is-mounted-at-the-site-root.md`.
- **Research R4 and D2, no colour derived from a theme.** The colour the server writes still comes only from `MVP_CONFIG["pwa"]["theme_color"]`: `manifest()` in `mvp/pwa/views.py` uses it for the manifest's theme and background colours, `mvp/pwa/head.html` writes it into the `theme-color` tag as the page is served, and `mvp_pwa_icons` uses it for the padded images. In the browser, though, the bundled script `assets/js/theme_color.js` (started from `assets/js/index.js` as `startThemeColor`) then sets the `theme-color` tag to the colour the application header is drawn in under the applied theme, and sets it again whenever the theme changes. A header with no background of its own gives the colour behind it, and a page with no header gives the page colour. This was added in #525 (issue #516) so that the browser toolbar follows the applied theme, including a project's own theme, with no setting.
- **Research R5, the opaque background falls back to white.** `handle()` in `mvp/management/commands/mvp_pwa_icons.py` raises `CommandError` when `MVP_CONFIG["pwa"]` is not set, asking for a `theme_color`, and paints the opaque backgrounds with `MVP_CONFIG["pwa"]["theme_color"]`. There is no white fallback.
- **Research R5, `resvg-py` in the test group.** `resvg-py` is listed in the `dev` dependency group in `pyproject.toml`. The comment beside its `DEP004` entry still says it is installed only in the test group.
- **Research R8 and D7, two routes.** While `MVP_CONFIG["pwa"]` is set, `mvp/urls.py` now adds a third route, `install/` (`InstallView` in `mvp/pwa/views.py`, URL name `mvp-pwa-install`), a page that tells a visitor how to install the site. It is absent with the setting off, like the other two. It was added after this research, in commit 35914efe ("Sketch the install page"), which gives no reasoning.
