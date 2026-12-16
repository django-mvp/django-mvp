# FS-022: Error pages

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G5 (A polished, modern look and feel out of the box), G7 (Customization that never dead-ends, from view configuration through component override to a project's own CSS)

django-mvp ships styled pages for the four errors Django lets a project handle: 400, 403, 404 and 500. A project wires the four handler views in its root URLconf. Each handler renders an unqualified template (`400.html`, `403.html`, `404.html`, `500.html`), and the packaged copies extend `mvp/error_base.html`. That base replaces the whole shell with a centred entrance layout: the site's logo, the status code as a large faint numeral, a heading, a description and a "Return to site" button. There is no sidebar, navbar or dock. The 500 page adds a support button when `DEFAULT_FROM_EMAIL` is set. A project restyles any page by shipping a template of the same name that extends the same base.

## User stories

### US-1 — A developer gives their project styled error pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer sets `handler400`, `handler403`, `handler404` and `handler500` in the module named by `ROOT_URLCONF`, pointing at `mvp.views.bad_request`, `permission_denied`, `not_found` and `server_error`. To change a page, they put a template of the same name in an app listed above `mvp`, extend `mvp/error_base.html` and fill its blocks.

**Acceptance scenarios**

1. **Given** the four handlers set in the root URLconf and `DEBUG = False`, **When** a request raises `SuspiciousOperation`, `PermissionDenied` or `Http404`, or an unhandled exception, **Then** the response has status 400, 403, 404 or 500 and renders the matching packaged template.
2. **Given** the handlers set in an included app's `urls.py` instead of the root URLconf, **When** an error occurs, **Then** Django ignores them.
3. **Given** a project template `404.html` extending `mvp/error_base.html` with its own `heading` and `description`, **When** a 404 is rendered, **Then** the project's text replaces the packaged text inside the same layout.
4. **Given** a page that fills `actions` with `{{ block.super }}` and a button of its own, **When** it renders, **Then** both the "Return to site" button and the new button are shown.
5. **Given** `DEFAULT_FROM_EMAIL` set to an address, **When** the 500 page renders, **Then** it shows a "Contact support" button linking to `mailto:` that address. **Given** `DEFAULT_FROM_EMAIL = ""`, **Then** no `mailto:` link appears. Django's own default, `webmaster@localhost`, is truthy and shows the button.
6. **Given** `DEBUG = True`, **When** a 404 or 500 occurs, **Then** Django's own debug pages are served. A `PermissionDenied` still renders the styled 403.

### US-2 — A user who meets an error finds their way back — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

A visitor who follows a broken link, is refused, sends a bad request, or hits a server failure sees a calm page in the site's look. It names the error in plain words and offers a button back to the site.

**Acceptance scenarios**

1. **Given** a URL that matches no route, **When** the visitor opens it with `DEBUG = False`, **Then** they see the logo, "404", the heading "Oops! Page not found.", a description and a "Return to site" button to `/`.
2. **Given** a server error, **When** the 500 page renders, **Then** it reads "Something went wrong." and "Please try again, or contact support if the issue persists.", with no traceback or debug detail.
3. **Given** a refused request, **When** the 403 page renders, **Then** it reads "Access Denied." and suggests contacting an administrator. **Given** a bad request, **Then** the 400 page reads "Bad Request." and asks the visitor to check their input.
4. **Given** any error page, **When** it renders, **Then** it has one `h1`, a logo image with alt text, a `<title>` carrying the status code and the site's name but no mounted app's name, and no sidebar.
5. **Given** any error page, **When** it is checked against WCAG 2.1 AA, **Then** it has no critical violations.
6. **Given** a signed-in or anonymous visitor, **When** they use "Return to site", **Then** it takes them to `/`.

## Behaviour

### Handler views (`mvp.views`, also `mvp.views.error`)

| Handler | View | Template | Status | Context |
|---|---|---|---|---|
| `handler400` | `bad_request(request, exception)` | `400.html` | 400 | — |
| `handler403` | `permission_denied(request, exception)` | `403.html` | 403 | — |
| `handler404` | `not_found(request, exception)` | `404.html` | 404 | — |
| `handler500` | `server_error(request)` | `500.html` | 500 | `support_email`: `DEFAULT_FROM_EMAIL` or `None` |

`server_error` makes no database queries itself.

### `mvp/error_base.html`

Extends `mvp/base.html`, fills `app` with `<c-mvp.entrance only>`, and overrides `head.title` so that no mounted app's name is added to the title.

| Block | Default | Notes |
|---|---|---|
| `title` | "Error" | Inside `<title>`, before ` \| <site name>`. Each packaged page sets "<code> — <name>", such as "404 — Page Not Found". |
| `error_code` | empty | The large faint numeral above the heading. Each packaged page sets its code. |
| `heading` | empty | The single `<h1>`. |
| `description` | empty | Muted, centred text under the heading. |
| `actions` | A ghost "Return to site" button with `icon="arrow-left"` to `/` | Use `{{ block.super }}` to keep it. |

The logo is `<c-mvp.brand.logo max-height="md">`. All text is marked for translation.

### Packaged pages

| Template | Heading | Extra |
|---|---|---|
| `400.html` | "Bad Request." | — |
| `403.html` | "Access Denied." | — |
| `404.html` | "Oops! Page not found." | — |
| `500.html` | "Something went wrong." | "Contact support" (`icon="life-preserver"`) when `support_email` is set |

### Demo previews

The demo project, not the package, serves previews at `/errors/400/`, `/errors/403/`, `/errors/404/` and `/errors/500/` (URL names `error-preview-<code>`), with entries in its sidebar. They render each page with status 200.

### Site name and the database

The title's site name is `MVP_CONFIG["site_name"]` or `request.site.name`. Reading the current `Site` can need the database, so a project whose 500 page has to survive a database outage sets `MVP_CONFIG["site_name"]`. An overriding `500.html` must make no queries of its own.

## Decisions

- **Every error page shares one base**, so the four stay consistent and a project restyles them once.
- **An error page replaces the whole shell.** Without a sidebar or navbar, the page depends on as little as possible while the request that failed is broken.
- **A refused or broken request names no app.** `head.title` leaves out the mounted app's segment, so an error page does not reveal what the visitor was trying to reach (FS-014).
- **The support address is Django's `DEFAULT_FROM_EMAIL`**, so there is no new setting. An empty value hides the button.
- **The handlers render unqualified template names**, so overriding a page is the ordinary Django template override.

## Out of scope

- Error tracking, notification and logging.
- Changing Django's debug pages while `DEBUG = True`.
- Error pages for status codes other than 400, 403, 404 and 500.

## Code

- `mvp/views/error.py`
- `mvp/templates/400.html`, `403.html`, `404.html`, `500.html`
- `mvp/templates/mvp/error_base.html`
- `demo/urls.py`, `demo/views.py`, `demo/menus.py` (the previews)
- Docs: `docs/getting-started.md` (Error pages)
