### Fixed

- A `success_url` of `"list"`, `"detail"` or another shorthand now redirects to that page on every create, update and delete view, whether or not `show_list_action` or its siblings are set. Before, with the flags at their defaults, an update view redirected to the bare word `list` (a 404) and a delete view failed with an error instead of returning to the list. A shorthand whose URL is not registered raises `NoReverseMatch` naming the URL to register, and a `success_url` with no `/` that is not a shorthand now raises `ImproperlyConfigured` instead of redirecting to the bare word.
- A `success_url` path such as `"/products/{id}/"` is filled in from the record's fields, as Django does, instead of redirecting to `/products/%7Bid%7D/`.
- "Save & continue" goes to the list and "Save & continue editing" to the edit page whether or not the view draws the matching links. A form with no model draws a single save button instead of two that did the same thing.
