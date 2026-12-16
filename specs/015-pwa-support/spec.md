# FS-015: PWA support

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G6 (No front-end build tooling required to use the package), G14 (Every asset the shipped components and shell need is shipped and versioned with the package, never fetched from a third party at page load. The icon set is the exception: it stays replaceable, so a project chooses where it comes from)

A project built on django-mvp can be installed from the browser as an app, with its own window and an icon on the home screen or desktop. One setting, `MVP_CONFIG["pwa"] = {"theme_color": "..."}`, turns it on. The package's URLconf, `mvp.urls`, then serves a web app manifest, a service worker and a page telling a visitor how to install the site, and every shell page links the manifest and registers the worker. A management command renders the four app images from the project's brand mark. With the setting off, nothing changes: the routes do not exist and pages carry no install tags.

The packaged worker does not make the site work offline. It has no `fetch` listener, so every request goes to the network as it would without a worker.

## User stories

### US-1 — A developer makes their site installable — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer sets `MVP_CONFIG["pwa"]` to a dict with a `theme_color`, includes `mvp.urls` at the site root (most projects already do, for the Account Center), runs `python manage.py mvp_pwa_icons` to render the app images from `brand/icon.svg`, and links to the install page wherever suits the project. `MVP_CONFIG["site_name"]` and `MVP_CONFIG["short_name"]` set the installed app's name and the label under its icon.

**Acceptance scenarios**

1. **Given** `MVP_CONFIG["pwa"] = {"theme_color": "#f8f6f2"}` and `mvp.urls` included, **When** a shell page renders, **Then** its head links `/manifest.webmanifest`, carries `<meta name="theme-color" content="#f8f6f2">`, an `apple-touch-icon` link and the app title tag, and registers `/sw.js` with the site root as its scope.
2. **Given** the same settings, **When** `/manifest.webmanifest` is requested, **Then** it returns `application/manifest+json` with the name, the short name, `start_url` and `scope` set to the script prefix, `display: "standalone"`, `theme_color` and `background_color` set to the configured colour, and three icons (192, 512, 512 maskable).
3. **Given** `MVP_CONFIG["pwa"]` falsy, **When** a page renders, **Then** it carries no install tags, and reversing `mvp-pwa-manifest`, `mvp-pwa-service-worker` or `mvp-pwa-install` raises `NoReverseMatch`.
4. **Given** the setting on but `mvp.urls` not included, **When** a page renders, **Then** it still renders, without the manifest link or the registration script.
5. **Given** `resvg-py` installed and `MVP_CONFIG["pwa"]` set, **When** the developer runs `mvp_pwa_icons`, **Then** it writes `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` and `apple-touch-icon.png` to `<first unprefixed STATICFILES_DIRS entry>/brand/pwa/`, or to `--output-dir`.
6. **Given** `resvg-py` is not installed, or `MVP_CONFIG["pwa"]` is not set, or no unprefixed `STATICFILES_DIRS` entry exists and `--output-dir` is not given, **When** the command runs, **Then** it stops with an error naming the problem.
7. **Given** a project served under a script prefix such as `/app/`, **When** the manifest and worker are served, **Then** `start_url`, `scope` and the worker's `Service-Worker-Allowed` header are `/app/`.

### US-2 — A user installs the site as an app — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

A visitor opens the install page at `/install/`. It shows the steps for the device and browser they are on, and in Chrome and Edge an Install button that opens the browser's own install dialog. Once the site is installed, it opens in its own window, and the toolbar's colour follows the theme they are using.

**Acceptance scenarios**

1. **Given** the setting on, **When** a visitor opens `/install/`, **Then** the page's title reads "Install" followed by the app's short name, and the page lists the steps for iPhone and iPad, Android, Chrome and Edge on a computer, and Safari on a Mac, with a note that Firefox on a computer cannot install apps.
2. **Given** the bundled script runs, **When** the page loads, **Then** an "On this device" card shows the steps for the current device and browser. On a phone, that phone's section is left out of "Other devices".
3. **Given** Chrome or Edge offering to install the site, **When** the page loads, **Then** the card shows the app's icon, name and host with an Install button that opens the browser's install dialog. If the visitor dismisses it, the card falls back to the written steps.
4. **Given** the app is installed while the page is open, **When** installation completes, **Then** the card is replaced by a line saying so. **Given** the page is opened inside the installed app, **Then** it shows only a line saying the visitor is using it now.
5. **Given** the bundled script does not run, **When** the page loads, **Then** it shows the steps for every platform.
6. **Given** any page other than the install page, **When** the browser offers installation, **Then** the package does not hold the offer back.
7. **Given** the bundled script runs, **When** the page loads or the visitor changes theme, **Then** the `theme-color` tag is set to the computed background colour of the application header, or of the page behind it when the header has none.

## Behaviour

### Settings

| Key | Default | Meaning |
|---|---|---|
| `MVP_CONFIG["pwa"]` | `False` | Falsy: off. A dict with `theme_color`: on. Any other truthy value fails when the manifest is built, because the views read `MVP_CONFIG["pwa"]["theme_color"]`. |
| `MVP_CONFIG["pwa"]["theme_color"]` | — | Required when on. The manifest's theme and background colours, the `theme-color` tag as served, and the background of the padded images. |
| `MVP_CONFIG["site_name"]` | `None` | The app's name. When `None`, the current `Site`'s name, or the request's host when no `Site` matches, its name is empty or `django.contrib.sites` is not installed (`mvp.utils.site_name`). |
| `MVP_CONFIG["short_name"]` | `None` | The label under the icon and the install page's name for the app. When `None`, the name. |

`display` is always `standalone`, and `start_url` and `scope` are always the script prefix.

### URLs (in `mvp.urls`, only while `MVP_CONFIG["pwa"]` is truthy)

| Address | Name | View |
|---|---|---|
| `manifest.webmanifest` | `mvp-pwa-manifest` | `mvp.pwa.views.manifest` |
| `sw.js` | `mvp-pwa-service-worker` | `mvp.pwa.views.service_worker`: renders `mvp/pwa/sw.js` and sends `Service-Worker-Allowed: <script prefix>` |
| `install/` | `mvp-pwa-install` | `mvp.pwa.views.InstallView` (an `MVPTemplateView`) |

The package adds no menu entry for the install page. A project links to it, for example with a `MenuItem(view_name="mvp-pwa-install", ...)`, which the menu drops while the name does not reverse. The packaged icon set defines an `install` icon.

### Templates

| Template | Role |
|---|---|
| `mvp/pwa/head.html` | Included by `mvp/base.html` while `mvp_config.pwa` is truthy. Uses `{% url ... as %}`, so a missing route leaves out its tag rather than raising. |
| `mvp/pwa/sw.js` | The worker: `install` and `activate` listeners only. No `fetch` listener and no cache. |
| `mvp/pwa/install.html` | The install page. |
| `mvp/pwa/install/ios.html`, `android.html`, `chromium.html`, `safari.html`, `firefox.html` | Each platform's steps, replaceable one at a time. |

A project replaces any of these by shipping a template at the same path. A replacement head must register the worker with the scope it wants the worker to control.

### Images

Four files are looked up through the static files finders, under `brand/pwa/`:

| File | Size | Use |
|---|---|---|
| `icon-192.png` | 192 px | Manifest icon. The mark fills the square on a transparent background. |
| `icon-512.png` | 512 px | Manifest icon, the same way. |
| `icon-maskable-512.png` | 512 px | Manifest maskable icon. The mark is in the central 80% on an opaque `theme_color` background. |
| `apple-touch-icon.png` | 180 px | The head's `apple-touch-icon`, drawn like the maskable icon. |

`mvp_pwa_icons` reads `brand/icon.svg` through the static files finders, whatever icon resolver is configured, and never uses `brand/icon_dark.svg`. It says so when the file it found is the package's own mark. A mark that is not square is centred, never stretched. Existing images are overwritten. The command asks nothing, so it runs in a build pipeline, and it must run before `collectstatic`: a manifest static files storage raises when the head names an image that is not in the manifest.

### Toolbar colour

`assets/js/theme_color.js`, in the bundled script, sets the `theme-color` tag to the application header's computed background, and sets it again on every theme change. It falls back to the page's background when the header has none or the page has no header. The manifest and the launch screen keep `theme_color`, and so does the tag where the script does not run.

### Python helpers

- `mvp.utils.reverse_or_none(name)` returns `None` instead of raising for an unregistered name.
- `mvp.utils.site_name(request)` returns the current site's name, or the request's host.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The colour comes from configuration only.** The server never reads a theme's CSS, and a colour derived from the package's copy of a theme is wrong once a project recolours it. In the browser, the script follows the header's actual colour.
- **The head is plain template code**, using `{% url ... as %}`, `{% firstof %}` and `{% static %}`, so a missing route leaves out a tag instead of taking every page down.
- **The installable-app routes are part of `mvp.urls`**, which every project already includes. The worker sends `Service-Worker-Allowed`, so it controls the whole site from wherever it is served.
- **The routes exist only while the feature is on**, the same way the sign-in pages exist only without django-mvp-accounts (FS-013).
- **The packaged worker has no `fetch` listener**, so every response comes from the network and nothing one visitor fetched is ever shown to another. Chromium's install criteria no longer require one.
- **`resvg-py` is optional.** Only the image command needs it, so the package does not depend on it and the command names it when it is missing.

## Out of scope

- Offline support, caching and push notifications.
- A menu entry or a prompt for the install page.
- Deriving `theme_color` from a theme.

## Code

- `mvp/pwa/views.py` (`manifest`, `service_worker`, `InstallView`)
- `mvp/urls.py`
- `mvp/templates/mvp/pwa/` (`head.html`, `sw.js`, `install.html`, `install/`)
- `mvp/management/commands/mvp_pwa_icons.py`
- `assets/js/install.js`, `assets/js/theme_color.js`
- `mvp/config.py` (`pwa`, `site_name`, `short_name`)
- Docs: `docs/installable-app.md`
