### Fixed

- A screen reader or voice-control user hears the site's name on the logo link, not "Home", and hears a sidebar entry's badge (such as "3 new") with its label. The header and sidebar logo links and the sidebar entries no longer set an `aria-label` over their content, the brand icon's text alternative is empty beside the site name, the icon rail hides labels out of sight with a style rule instead of `display: none`, and the account button is named "Account menu for" the person's name.
