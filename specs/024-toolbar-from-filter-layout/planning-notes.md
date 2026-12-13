# Planning notes

Suggestions from the maintainer, in his words, for research and planning to answer by name.

**Two layout objects decide what goes where.** "I would suggest that we require two layout objects here. One is one can be called toolbar drop-down and one can be called toolbar inline." "If we've got two layout objects, when we go to work out which filter field belongs where, then we can automatically loop over the layout object and we can say, all right, this is a toolbar dropdown, this is a toolbar inline, and we know exactly what fields need to go where. Anything that's not wrapped in either of those layout objects goes into the sidebar or the dialogue, depending on what screen size we're on."

**The inline object may do more than mark placement.** "I don't even know if it really has to be a component, but it would be nice to have because maybe we want to deliberately not show help text or something inside this component."

**Where the logic lives is open.** "I don't know where the logic ends up being, but it just gives us a very explicit way to define what goes where, and we can rely on that. We can rely on the styling, we can do all sorts of things reliably and explicitly."

**A layout on the filter form is the recommended way.** Dropdown-style filters in the toolbar are opt-in, through django-mvp-forms' layout objects on the filter form, "which is probably recommended anyway". A blanket rule that puts every filter in a dropdown was tried on the `prototype-toolbar-dropdown-filters` branch and dropped (https://github.com/django-mvp/django-mvp/issues/866): an on/off filter reads better as the toggle itself in the row.

**The toolbar's layout comes from a prototype.** The `prototype-toolbar-row` branch and its `PROTOTYPE.md` hold the agreed toolbar: the rows on a phone and a wide screen, `<c-mvp.scroller>` with its fades, More, and the collapsible filter row (https://github.com/django-mvp/django-mvp/issues/882). Its templates and styles are carried across and cleaned, not redrawn. Since the prototype: the scroller has no wrap option ("Why does scroller need a wrap option? Isn't the point to not wrap?"), the row is collapsible by default, and a list whose filters all go in the panel has no filter row.
