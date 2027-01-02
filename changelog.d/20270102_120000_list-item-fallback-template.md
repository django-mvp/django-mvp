### Fixed

- A list page with only `model` set raised `TemplateDoesNotExist` for `<app>/<model>_list_item.html` as soon as it had a record. Until that template exists, each record is now drawn with the packaged `mvp/list/item.html`: a card with the record's name, linked to its `get_absolute_url()` when the model has one.
