"""The demo site's sidebar menu, built with the AppMenu system."""

from django.urls import reverse_lazy
from flex_menu import Menu, MenuItem

from demo.component_docs import COMPONENTS
from demo.library.mounted import library
from mvp.menus import AppMenu, MenuCollapse, MenuGroup

AppMenu.extend(
    [
        MenuItem(
            name="home",
            view_name="home",
            extra_context={
                "label": "Home",
                "icon": "home",
            },
        ),
        MenuCollapse(
            name="layout",
            view_name="layout",
            extra_context={
                "label": "Layout",
                "icon": "layout",
            },
            children=[
                MenuItem(
                    name="layout-sidebar",
                    view_name="layout-sidebar",
                    extra_context={
                        "label": "Sidebar",
                        "icon": "sidebar-left",
                    },
                ),
                MenuCollapse(
                    name="layout-header",
                    view_name="layout-header",
                    extra_context={
                        "label": "Header",
                        "icon": "navbar",
                    },
                    children=[
                        MenuItem(
                            name="layout-title",
                            view_name="layout-title",
                            extra_context={
                                "label": "Page Title",
                                "icon": "navbar",
                            },
                        ),
                    ],
                ),
                MenuItem(
                    name="layout-side",
                    view_name="layout-side",
                    extra_context={
                        "label": "Side Panel",
                        "icon": "sidebar-right",
                    },
                ),
            ],
        ),
        MenuItem(
            name="customization",
            view_name="customization",
            extra_context={
                "label": "Theme Customization",
                "icon": "gears",
            },
        ),
        MenuItem(
            name="theme-preview",
            view_name="theme-preview",
            extra_context={
                "label": "Theme Preview",
                "icon": "gears",
            },
        ),
        MenuCollapse(
            name="custom-components",
            view_name="custom-components",
            extra_context={
                "label": "Components",
                "icon": "code-slash",
            },
            children=[
                *[
                    MenuItem(
                        name=f"component-{component.slug}",
                        url=reverse_lazy(
                            "component-doc", kwargs={"slug": component.slug}
                        ),
                        extra_context={
                            "label": component.label,
                            "icon": component.icon,
                        },
                    )
                    for component in COMPONENTS
                ],
            ],
        ),
        library.menu_item(name="library"),
        MenuItem(
            name="utility-classes",
            view_name="utility-classes",
            extra_context={
                "label": "Utility Classes",
                "icon": "list-ul",
            },
        ),
        MenuGroup(
            name="pages",
            extra_context={"label": "Demo Pages"},
            children=[
                *[
                    MenuItem(
                        name=f"playground-{kind}",
                        view_name=f"playground-{kind}",
                        extra_context={"label": label, "icon": icon},
                    )
                    for kind, label, icon in [
                        ("list", "List page", "list"),
                        ("form", "Form page", "form"),
                        ("detail", "Detail page", "overview"),
                        ("delete", "Delete page", "delete"),
                    ]
                ],
                MenuItem(
                    name="full-page-map",
                    view_name="full-page-map",
                    extra_context={
                        "label": "Full-page Map",
                        "icon": "map",
                    },
                ),
                MenuItem(
                    name="install-app",
                    view_name="mvp-pwa-install",
                    extra_context={
                        "label": "Install this app",
                        "icon": "install",
                    },
                ),
                MenuCollapse(
                    name="errors",
                    extra_context={
                        "label": "Error Pages",
                        "icon": "exclamation-circle",
                    },
                    children=[
                        MenuItem(
                            name="error-preview-400",
                            view_name="error-preview-400",
                            extra_context={
                                "label": "400 Bad Request",
                                "icon": "exclamation-circle",
                            },
                        ),
                        MenuItem(
                            name="error-preview-403",
                            view_name="error-preview-403",
                            extra_context={
                                "label": "403 Forbidden",
                                "icon": "shield-x",
                            },
                        ),
                        MenuItem(
                            name="error-preview-404",
                            view_name="error-preview-404",
                            extra_context={
                                "label": "404 Not Found",
                                "icon": "search",
                            },
                        ),
                        MenuItem(
                            name="error-preview-500",
                            view_name="error-preview-500",
                            extra_context={
                                "label": "500 Server Error",
                                "icon": "bug",
                            },
                        ),
                    ],
                ),
            ],
        ),
        MenuGroup(
            name="resources",
            extra_context={"label": "Resources"},
            children=[
                MenuItem(
                    name="external_link",
                    url="https://github.com/django-mvp/django-mvp",
                    extra_context={
                        "label": "GitHub Repository",
                        "icon": "github",
                    },
                ),
                MenuItem(
                    name="documentation",
                    url="https://github.com/django-mvp/django-mvp",
                    extra_context={
                        "label": "Documentation",
                        "icon": "book",
                    },
                ),
            ],
        ),
    ]
)


# A product's own pages, drawn as local navigation under the header on each
# of them (views set local_menu = "ProductMenu").
ProductMenu = Menu(
    "ProductMenu",
    extra_context={"label": "Product"},
    children=[
        MenuItem(
            name="product-overview",
            view_name="product-detail",
            extra_context={"label": "Overview", "icon": "eye"},
        ),
        MenuItem(
            name="product-order-lines",
            view_name="product-order-lines",
            extra_context={"label": "Order lines", "icon": "list-view"},
        ),
        MenuItem(
            name="product-edit",
            view_name="product-update",
            # The detail page offers its edit action to staff only, and so
            # does this tab.
            check=lambda request, **kwargs: request.user.is_staff,
            extra_context={"label": "Edit", "icon": "edit"},
        ),
    ],
)
