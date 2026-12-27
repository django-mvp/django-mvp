### Fixed

- Page titles no longer end in a bare `|`, and the brand, the sidebar's back link, the search field and the installed app's title name the site, when `django.contrib.sites.middleware.CurrentSiteMiddleware` is not installed. The context processor now provides `site_name`: `MVP_CONFIG["site_name"]`, else the current site's name, else the request's host.
