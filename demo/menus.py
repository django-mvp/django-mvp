"""The demo site's sidebar menu, built with the AppMenu system.

The dock is declared in ``templates/cotton/app/dock.html``."""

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
            extra_context={
                "label": "Layout",
                "icon": "layout",
            },
            children=[
                MenuItem(
                    name="layout-app",
                    view_name="layout",
                    extra_context={
                        "label": "App",
                        "icon": "layout",
                    },
                ),
                MenuItem(
                    name="layout-sidebar",
                    view_name="layout-sidebar",
                    extra_context={
                        "label": "Sidebar",
                        "icon": "sidebar-left",
                    },
                ),
                MenuItem(
                    name="layout-header",
                    view_name="layout-header",
                    extra_context={
                        "label": "Header",
                        "icon": "navbar",
                    },
                ),
                MenuItem(
                    name="layout-title",
                    view_name="layout-title",
                    extra_context={
                        "label": "Page Title",
                        "icon": "navbar",
                    },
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
            extra_context={
                "label": "Components",
                "icon": "code-slash",
            },
            children=[
                MenuItem(
                    name="components-overview",
                    view_name="custom-components",
                    extra_context={
                        "label": "Overview",
                        "icon": "grid",
                    },
                ),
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
                MenuItem(
                    name="product-list",
                    view_name="product-list",
                    extra_context={
                        "label": "List Page",
                        "icon": "list",
                    },
                ),
                MenuItem(
                    name="product-list-quick",
                    view_name="product-list-quick",
                    extra_context={
                        "label": "List, Toolbar Filters Only",
                        "icon": "filter",
                    },
                ),
                MenuItem(
                    name="product-list-panel-only",
                    view_name="product-list-panel-only",
                    extra_context={
                        "label": "List, Filter Panel Only",
                        "icon": "filter",
                    },
                ),
                MenuItem(
                    name="project-create",
                    view_name="project-create",
                    extra_context={
                        "label": "Multiple Row Sets",
                        "icon": "list-ul",
                    },
                ),
                MenuItem(
                    name="complex-form-demo",
                    view_name="complex-form-demo",
                    extra_context={
                        "label": "Complex Form",
                        "icon": "form",
                    },
                ),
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
            name="integrations",
            extra_context={
                "label": "Integrations",
            },
            children=[
                MenuCollapse(
                    name="django-tables-2",
                    extra_context={
                        "label": "Django Tables 2",
                        "icon": "table",
                    },
                    children=[
                        MenuItem(
                            name="django-tables-2-table",
                            view_name="djangotables2",
                            extra_context={
                                "label": "Full-page Table",
                                "icon": "table",
                            },
                        ),
                        MenuItem(
                            name="table-column-behaviour",
                            view_name="table-column-behaviour",
                            extra_context={
                                "label": "Column Behaviour",
                                "icon": "table",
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
