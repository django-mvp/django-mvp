### Security

- Links and logos in branded email now use the domain of the `Site` that `SITE_ID` names, instead of the host of the request being answered. An email sent while answering a request with a forged `Host` header, such as an invitation or a sign-in code, no longer links to that host. The request's host is used only when the project has no `Site` with a domain.

### Fixed

- In a mail client using a dark colour scheme, branded email no longer shows the django-mvp logo once a project has added its own. The package's dark logo is used only when the project supplies a dark logo or its light logo is also the package's.
- `mvp_email_logos` no longer draws the package's dark logo into a project that has only its own light logo, and `mvp.W004` now also warns when a project's own `brand/logo_dark.svg` has no dark email PNG of its own.
