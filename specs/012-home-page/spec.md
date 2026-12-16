# FS-012: Home page

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds)

The home page is one URL that serves two pages: a landing page for a visitor who is not signed in
and a dashboard for a signed-in user. `MVPHomeView` picks between them on each request from the
user's authentication state, with no redirect and no change of URL, and both are drawn inside the
application shell. A developer points the site's root URL at it and supplies the two templates. A
user of the site sees the landing page before signing in and their dashboard after, at the same
address.

`MVPHomeView` is an `MVPTemplateView`, so the page title, breadcrumbs, width and the rest of the
page layout are as described in FS-003.

## User stories

### US-1 — A developer gives the site a home page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The developer maps the root URL to `MVPHomeView`, or a subclass naming their own landing and
dashboard templates, and fills each page's context through its own hook.

**Acceptance scenarios**

1. **Given** `path("", MVPHomeView.as_view(), name="home")` and no subclass, **When** the page is
   requested, **Then** a visitor gets the packaged landing template and a signed-in user the
   packaged dashboard, which greets them by full name (or username) with "Welcome, …".
2. **Given** a subclass setting `landing_template_name = "myapp/landing.html"` and
   `dashboard_template_name = "myapp/dashboard.html"`, **When** each kind of user requests the
   page, **Then** each gets the matching template.
3. **Given** `get_dashboard_context()` overridden to add `recent` orders and return the context,
   **When** a signed-in user loads the page, **Then** `recent` is in the dashboard's context and
   not in a visitor's.
4. **Given** `dashboard_template_name = None`, **When** a signed-in user requests the page,
   **Then** `ImproperlyConfigured` asks for `dashboard_template_name`; a visitor still gets the
   landing page.
5. **Given** `landing_template_name = None`, **When** anyone requests the page, **Then**
   `ImproperlyConfigured` asks for `landing_template_name`.

### US-2 — A user opens the site's home page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/837

The user opens the site's address. Before signing in they see what the site is; once signed in,
the same address shows their dashboard.

**Acceptance scenarios**

1. **Given** a visitor who is not signed in, **When** they open the home URL, **Then** they get
   the landing page with status 200 and no redirect to sign in.
2. **Given** a signed-in user, **When** they open the home URL, **Then** they get the dashboard
   at the same URL with status 200 and no redirect.
3. **Given** a user whose session has ended, **When** they open the home URL, **Then** they get
   the landing page.
4. **Given** either page, **When** it is drawn, **Then** it sits inside the shell with the
   sidebar and header, and the browser tab names the page "Home".

## Behaviour

### `MVPHomeView` (`mvp.views`)

Bases: `MVPTemplateView` (`PageMixin`, `django.views.generic.TemplateView`).

| Attribute / method | Default | Notes |
| --- | --- | --- |
| `page_title` | `_("Home")` | |
| `landing_template_name` | `"mvp/landing.html"` | Used when `request.user.is_authenticated` is false. `None` raises `ImproperlyConfigured` on every request. |
| `dashboard_template_name` | `"mvp/dashboard.html"` | Used for a signed-in user. `None` raises `ImproperlyConfigured` for a signed-in user. |
| `get_template_names()` | | Returns exactly one of the two names; `template_name` is not consulted. |
| `get_landing_context(context)` | returns `context` | Hook for a visitor's page. Must return the context. |
| `get_dashboard_context(context)` | returns `context` | Hook for a signed-in user's page. Must return the context. |

It handles GET (and Django's HEAD and OPTIONS); other methods get 405. It requires no sign-in.
Under `settings.DEBUG` the context also carries `placeholder_source` from `MVPTemplateView`.

### Packaged templates

| Template | Extends | Content |
| --- | --- | --- |
| `mvp/dashboard.html` | `page_view.html` | `page.content`: a "Welcome, {full name or username}" heading and the line "Add your dashboard widgets here." |
| `mvp/landing.html` | `page_view.html` | Replaces `content` with a page holding an empty `page.hero` block, a centred `page.content-wrapper` / `page.content`, and a bottom toolbar with an empty `page.footer` block. |

A project's own templates usually extend these, or `page_view.html` directly.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **One URL, chosen per request, never a redirect.** The address a user bookmarks or shares is the
  same before and after signing in.
- **Both templates are required.** Setting either to `None` raises instead of silently showing
  one half of the site to the wrong kind of user.

## Out of scope

- Dashboard widgets or data: the dashboard is a template the project fills.
- Requiring sign-in: a project that wants that uses `LoginRequiredMixin` or a plain view.

## Code

- `mvp/views/extra.py` (`MVPHomeView`)
- `mvp/templates/mvp/dashboard.html`, `mvp/templates/mvp/landing.html`
- Tests: `tests/test_views/test_base.py` (`TestMVPHomeView`)
- Docs: `docs/views.md` ("Page basics")
