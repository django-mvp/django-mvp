# How django-mvp fits together

django-mvp is five things that work together. Knowing which one owns a behaviour tells you
where to change it.

## Settings decide the shell

`MVP_CONFIG` in your settings holds the choices for the application shell: the theme, the
sidebar and its breakpoint, the header's widgets, the brand. The package ships a default for
every key and merges yours over them, so you set only what you change. A nested dict merges
key by key. A list or a scalar replaces the default. The merged result reaches templates as
`mvp_config`, through a context processor, and Python as `mvp.config.get_config()`.

`manage.py check` reads your `MVP_CONFIG` and reports a key it does not know and a value of
the wrong shape. See [Configuration](../configuration.md).

## Views build the page's data

`MVPListView`, `MVPDetailView`, `MVPCreateView`, `MVPUpdateView`, `MVPDeleteView`,
`MVPFormView` and `MVPTemplateView` are Django's class-based views with the page's title,
breadcrumbs, width and side panel added. Each puts a `page` dictionary in the context, and the
page templates read it. A view sets `page_title` and the like as attributes, or overrides the
matching `get_...()` method when a value needs the request or the object.

Each view finds its template in two steps. It looks for the template Django would, such as
`shop/product_detail.html`, and falls back to the packaged one, such as `detail_view.html`.
Write the first to replace a page for one model. Override the second to change every page of
that kind. See [Views](../views.md).

## Components draw the parts

The pieces of a page are [django-cotton](https://github.com/wrabit/django-cotton) components,
written as tags such as `<c-card>` and `<c-mvp.page.title>`. A component takes a small set of
attributes and named slots. django-mvp ships the shell's components, the page components and a
few larger ones such as the bottom sheet. Its basic components, the button, the alert and
the rest, come from daisy-cotton. See [Components](../components.md).

## Templates are the way to change them

There is no option for most changes. A project replaces a component, a page template or the
base template by adding a file at the same path in an app listed above `mvp` in
`INSTALLED_APPS`. Django uses the first template of a name it finds, so yours wins. This is why
the order of `INSTALLED_APPS` matters. See
[Getting Started](../getting-started.md#why-the-order-matters) and
[Layout](../layout.md).

## Styles come from a theme

The packaged stylesheet holds Tailwind CSS and daisyUI, and ships every daisyUI theme. A
project picks a default and a dark theme in `MVP_CONFIG`, or writes its own theme from
variables. A project that needs classes the packaged stylesheet lacks builds its own with
`manage.py mvp_tailwind build`. See [Styling](../styling.md) and [Theming](../theming.md).

## Other parts

- **Menus.** The sidebar's entries are declared with django-flex-menus and drawn by the
  renderers you register in `FLEX_MENUS`. See [Navigation](../navigation.md).
- **Icons.** A component asks for an icon by name, and django-easy-icons turns the name into
  markup. See [Icons](../icons.md).
- **Mounted apps.** A package built on django-mvp can run inside another django-mvp
  project. On its pages the sidebar swaps to the app's own menu under a "Back to" link. See [Mounted apps](../mounted-apps.md).
- **Preferences.** Each person's timezone and language are stored on the user model.
  See [Preferences](preferences.md).

## What you can rely on

The [public API](../reference/public-api.md) lists the names, templates, blocks, settings keys
and events that keep working across releases. Anything else can change in any release. See
[Upgrading](upgrading.md).
