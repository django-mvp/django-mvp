### Fixed

- The `next` and `back` return addresses are now checked by one rule. Before, `?back=list` was accepted as a relative path while `?next=list` was refused. A view can allow a second host with Django's `success_url_allowed_hosts`, and a refused address is logged at debug level whether or not `DEBUG` is on.
