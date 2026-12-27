### Changed

- The template tags are split by subject. `{% load mvp_brand %}` carries `avatar_url`, `logo_url` and `icon_url`; `{% load mvp_formsets %}` the formset tags and filters; `{% load mvp_list %}` the list-row, paging, search-kind and page-info tags; `{% load mvp_filtering %}` `mvp_filter_layout`; `{% load mvp_docs %}` `show_code` and `nrange`. `{% load mvp %}` still carries all of them, so no template changes. Python code that imported one of these functions from `mvp.templatetags.mvp` imports it from the new module.
