# FS-021: Branded email

**Serves**: G5 (A polished, modern look and feel out of the box), G8 (Theming and branding without forking templates), G10 (A consistent UI around the third-party packages projects already rely on, without extending or replacing them)

django-mvp gives an HTML email the look of the site it comes from. It ships a base template, `mvp/email/base.html`, five components to write a message with (`c-mvp.email.text`, `button`, `note`, `divider` and `code`), and the `mvp_email` template tags for absolute addresses, the site's name, the brand and inlined styles. The email's colours are read from the project's own light and dark themes, and its logo is a PNG of the project's brand logo. Styles are written onto the markup while the template renders, so the email holds in Gmail, Outlook and Apple Mail.

django-mvp never sends email. Whatever sends a project's email keeps its own subject, plain-text part and language. A third-party package's HTML email gets the same look when the project overrides that package's HTML template.

## User stories

### US-1 — A developer writes an email in the site's look — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer makes an email template extend `mvp/email/base.html` and writes the message in its `body` block with plain `h1`, `h2`, `p`, `ul`, `li` and `a`, or the email components. They give links absolute addresses with `{% email_url %}`. To restyle a third-party package's email, they put a template at the package's `<prefix>_message.html` path in their own `DIRS` and extend the same base. They can replace the base template or any component by writing a template at the same path.

**Acceptance scenarios**

1. **Given** a template that extends `mvp/email/base.html` and fills `body`, **When** it renders with only the sender's own variables in its context, **Then** it renders with the site's logo, name, colours, dark-scheme rules and phone-width rules.
2. **Given** a `preheader` block, **When** it renders, **Then** the text is placed where mail clients show it after the subject. **Given** no `footer` block, **Then** the footer reads "Sent by" and the site's name, linked to the site.
3. **Given** `{% email_url '/accounts/confirm/abc/' %}`, `{% email_url obj.get_absolute_url %}` or `{% email_url 'item' pk=7 %}`, **When** it renders, **Then** it is an absolute address on the domain of the `Site` that `SITE_ID` names, whatever host a `request` in the context named: over the request's scheme when there is one, otherwise over `https` (or `http` while `DEBUG` is on). **When** there is no such `Site` and the context has a `request`, **Then** it is on that request's scheme and host. An address that already names a host is returned unchanged.
4. **Given** no request and no usable `Site` (`django.contrib.sites` not installed, no `Site` for `SITE_ID`, or an empty domain), **When** a tag needs the site's address or name, **Then** rendering fails with `ImproperlyConfigured` naming `django.contrib.sites` and `SITE_ID`.
5. **Given** a project template at `<prefix>_message.html` that extends the base, for a third-party package that renders `<prefix>_subject.txt`, `<prefix>_message.txt` and `<prefix>_message.html`, **When** that package sends its confirmation email, **Then** the HTML part is the project's, and the package's subject and plain-text templates are unchanged.
6. **Given** a project template at `mvp/email/base.html` or `cotton/mvp/email/<piece>.html`, **When** an email renders, **Then** the project's template is used in place of the package's.
7. **Given** `{% email_inline %}` around markup and a `<style>` block, **When** it renders, **Then** each rule is written into the `style` attribute of the elements it matches and removed from the block. Rules that cannot be inlined, such as `@media`, stay. Linked stylesheets are never fetched.
8. **Given** `<c-mvp.email.text mb="lg" size="sm" align="center">`, **When** it renders, **Then** the paragraph carries those settings as inline styles. A value not on the list uses the default.

### US-2 — A developer's email takes on the project's theme and logo — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer changes nothing for email. The email reads its colours from the themes `MVP_CONFIG["theme"]` names and its logo from `brand/email/logo.png`. To draw their own logo, they run `python manage.py mvp_email_logos`. The project's system checks warn about any colour or logo the email cannot use.

**Acceptance scenarios**

1. **Given** a project theme named in `MVP_CONFIG["theme"]["default"]` and defined in the project's own stylesheet, **When** an email renders, **Then** its light colours are that theme's. The same holds for `theme.dark` and the dark scheme.
2. **Given** a theme written as a palette of the project's own custom properties mapped with `var()`, **When** the brand is read, **Then** each `var()` resolves to the property's value in the same theme, or to its fallback.
3. **Given** a theme that sets only `--color-primary`, **When** the brand is read, **Then** every other colour comes from the package's theme of the same name, or else from its `light` or `dark` theme.
4. **Given** a theme no stylesheet rule names on its own, or a property whose value is not a colour or whose `var()` cannot be resolved, **When** the checks run, **Then** `mvp.W002` or `mvp.W003` is reported, and the email still renders with the package's colour in its place.
5. **Given** a project `brand/logo.svg` and no project `brand/email/logo.png`, **When** the checks run, **Then** `mvp.W004` asks the developer to run `mvp_email_logos`. The same holds for a project `brand/logo_dark.svg` and the dark PNG.
6. **Given** `resvg-py` installed, **When** the developer runs `mvp_email_logos`, **Then** it writes `brand/email/logo.png`, and `logo_dark.png` when `brand/logo_dark.svg` exists, each 64 px high, to the first unprefixed `STATICFILES_DIRS` entry or `--output-dir`. It draws no dark logo from the package's own `brand/logo_dark.svg` when the light logo is the project's. Without `resvg-py` it stops and names the package.
7. **Given** a brand that cannot be read at all, as when a static file manifest has not been built, **When** the checks run, **Then** `mvp.W005` is reported.

### US-3 — A user reads a site's email in their mail client — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

A person receives an email from a site built on django-mvp and reads it in Gmail, Outlook, Apple Mail or a phone's mail app. It looks like the site, follows their dark scheme where the client supports it, and reads correctly with images blocked.

**Acceptance scenarios**

1. **Given** a client that ignores `<style>` elements, **When** the email opens, **Then** its layout and colours hold, because they are inline on the markup.
2. **Given** a client that blocks images, **When** the email opens, **Then** the site's name shows where the logo would be, and the message reads in full.
3. **Given** a client that honours `prefers-color-scheme: dark`, **When** the email opens in a dark scheme, **Then** it uses the dark palette, and the dark logo when one was found that is the project's, or the package's beside the package's own light logo.
4. **Given** a screen 620 px wide or narrower, **When** the email opens, **Then** the card takes the full width with smaller padding, with no sideways scrolling.
5. **Given** Outlook, **When** the email opens, **Then** the page, card and button colours show, because they are set on table cells.

## Behaviour

### Base template `mvp/email/base.html`

| Block | Default |
|---|---|
| `preheader` | empty |
| `body` | empty |
| `footer` | "Sent by" and the site's name, linked to the site |

It needs nothing in its context. It never sets the subject or the plain-text part. The layout is table-based, with colours on `td` elements. The dark scheme is a `prefers-color-scheme: dark` media query, and the phone rule is a media query at 620 px.

### Components (`cotton/mvp/email/`)

| Component | Props |
|---|---|
| `c-mvp.email.text` | `mb` (`none`, `xs`, `sm`, `md` default, `lg`, `xl`), `size` (`sm`, `md`, `lg`), `align` (`start`, `center`). The slot is the paragraph. |
| `c-mvp.email.button` | `href`, `text` |
| `c-mvp.email.note` | slot: secondary text |
| `c-mvp.email.divider` | — |
| `c-mvp.email.code` | `code`: a one-time code set apart to read and copy |

Each reads the brand itself.

### Template tags (`{% load mvp_email %}`)

| Tag | Result |
|---|---|
| `{% email_url target *args **kwargs [as var] %}` | An absolute address for a path or a URL name. It fails the way `{% url %}` does for a name that does not reverse. |
| `{% email_site_name %}` | `MVP_CONFIG["site_name"]`, otherwise the request's site's or current `Site`'s name. Escaped. |
| `{% email_brand as brand %}` | `brand.light`, `brand.dark` (palettes), `brand.logo`, `brand.logo_dark` (absolute, or `None`). |
| `{% email_inline %}...{% endemail_inline %}` | Inlines the `<style>` rules of the enclosed markup. |

The site's address is the `Site`'s domain when `SITE_ID` names one with a domain. A request's host is used only when there is none, and comes from `HttpRequest.get_host()`, which is only as trustworthy as `ALLOWED_HOSTS`.

### Brand (`mvp.email.brand`)

- `EmailBrand.current()` returns `light` and `dark` `Palette`s, plus `logo` and `logo_dark` as static URLs. It is cached for the process; clear it with `EmailBrand.current.cache_clear()`. `EmailBrand.problems()` returns `BrandProblem`s (`id`, `message`).
- `Palette` is a frozen dataclass of hex colours:

  | Palette colour | Theme colour |
  |---|---|
  | `page` | `--color-base-200` |
  | `surface` | `--color-base-100` |
  | `border` | `--color-base-300` |
  | `text` | `--color-base-content` |
  | `muted` | `--color-base-content`, 70% over `--color-base-100` |
  | `primary` | `--color-primary` |
  | `primary_content` | `--color-primary-content` |

- `ThemeReader.read(themes)` returns `(colours, unreadable)`. It reads every `.css` file the static files finders list that mentions `data-theme`, in finder order, so the project's files come before the package's. A rule counts only when one of its selectors is the theme on its own (`[data-theme=x]`, `[data-theme="x"]`, `:root[data-theme=x]`). Rules inside `@layer` are read. The first value found wins. `var()` resolves within the same theme across all stylesheets, then to its fallback. Colours are converted to hex, fitted into sRGB. `ThemeReader.declarations()`, `ThemeReader.colours()` and `ThemeReader.substitute()` are its parts. `substitute()` raises `UnresolvedReference`.
- Themes come from `MVP_CONFIG["theme"]["default"]` (default `"light"`) and `MVP_CONFIG["theme"]["dark"]` (default `"dark"`).

### Logos

`brand/email/logo.png` and `brand/email/logo_dark.png`, 64 px high. The package ships both. The dark logo is used only when the file is found and is the project's, or the light logo is the package's too. `mvp_email_logos [--output-dir DIR]` renders them from `brand/logo.svg` and `brand/logo_dark.svg` with the optional `resvg-py`, and says so when a source is the package's own.

### System checks (warnings only)

| ID | Condition |
|---|---|
| `mvp.W002` | A theme in `MVP_CONFIG["theme"]` that no rule names on its own. |
| `mvp.W003` | A theme property whose value is not a colour, or whose `var()` cannot be resolved (the unresolved property is named). |
| `mvp.W004` | The project has its own `brand/logo.svg` or `brand/logo_dark.svg`, but the email's PNG for it is still the package's, or missing. |
| `mvp.W005` | The brand could not be read at all. |

### Previewing

The package has no preview page. Developers send email to a mail catcher such as Mailpit through Django's SMTP backend.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **django-mvp does not send email.** It styles templates, so it works under whatever sends a project's email, including a third-party package's own sender (docs/adr/0040-email-is-styled-through-templates-never-sent.md).
- **The email's colours are read from the theme stylesheets**, so a project's own theme, and a recoloured shipped theme, reach email with no setting of its own (docs/adr/0041-email-colours-are-read-from-the-theme-stylesheets.md).
- **A colour or logo the email cannot use does not stop email.** It falls back to the package's and is reported as a warning at startup.
- **Rendering fails when the site's address cannot be found**, rather than producing relative links that break in a mail client.
- **No fixed contrast ratio is enforced.** The theme's own colours are used as they are, and readability in each scheme is the theme's concern (docs/adr/0017-colour-contrast-in-a-theme-is-the-projects-concern.md).
- **Each component reads the brand itself**, so an email needs nothing passed into its context.
- **Mailpit instead of a preview page.** A catcher shows what was actually sent, including a third-party package's email with the override in place, and checks the HTML against client support.

## Out of scope

- Sending, queueing or logging email.
- Subjects and plain-text parts.
- SVG logos in email.

## Code

- `mvp/templates/mvp/email/base.html`
- `mvp/templates/cotton/mvp/email/` (`text.html`, `button.html`, `note.html`, `divider.html`, `code.html`)
- `mvp/templatetags/mvp_email.py`
- `mvp/email/brand.py`
- `mvp/checks.py` (`check_email_brand`)
- `mvp/management/commands/mvp_email_logos.py`
- Docs: `docs/developer/email.md`
