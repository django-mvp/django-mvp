# FS-016: Site search

**Serves**: G1 (A complete, responsive application shell that a project configures rather than builds), G10 (A consistent UI around the third-party packages projects already rely on, without extending or replacing them)

Site search is one search across every kind of thing a site holds, opened from the navbar on any page. A developer registers each **kind** of result once: records of a model indexed with modelsearch, or anything else that can answer a query for a request, such as a documentation index a package ships. Each kind answers the query on its own and decides from the request what the reader may see. The answers come back side by side, one group per kind, and are never ranked across kinds.

A reader opens the search from the navbar's field or button, or with Ctrl K (⌘ K on a Mac). A dialog lists the kinds it covers, then answers as the reader types, grouped by kind, and is navigable from the keyboard. A results page lists every kind with its count and can be narrowed to one kind to page through all of its results. django-mvp provides the interface. The search engine is modelsearch, or whatever a function kind calls.

## User stories

### US-1 — A developer makes their site searchable — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The developer registers kinds from `AppConfig.ready()` with `mvp.search.register`: a function of the query and the request, a `Kind` subclass, or a `ModelKind` over a model indexed with modelsearch. They include `mvp.search.urls`, put `mvp.actions.search` in `MVP_CONFIG["layout"]["navbar"]["end"]`, and optionally set `MVP_CONFIG["search"]["kinds"]` to choose which kinds are used and in what order. A package can register its own kind, and a project that limits the kinds decides whether to use it.

**Acceptance scenarios**

1. **Given** a model indexed with modelsearch, with a `FilterField` on its primary key, and a `ModelKind` registered for it, **When** a query matches some of its records, **Then** they are returned in that kind's group, each with its title (`str(obj)`), its address (`get_absolute_url()`) and the model's `verbose_name` as its where line.
2. **Given** a model kind whose `get_queryset(request)` excludes a record, **When** a request that excludes it searches, **Then** that record is neither listed nor counted.
3. **Given** a `ModelKind` subclass that does not define `get_queryset`, **When** it searches, **Then** it raises `ImproperlyConfigured`.
4. **Given** a function registered with `register(fn, name=..., label=..., icon=...)`, **When** the search runs, **Then** the function's `Result`s are one group beside the model kinds.
5. **Given** `MVP_CONFIG["search"]["kinds"]` naming three registered kinds, **When** the search runs, **Then** the groups come back in that order, and a registered kind left out is never asked. **Given** an empty list (the default), **Then** every registered kind is used, in registration order.
6. **Given** a model with an `AutocompleteField` on a field, **When** a whole-word search finds nothing, **Then** the kind searches again by completion, so `hea` finds "Heat flow".
7. **Given** a kind whose `more_url(query)` returns an address, **When** a group holds more results than are shown, **Then** the link to the rest goes to that address instead of the results page narrowed to the kind.
8. **Given** a second kind registered under a name already taken, **When** it is registered, **Then** `ImproperlyConfigured` is raised.
9. **Given** a misconfiguration (an unknown name in `search.kinds`, no active kind while the pages are mounted, an unindexed model, no primary-key `FilterField`, `modelsearch` not installed, or the widget placed without the pages mounted), **When** the system checks run, **Then** the matching error in the table below is reported, naming the kind or name at fault.
10. **Given** a project on SQLite or on PostgreSQL, **When** it searches the same records, **Then** both find them with no search server.

### US-2 — A user searches the whole site from any page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp/pull/838

The reader opens the search from the navbar, or with Ctrl K or ⌘ K. Before typing, they see what kinds of thing it finds. As they type, results arrive grouped by kind. They move through the results with the arrow keys and open one with Enter. With nothing highlighted, Enter opens the results page, which can be narrowed to one kind.

**Acceptance scenarios**

1. **Given** a page with the widget in its navbar, **When** the reader activates the field (wide screens) or the button (narrow screens), **Then** the dialog opens with its field focused.
2. **Given** any page with the widget, **When** the reader presses Ctrl K, or ⌘ K on a Mac, **Then** the dialog opens, even while focus is in another field. **When** they press `/` anywhere, **Then** nothing opens, because a single-character shortcut that cannot be turned off fails WCAG 2.2 success criterion 2.1.4 and speech input and quick find would trigger it by accident.
3. **Given** the dialog open with an empty field, **When** it renders, **Then** it lists each active kind with its label and its description.
4. **Given** the reader types, **When** the panel answers, **Then** it shows up to four results per kind that found something, with each group's total and a link to the rest when there are more. Kinds that found nothing are left out. An answer overtaken by later typing is not shown.
5. **Given** results in the dialog, **When** the reader presses the down and up arrows, **Then** the highlight moves through every result and link while the field keeps focus. **When** they press Enter on a highlighted result, **Then** its address opens. **When** nothing is highlighted, **Then** the results page opens for the query.
6. **Given** the dialog open, **When** the reader presses Esc once, **Then** the dialog closes and focus returns to where it was.
7. **Given** a query that matches nothing, **When** the dialog answers, **Then** it says nothing was found for that query.
8. **Given** the results page for a query, **When** it loads, **Then** every active kind is a link with its count, kinds that found nothing included. Each kind that found something shows its first six results and a link to the rest.
9. **Given** the results page narrowed with `kind=<name>`, **When** it loads, **Then** that kind's results come twenty to a page with the package's pagination. An unknown `kind` is ignored and every kind is shown.
10. **Given** a reader who is not signed in, **When** they search, **Then** the search works, and each kind shows only what a signed-out request may see.
11. **Given** a title, where line or passage holding markup, **When** it is shown, **Then** it is escaped.

## Behaviour

### Registering kinds (`mvp.search`)

| Name | What it is |
|---|---|
| `Result(title, url, where, passage="")` | A frozen dataclass: one thing found. |
| `Kind` | Base class. Attributes `name` (unique), `label`, `icon`, `description = ""`. `find(query, request)` returns a sliceable, countable sequence, best first. `result(item)` turns an item into a `Result`. `more_url(query)` returns an address for the kind's full list, or `None`. `group(query, request, limit)` builds the `Group`. |
| `FunctionKind` | Wraps a function `fn(query, request) -> list[Result]`. |
| `ModelKind` | Searches one modelsearch-indexed `model`. `get_queryset(request)` has no default and raises `ImproperlyConfigured`. `title(obj)`, `url(obj)`, `where(obj)`, `passage(obj)` and `more_url(query)` can be overridden. |
| `register(kind_or_function, *, name, label, icon, description)` | Registers an instance, or a function wrapped in `FunctionKind`. A duplicate name raises `ImproperlyConfigured`. |
| `registered()` | The kinds in registration order. |
| `search(request, query, limit)` | One `Group` per active kind. An empty query returns no groups. Errors raised inside a kind are not caught. |

`Group` holds `kind`, `results`, `total`, `more_url`, and the property `more` (`total - len(results)`). The registry is `mvp.search.registry.default_registry`, a `SearchRegistry`. Kinds are never autodiscovered: a kind not registered is never searched.

### Model kinds

- The model inherits `modelsearch.index.Indexed` and lists `search_fields`, including `index.FilterField("<pk field name>")` (`"id"` for an automatic key; `"pk"` is not recognised).
- `find()` narrows the model's default manager to the primary keys in `get_queryset(request)`, so the queryset may filter on any field, indexed or not. It removes double quotes from the query, runs the backend's `search`, and falls back to `autocomplete` when that finds nothing and the model has autocomplete fields.
- `modelsearch` must be in `INSTALLED_APPS` and migrated. Its own setting can move the backend to Elasticsearch or OpenSearch. `rebuild_modelsearch_index` indexes existing records.

### Queries

`mvp.search.registry.normalise_query(text)` strips the text and cuts it to `QUERY_MAX` (100) characters. A query of only spaces is empty. `mvp.search.views.clean_query(request)` applies it to `request.GET["q"]`. A long query is shortened, never refused.

### URLs (`mvp.search.urls`, included by the project, for example at `search/`)

| Route | Name | View |
|---|---|---|
| `""` | `mvp-search` | `SearchView`: a shell page titled "Search" that shows every kind (six results each) or one kind narrowed by `kind` (`PAGE_SIZE` 20 per page). Context includes `q`, `kinds`, `kind`, `chips` (kind and count), `total`, and `groups`, or `page_obj` and `results`. |
| `panel/` | `mvp-search-panel` | `search_panel`: the partial the dialog fetches. Up to `PANEL_LIMIT` (4) results per kind, with empty kinds left out. For an empty query it lists every active kind with its description. |

### Settings

| Key | Default | Meaning |
|---|---|---|
| `MVP_CONFIG["search"]["kinds"]` | `[]` | Names of the kinds to search, in group order. Empty: every registered kind, in registration order. A name nothing registers is skipped (and reported by `mvp.E004`). |
| `MVP_CONFIG["layout"]["navbar"]["end"]` | — | Add `"mvp.actions.search"` to place the widget. |

### Components

| Component | Role |
|---|---|
| `c-mvp.actions.search` | The widget: draws the three below. Placing it without the pages mounted raises `NoReverseMatch` when the page renders. |
| `c-mvp.search.field` | A pill showing the Ctrl K hint, on wide screens. |
| `c-mvp.search.button` | A button on narrow screens (`mvp-mobile-only`). |
| `c-mvp.search.dialog` | The dialog, id `mvp-search`: a `role="search"` form with a combobox input and a listbox of results, following the WAI-ARIA combobox and dialog patterns. |
| `c-mvp.search.result` | One result row. |

The keyboard and fetch behaviour is `assets/js/search.js`, shipped in the bundled script.

### System checks

| ID | Condition |
|---|---|
| `mvp.E004` | `search.kinds` names a kind nothing registers. |
| `mvp.E005` | The search's pages are mounted and no kind is active. |
| `mvp.E006` | A model kind's model is not indexed (`index.Indexed` with `search_fields`). |
| `mvp.E007` | The indexed model has no `FilterField` on its primary key. |
| `mvp.E008` | A model kind is registered and `modelsearch` is not installed. |
| `mvp.E009` | `mvp.actions.search` is in `layout.navbar.end` and the search's pages are not mounted. |

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **modelsearch is the supported search package.** It searches SQLite and PostgreSQL with their own full-text search, needs no search server, and moves to Elasticsearch or OpenSearch by setting alone (docs/adr/0042-modelsearch-is-the-supported-search-package.md).
- **A kind is anything that answers a query for a request.** A source modelsearch cannot index, such as a documentation index or a model the project cannot change, is a function kind, not a second-class one.
- **Each kind decides what a request may see**, and nothing is filtered afterwards. A record a reader may not open is never listed, counted or linked, which filtering a page of results could not promise. That is why `get_queryset` has no default.
- **A model kind narrows by primary key** (`pk__in` the request's queryset), so its queryset can filter on fields the index does not hold (docs/adr/0043-a-model-kind-narrows-by-primary-key.md).
- **Results are not ranked across kinds.** Scores from different sources are not comparable. Groups follow the settings' order, and each kind keeps its own.
- **Whole-word search first, completion as the fallback**, so a full word ranks as the backend ranks it and a partly typed word still finds something.
- **A kind that fails is not hidden.** Its error reaches Django's error handling, so the developer learns of it.
- **A kind's label and description are public.** Records are scoped by request, so they disclose only that the kind exists.

## Out of scope

- A search engine of django-mvp's own, and cross-kind ranking.
- Building or maintaining a documentation index. That belongs to the package that ships the kind.
- Indexing models the project does not own.

## Code

- `mvp/search/` (`kinds.py`, `model_kind.py`, `registry.py`, `search.py`, `views.py`, `urls.py`, `checks.py`)
- `mvp/templates/cotton/mvp/actions/search.html`, `mvp/templates/cotton/mvp/search/`
- `mvp/templates/mvp/search/` (`results.html`, `panel.html`, `hints.html`)
- `assets/js/search.js`
- Docs: `docs/developer/search.md`
