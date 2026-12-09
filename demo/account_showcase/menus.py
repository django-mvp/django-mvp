"""Adds a placeholder page to every section of the Account Center menu."""

from flex_menu import MenuItem

from mvp.menus import AccountCenterMenu

from .pages import PAGES

for slug, label, icon, section in PAGES:
    entry = MenuItem(
        name=f"demo-{slug}",
        view_name=f"account_showcase:{slug}",
        extra_context={"label": label, "icon": icon},
    )
    if slug == "profile":
        # The profile page is the first thing a person looks for, so the demo
        # puts it in front of django-mvp's own Preferences entry.
        AccountCenterMenu.insert_after(entry, named="overview", section=section)
    else:
        AccountCenterMenu.append(entry, section=section)
