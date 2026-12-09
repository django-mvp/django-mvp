"""Placeholder Account Center pages that fill every section of its menu.

The demo installs no account package, so without these the Account Center's
menu would hold only its landing page and Preferences, and its sections could
not be seen. Each page stands in for one a package or a project would add, and
says nothing but its own title.

Each tuple is ``(url slug, page label, icon, section)``, in the order they're
added. Profile goes in front of Preferences, which django-mvp ships, and
Notifications after it.
"""

PAGES = [
    ("profile", "Profile", "person", "personal"),
    ("notifications", "Notifications", "bell", "personal"),
    ("email", "Email addresses", "envelope", "access"),
    ("password", "Password", "key", "access"),
    ("connections", "Connected accounts", "share", "access"),
    ("assistant", "Assistant", "journal", "integrations"),
    ("your-data", "Your data", "download", "account"),
    ("delete", "Delete account", "warning", "account"),
]
