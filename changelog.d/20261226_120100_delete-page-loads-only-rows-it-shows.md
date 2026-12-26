### Fixed

- Opening a delete page no longer loads every record a delete would remove. Without `show_related_objects` it loads none of them, and with it the page counts each group and loads only the rows it lists. A blocked delete's POST collects the cascade once instead of twice.
