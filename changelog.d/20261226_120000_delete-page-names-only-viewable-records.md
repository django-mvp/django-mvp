### Security

- The delete page names the records that block a delete, and the ones a delete would remove, only for models the person has the `view` permission on. For every other model it shows how many there are. Override `can_view_related()`, `filter_related_objects()` and `get_protected_display()` on `MVPDeleteView` to follow your own scoping, such as the owner of a record. These lists do not follow the view's `get_queryset()`.
