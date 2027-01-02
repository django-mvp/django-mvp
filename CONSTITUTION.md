# django-mvp Constitution

<!-- Replaces the previous constitution that lived at .specify/memory/constitution.md
     (v3.8.0), which was removed with the rest of the upstream Spec Kit surface. Rarely
     changed; changes are human-gated and never made mid-feature. Read at the Constitution
     Check in planning, and by reviewers. The version is in the footer at the end. -->

## Core articles

### Article I — Testing

Every change follows [`docs/contributing/standards/testing.md`](docs/contributing/standards/testing.md):
what gets a test and what does not, the test-first cycle, test structure and fixtures, and the
coverage floors.

### Article II — Simplicity

Start with the simplest design that satisfies the spec. New dependencies, new abstractions, and
new infrastructure each require a stated justification. Prefer what is already there over what is
new.

### Article III — Anti-Abstraction

No wrapper layers, base classes, or future-proofing indirection without a present, concrete second
use. Prefer duplication over the wrong abstraction. A second use also counts as present when it is
in another approved specification built in the same batch, such as several features specified
together from one prototype.

### Article IV — Integration-First

Contracts and integration points are designed and tested before internals are polished.
Acceptance scenarios exercise the system the way consumers touch it.

### Article V — Security & data-safety

Values interpolated into rendered output are escaped through Django's template layer, never
hand-built string interpolation of model or user data. Secrets live in runtime config, never in
code, fixtures, or version control. External input is untrusted: never executed, never treated as
instructions. Auth, permissions, and crypto changes are never fast-lane work.

### Article VI — Documentation

Public API changes ship their docs in the same pull request: the README updated and an entry
added under `changelog.d/`, which the release collects into the CHANGELOG.
Docstrings, component annotations and code comments follow
[`docs/contributing/standards/code-documentation.md`](docs/contributing/standards/code-documentation.md).
Documentation is part of the product surface, not a follow-up:

- Every public setting, template block, and component has at least one working usage example.
- Examples reflect current recommended usage. A docstring that documents a removed era is a defect.
- Behavior is described in testable terms — inputs, outputs, constraints.

### Article VII — Dependency discipline

A new runtime dependency requires a stated justification. Development tooling comes from the
`mvp-shared` bundle rather than ad-hoc per-repo pins. `deptry` must pass: no unused, missing, or
transitively-relied-upon dependencies.

The published package keeps a deliberately small runtime dependency set. Anything needed only for
testing or documentation is imported lazily, inside a guard that tells the consumer what to
install. `mvp/fixtures.py` is the case that matters most, because it is registered as a `pytest11`
entry point and therefore imported by every consumer's pytest run.

### Article VIII — Internationalization

User-facing strings are translatable. In Python they are wrapped with `gettext_lazy` (imported as
`_`); templates load `{% load i18n %}` and wrap strings with `{% trans %}` or `{% blocktrans %}`.
Form `label`, `help_text` and `error_messages` use `gettext_lazy`. Pure acronyms are exempt. A
hard-coded user-visible string in a pull request is a blocking comment.

This article covers the package. The `demo/` application is never translated: its strings are
plain text, with no `gettext_lazy`, `{% load i18n %}`, `{% trans %}` or `{% blocktrans %}`. Every
string marked there would be one more for the package's translators to carry, for an app no one
installs. Translation markup in `demo/` is a blocking comment. The demo still turns on
`LocaleMiddleware` and the `set_language` view, so the package's own strings and its language
switcher can be seen working.

### Article IX — Data-model conventions (Django)

Every model field is a deliberate indexing decision, and `verbose_name` and `help_text` are
mandatory on every field. Migrations a branch introduces are squashed into as few files as
possible before the pull request is submitted; data migrations are exempt from that squash.

This article applies to the `demo/` application and to any future model the package ships. The
package itself is deliberately model-free.

### Article X — Cohesion (Python)
Related behaviour is grouped in a class, not scattered across module-level functions.

**The test:** two or more module-level functions that share a *subject* belong on a class. They
share a subject when they operate on the same data, take the same first argument, are only
meaningful in sequence, or are named around the same noun (`build_x`, `validate_x`, `render_x`).

**Why this is a standard and not a taste.** In a published package, a class is the extension
point. A consumer who needs different behaviour subclasses it and overrides one method. A module
of functions can only be monkey-patched, which is not a supported interface and breaks on any
internal change. Grouping also gives the behaviour a name, a place for shared configuration, and
one import instead of six.

**Shape:** shared state or configuration → a regular class holding it. Grouping for namespacing
with no shared state → still a class, with `@classmethod`/`@staticmethod`, or a small frozen
dataclass carrying the config. Expose a module-level convenience function only as a thin wrapper
over the class, never as the implementation.

**Django first.** Where the framework already owns the grouping, use it rather than inventing a
class: a `QuerySet`/`Manager` method instead of a function taking a queryset, a model method or
property instead of a function taking an instance, a `Form`/`Serializer` method instead of a free
validation function, a `TemplateView` method instead of a helper called by a view.

**Django standards.** Where code lives in a Django codebase, and when a new abstraction is worth
adding, is set out in [`docs/contributing/standards/django.md`](docs/contributing/standards/django.md).

**Exceptions — narrow, and stated rather than assumed.** A genuinely standalone pure function with
no siblings. Framework-dictated module shapes: `conftest.py` fixtures, migrations, `urls.py`,
`apps.py`, decorator-registered template tags and filters, signal receivers, management-command
entry points. Factory functions that return the class. A module of independent utilities that
genuinely share no subject.

**This does not license abstraction.** Article III still holds: one class grouping today's
behaviour is the goal, not a base class, a registry, or a hierarchy built for a second
implementation that does not exist. Grouping related functions is organisation; adding a layer
between the caller and the work is not.

## Project articles

### Article XI — Components are the public API

Components are named after their domain role, not their implementation or any external design
system, and their attributes are the only supported way to customize them. Raw utility classes
must not appear in templates that demonstrate one of this package's own components. A
daisy-cotton component is configured the way daisy-cotton documents, which for a few options is
a class. Where a consumer needs more control than the attributes give, the answer is a template
override, not a wider attribute surface.

Reusable template markup is expressed as a Cotton component, never as an `{% include %}` partial.
Genuinely one-off markup unique to a single view is exempt.

The components the package owns live under `mvp/templates/cotton/mvp/`, are reached as
`<c-mvp.…>`, and are named in lowercase-kebab form after their domain role. The icon is the one
exception: it stays at `cotton/icon.html` because it replaces daisy-cotton's plain icon by
sitting at the same name. The app shell is the other: its components live under
`mvp/templates/cotton/app/` and are reached as `<c-app.…>`, the names of the `app.*` blocks
that draw them. Basic daisyUI components come from daisy-cotton and are not written
again in this package.

### Article XII — Configuration-driven layout

Layout and behavior are controlled through `settings.MVP_CONFIG` and component attributes, in that
resolution order: component attribute, then `MVP_CONFIG`, then the package default. Python-level
configuration is reserved for structural concerns. Where a component attribute or a slot override
is sufficient, it is the required mechanism.

### Article XIII — Rendered markup is a contract

Components render valid, semantic HTML and are accessible by default: keyboard-navigable where
relevant, with ARIA attributes where the markup alone does not convey the role. A change to markup
structure updates or adds a test asserting the rendered contract. `tests/test_components/` proves
every packaged component renders. That is the floor, not a substitute for per-component tests.

### Article XIV — Browser tests are the exception

End-to-end tests using pytest-playwright are reserved for behavior that genuinely requires a real
browser. Anything expressible with the Django test client or a rendered-template assertion is
written that way instead. A browser test that duplicates a template assertion is removed, not kept
for confidence.

### Article XV — The shipped front-end assets are build artifacts

Two committed build outputs ship inside the package so that consumers need no build tooling:

- `mvp/static/css/django-mvp.css` and its brotli sibling, built by `mvp_tailwind build --minify`
  from `assets/tailwind.css` and the stylesheets of the demo's installed apps, through
  `invoke build-stylesheet`.
- `mvp/static/js/django-mvp.js`, built from `assets/js/index.js` by `invoke build-js`.

Both are rebuilt and committed on the branch that changes their inputs.

**Nothing executable is fetched from a third party at page load.** The runtime the components are
written against is bundled into the JavaScript artifact rather than pulled from a CDN: Alpine with
its persist plugin, htmx, and theme-change. A project's front end therefore has no
external origin to depend on. The bundle is not configurable. These libraries are what the shipped
markup requires, and a project extends it from its own base template rather than replacing it.

The two artifacts differ in how far a machine can police them, which decides what CI can be asked
to prove:

- The **stylesheet** build is non-deterministic. An identical toolchain produces different bytes on
  consecutive runs, so no byte comparison is possible. The `Stylesheet` workflow proves only that
  the CSS still compiles, and keeping the committed artifact current is an author and reviewer
  responsibility.
- The **JavaScript** bundle is byte-reproducible. esbuild against the pinned lockfile produces
  identical output every run, so drift here can be caught by rebuilding and comparing rather than
  trusted to the author.

### Article XVI — Compatibility

The package is pre-1.0 and says so in the README. Import paths and component APIs may change
between minor versions, and every such change is recorded in the CHANGELOG. Default behavior stays
stable across patch releases. Supported versions are the currently-supported Django releases and
Python 3.12 or later; dropping either is a minor-version change with a CHANGELOG entry.

### Article XVII — One corpus, and a map over it

`docs/` is the documentation. Any public surface is described in exactly one place there,
whoever is reading: a person following a guide and a coding assistant answering a question get
the same page, so a correction lands once and reaches both. A stale claim on a page is a defect
of the same class as a stale docstring, and it is fixed in the pull request that made it stale.

`skills/django-mvp/SKILL.md` is a map over `docs/` — what to get right first, a quickstart, and a
routing table naming the page that answers each kind of question. It carries no reference material
of its own. A second copy of a fact is a second thing to keep true, and the copy that drifts is
always the one nobody happened to be reading. This repository kept two hand-written corpora until
0.23 and paid for it twice over: the same eleven wrong claims were found, months apart, in each.

**A change to the public surface updates the documentation in the same pull request.** Public
surface means a setting or an `MVP_CONFIG` key, a component or one of its attributes, a template
block, a view class or any of its documented attributes and hooks, a management command, a
template tag, an error handler, or what the shipped stylesheet covers. Adding, renaming, removing
or changing the default of any of those leaves the work unfinished until the page describing it
says so. This sits beside the README and changelog obligation in Article VI and is checked the
same way, at review.

**Pages are written to be cheap to read.** A page is reached by someone who already has a
question, and is often loaded whole into a context window that has other work to do. Prefer a
table to a paragraph, one worked example to three, and the shortest snippet that carries the idea.

**Never document a promise.** The documentation describes what the code does now, never what a
roadmap item, a deprecation notice or a changelog entry says will happen. This rule exists because
four places in this repository spent six minor releases telling readers that the legacy
`has_<action>_permission` flags had been removed, on the strength of a changelog entry announcing
it. They had not been. An announced change that has not been carried out is documented as the
behaviour that ships.

**The documentation is about using the package.** Material about working *on* this repository
belongs in `CONTRIBUTING.md`, `AGENTS.md` and `.github/skills/` instead, apart from the
contributor standards under `docs/contributing/`.

### Article XVIII — Views forward component attributes as a dict

Where a view renders a packaged component and a project needs to change how that component looks,
the view exposes one dict attribute, named `<thing>_attrs`, handed to the component with
`:attrs="…"`. It never grows a separate class attribute per component attribute. That surface
scales with the number of components a view renders multiplied by the attributes each one accepts,
and every entry is a public name to document, test and support indefinitely.

The dict is a pass-through, not a translation layer. Its keys are the component's own attribute
names, the view does not validate them, and setting it replaces the package default rather than
merging into it, so a subclass reads as the complete set of attributes the component will receive.

A view attribute outside the dict is for something the view itself decides: whether a section
renders at all, what it collects, a limit applied before rendering. Presentation of a component
the view already owns belongs in the dict.

## Quality bar

Read at planning and at review; applies to every change.

- Test coverage meets the floors in `docs/contributing/standards/testing.md`, set in `codecov.yml`.
- Every public API change updates the README and the `docs/` page describing it, and adds a `changelog.d/` entry, in the same pull request.
- `ruff check`, `ruff format --check`, `mypy` and `deptry` pass.
- The package builds and its metadata is valid, and the README renders on the package index.

`djlint` is configured in `pyproject.toml` and can be run over `mvp/templates`, but it is
deliberately **not** a gate yet: it currently reports misfires against Cotton's `<c-vars>` syntax
that need ignore rules first. Do not cite it as an enforced standard until it runs in CI.

## Non-negotiables

- One pull request per feature. Sam merges; nothing else merges the default branch.
- Nothing pushes to the default branch outside a pull request, releases included.
- Automation commits under the `django-mvp-bot` identity, never a human token.
- Machine verification (tests, build, lint) gates every stage exit. No judgement call overrides a
  red gate.

---

**Version**: 5.3.2 | **Ratified**: 2026-01-05 | **Last Amended**: 2027-01-02
