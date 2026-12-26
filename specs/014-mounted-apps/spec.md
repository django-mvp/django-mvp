# FS-014: Mounted apps

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

A mounted app is a package built on django-mvp that runs inside another django-mvp project, the host, without changing its code. The package declares itself once as a subclass of `mvp.mounted.MountedApp`: its name, icon, menu, URLs and landing page. The host mounts an instance with `mount()` in its own `urls.py`, can adjust that instance, and adds its own menu entry for it. While a person is on one of the app's pages, the sidebar draws the app's menu under a "Back to *site name*" link, and the browser tab names the app. Every other page renders as before.

A package can also be the whole site: mounted with `main=True`, its menu becomes the sidebar on every page that belongs to no other mounted app. The Account Center (FS-013) is the package's own mounted app. How a host's entries reach the sidebar menu is described in FS-006.

## User stories

### US-1 — A developer packages an app so other projects can mount it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The package's developer subclasses `MountedApp` in a module of its own, usually `mounted.py`. They set `name`, `icon`, `menu`, `urls` and `landing`, and optionally `description` and `check`. The app's URL module sets `app_name`, and its menu is an ordinary flex-menus `Menu`. The package never writes into `AppMenu` or any other menu of the host.

**Acceptance scenarios**

1. **Given** a subclass of `MountedApp` with its attributes set, **When** a host project imports it, **Then** nothing in the host changes until the host mounts an instance.
2. **Given** a host that creates an instance with a keyword naming a class attribute, such as `LibraryApp(name="Journal")`, **When** the instance is created, **Then** that instance carries the new value and the class keeps its own.
3. **Given** a keyword that names no attribute of the class, or names a method, **When** the instance is created, **Then** a `TypeError` names it.
4. **Given** `check` set to a plain function on the class, **When** the app is asked whether a request may see it, **Then** the function is called with the request alone. **Given** `check = False`, **Then** no one may see it.
5. **Given** a subclass that sets `description`, or a host that passes `description=` to the instance, **When** the instance is created, **Then** it carries that description. **Given** neither, **Then** `description` is empty and the app's menu entry is the same as one with a description.

### US-2 — A developer mounts an app in their project — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The host's developer creates an instance, mounts it with `mount(route, app)` where they would otherwise write `path(route, include(...))`, and adds `app.menu_item()` to their own menus. They can restrict the app to some people through its `check`.

**Acceptance scenarios**

1. **Given** `mount("library/", library)`, **When** the project reverses `library:catalogue`, **Then** it resolves under `library/`. **Given** another route, such as `shelf/library/`, **Then** the landing page reverses under that route instead.
2. **Given** `AppMenu.append(library.menu_item())`, **When** the sidebar renders on any of the app's pages, **Then** the entry, labelled with the app's name and icon and pointing at its landing, is marked current. On the host's own pages it is not current.
3. **Given** an app whose check refuses a request, **When** an anonymous visitor opens one of its pages, **Then** they are redirected to `LOGIN_URL` with `next` set. **When** a signed-in person the check excludes opens it, **Then** the response is a 403 rendered by the project's `403.html`. It is never a 404.
4. **Given** an app whose check refuses a request, **When** any menu holding its `menu_item()` renders for that request, **Then** the entry is absent.
5. **Given** an app mounted inside another mounted app's URLs, **When** the system checks run, **Then** `mvp.E001` names both apps. With checks off, `ImproperlyConfigured` is raised with the same message the first time the set of mounts is read.
6. **Given** an app's URL module that is also included the ordinary way elsewhere in the URLconf, **When** the system checks run, **Then** `mvp.W007` warns once for each such include, naming the app, the module and both routes.
6. **Given** a host template that reads `{{ mounted_app.name }}`, **When** it renders on one of the app's pages, **Then** it gets the app's name. Outside an app, `mounted_app` is false.

### US-3 — A developer runs a package as a site of its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

A project mounts one app at the root with `main=True`. That app's menu becomes the sidebar wherever no other mounted app claims the page, and the project adds its own entries to that menu instead of to `AppMenu`.

**Acceptance scenarios**

1. **Given** `mount("", library, main=True)`, **When** any page that belongs to no other mounted app renders, **Then** the sidebar draws the main app's menu with no back link, and the page title does not gain the app's name.
2. **Given** a main app and the Account Center, **When** a person opens `/account/`, **Then** the sidebar draws the Account Center's menu under a back link.
3. **Given** two apps mounted with `main=True`, **When** the system checks run, **Then** `mvp.E001` names both.
4. **Given** a main app whose check refuses the request, **When** a page renders, **Then** `AppMenu` is drawn in its place.

### US-4 — A user moves around inside a mounted app — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

A person who opens a page of a mounted app sees the app's own menu in the sidebar, a link back to the site above it, and the app's name in the browser tab. Leaving through the back link returns them to the host's home page and its sidebar.

**Acceptance scenarios**

1. **Given** a page served through an app's mount, **When** it renders, **Then** the sidebar draws the app's menu and nothing from `AppMenu`, under a back link reading "Back to *site name*" that goes to the sidebar brand link's address.
2. **Given** a project with no site name available, **When** the back link renders, **Then** it reads "Back". **Given** the collapsed icon rail, **Then** the link shows its icon and keeps its label as its accessible name.
3. **Given** a page titled "Detail" in the app "Library" on the site "Example", **When** it renders, **Then** the title reads `Detail | Library | Example`. A page with no title of its own reads ` | Library | Example`.
4. **Given** an app whose menu shows nothing to the current person, **When** the sidebar renders, **Then** it shows only the back link.
5. **Given** a 404 or a refused request inside an app, **When** the error page renders, **Then** no app is named in its title and its sidebar is not the app's.
6. **Given** a host page linked from no mounted app's menu, **When** it renders, **Then** it renders exactly as it did without mounted apps.

## Behaviour

### `MountedApp` attributes

| Attribute | Default | Meaning |
|---|---|---|
| `name` | — | What people call the app. Shown in the page title and on the host's menu entry. A lazy translation. |
| `icon` | — | Icon name for the host's menu entry. |
| `description` | `""` | One short sentence saying what the app is for, for anything that lists or describes mounted apps. A lazy translation. Nothing in the package shows it. |
| `menu` | `None` | The app's flex-menus `Menu`, drawn in the sidebar on its pages. An app with no menu claims no pages and its own pages draw `AppMenu`. |
| `urls` | — | A dotted module path or a list of patterns: exactly what `include()` takes. |
| `landing` | — | URL name of the app's first page. The host's entry points here. |
| `check` | `True` | `True`, `False`, or a callable taking the request. |

An instance accepts any of these, or an attribute a subclass adds, as a keyword argument. Anything else raises `TypeError`.

### Methods and functions

- `mount(route, app, main=False)` returns a `MountedAppResolver`, a `URLResolver` that wraps each view it resolves so that the matched view carries the app and runs the app's check before the view. This works for synchronous and asynchronous views. In an asynchronous view the check runs on the event loop, so it must not query the database.
- `app.menu_item(name=None, **extra_context)` returns a `MenuItem` pointing at `landing`, with `label` = `name` and `icon` = `icon` (both replaceable through `extra_context`). Its `name` defaults to the landing name with `:` replaced by `-`. It is current on every page of the app and is drawn only for requests the app permits. Each menu needs its own call. A project's own dock may link to the app's pages, but the package adds nothing to a dock.
- `app.has_permission(request)` returns `bool(check(request))` when `check` is callable, otherwise `bool(check)`. Override it for a rule a function of the request cannot express.
- `app.refusal(request)` returns a sign-in redirect for an anonymous request, raises `PermissionDenied` for a signed-in one, and returns `None` when the check admits the request.
- `MountedApp.for_request(request)` returns the app the request belongs to, or `None`. A request the app refuses belongs to no app.
- `MountedApp.shell(request)` returns the `MountedShell` (app to name, menu to draw) that the context processor exposes.

### Which app a page belongs to

1. The app whose mount served the request, decided from the matched URL patterns, never by comparing the path with a prefix. Language prefixes, script prefixes and a mount at `""` do not confuse it.
2. Otherwise, the first mounted app, in URLconf order, whose menu marks the page current, if that app admits the request. This is how a page an installed app adds to another app's menu, from its own URLs, joins that app. Such a page is not guarded by the app's check and must protect itself.
3. Otherwise, the main app if there is one and it admits the request. Its pages and the pages it covers draw its menu with no back link and no app name.
4. Otherwise, no app: the sidebar draws `AppMenu` (FS-006).

The set of mounts is read by walking the resolved URLconf and is cached on its resolver, so it follows `ROOT_URLCONF` changes and per-request URLconfs. `mount()` writes no global state.

### Template context

`mvp.context_processors.mvp_config` adds two lazy values:

| Name | Value |
|---|---|
| `mounted_app` | The app to name in the title: false outside an app and for the main app. |
| `mounted_menu` | The menu the sidebar draws: false when the page belongs to no app. |

Cotton runs the processor again for each component, so the values reach the sidebar under context isolation. A page that passes `menu=` to `<c-app.sidebar>` itself keeps that menu with no back link, even inside an app.

### Refused shapes

| Shape | Result |
|---|---|
| An app mounted inside another mounted app's URLs | `mvp.E001` (checks), or `ImproperlyConfigured` |
| Two apps mounted with `main=True` | `mvp.E001`, or `ImproperlyConfigured` |
| One app mounted twice | Unsupported, not detected. Which mount a page belongs to is undefined. |
| An app's URL module also included the ordinary way, with `include()` | `mvp.W007` (checks), a warning for each such include. The app's check guards only the mounted route. |

`main` is an argument of `mount()` only, so an app the project has not mounted cannot be its main app.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The host mounts an app in its own `urls.py`, not through a setting.** A setting would put the mount path in two places and move the prefix, pattern order and namespace out of the URLconf, where a Django developer looks for them.
- **A page belongs to an app because of the patterns that served it.** A prefix comparison breaks on language prefixes and sub-path deployments, and cannot tell nested prefixes apart (docs/adr/0028-a-mounted-app-is-known-by-the-view-its-mount-resolved.md).
- **The back link and the title use the site name** that the page title already ends with, so the link never reads "Back to" with nothing after it.
- **A refused request is answered the way Django's access mixins answer it**: sign-in for an anonymous visitor, 403 for a signed-in person. A person who could gain access by signing in is told how.
- **The package declares a class and the host mounts an instance.** The host can rename or re-icon the app without subclassing, and the package never touches the host's menus, so it is safe to install anywhere.
- **The main app is a flag on its mount line**, and with a main app `AppMenu` is not drawn: the project adds its entries to the main app's menu instead.
- **If two apps' menus both link one page, the first mount wins**, so the result never depends on import order.
- **The Account Center carries no check**: its landing page requires sign-in itself, and pages other apps add to it decide their own access (FS-013).

## Out of scope

- Mounting one app more than once.
- Rewriting the host's `AppMenu` from a package.
- Any change to the mobile dock on an app's pages.

## Code

- `mvp/mounted.py` (`MountedApp`, `MountedAppResolver`, `MountedShell`, `mount`, `check_mounted_apps`)
- `mvp/context_processors.py` (`mounted_app`, `mounted_menu`)
- `mvp/views/account.py` (`AccountCenterApp`)
- `mvp/templates/cotton/app/sidebar/` (the swap and the back link)
- `demo/library/` (the demo's mounted app)
- Docs: `docs/mounted-apps.md`
