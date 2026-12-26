### Changed

- Page titles, breadcrumbs, set headings and the delete page's related-record headings name a model the same way: its `verbose_name` with the first letter capitalised, through the new `mvp.utils.model_label()`. A multi-word name that was title-cased ("Order Lines") now reads "Order lines", and a name whose first word has a capital of its own ("iPhone case") is left as written. The inline row-set heading is capitalised whether the formset filter or `InlineFormSet.get_title()` supplies it.

### Fixed

- The list page's "Add" dialog title is translatable as `Add %(verbose_name)s`.
