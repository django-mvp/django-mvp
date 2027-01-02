# Contributing to django-mvp

This page says which changes django-mvp accepts, what a pull request has to carry, and how to
set up and check your work. It applies in the same way to a person and to a coding assistant
working for one. If you use a coding assistant, [AGENTS.md](AGENTS.md) is the short version
written for it.

## Read these first

1. The *Scope & philosophy* section of the [README](README.md#scope--philosophy): what the
   package is, what it deliberately is not, and the principles that settle a close call.
2. [GOALS.md](GOALS.md): the directions the package works toward. A new feature has to serve
   one of them.
3. This page.
4. [CONSTITUTION.md](CONSTITUTION.md): the rules every change follows, and the standards it
   makes binding: [testing](docs/contributing/standards/testing.md),
   [code documentation](docs/contributing/standards/code-documentation.md) and
   [Django](docs/contributing/standards/django.md).
5. [CONTEXT.md](CONTEXT.md): the words this repository uses for its concepts. Use them in
   issues, code and tests.

## What we accept

**Welcome straight away:**

- A fix for a bug, where the package doesn't do what its documentation or a specification says. Include a test that fails without the fix.
- A correction to the documentation.
- A fix to a clear UI bug, such as an overflow, a clipped or hidden element or broken alignment.

**Needs an approved issue first.** A new or changed setting, view attribute, component attribute, slot, template block or registration option, a new component, a new runtime dependency, or any change to how something is meant to behave. Open an issue, then wait for a maintainer to add the `ready` label before you write code. An issue waiting for that decision carries `needs-approval`. Most requests like this are declined, to keep the package small.

django-mvp configures the brand and theme, navigation and menus, the layout regions (sidebar, navbar and secondary sidebar), search, and the base view classes with their declarative per-page attributes (title, eyebrow, lead, actions, width, breadcrumbs, info, and the list toolbar and filters). Anything finer belongs to your project: override the Cotton component in your project's `templates/` and keep its attributes, subclass the view, or bring your own CSS. This is the "Configuration before customization" principle in the [README](README.md#scope--philosophy). [Layout](docs/layout.md), [Views](docs/views.md) and [Components](docs/components.md) show how to override each.

**Improvements.** A change that leaves the public surface and the output identical, and passes the existing tests unedited, is welcome as part of a fix. On its own it needs an issue first. If a project using the package would notice the change, it counts as a behaviour change.

**Not accepted:**

- A feature that serves none of the goals in [GOALS.md](GOALS.md), or that the README lists as
  out of scope. Publish it as a package of its own: Cotton finds components in any installed
  app, so a component pack needs no registration.
- A new setting, `MVP_CONFIG` key, view attribute or component attribute with no issue
  labelled `ready`.
- Refactors, renames, reformatting or reordering with no linked issue, including ones made in
  passing inside another change.
- Options that serve a single project.
- Hand edits to `mvp/static/css/django-mvp.css` or `mvp/static/js/django-mvp.js`. Both are
  built; change their inputs and rebuild (see [Front-end builds](#front-end-builds)).
- Changes to the CI workflows. They call shared workflows from
  [django-mvp/shared](https://github.com/django-mvp/shared); raise CI changes there.
- Dependency version bumps. Dependabot opens these.

**Why an issue or pull request may be closed:**

- It is already fixed on `main`.
- It duplicates another.
- It can't be reproduced on `main`.
- The project can handle it by overriding or subclassing.
- A question went unanswered for 30 days.

## What a pull request carries

- **A linked issue** (`Closes https://github.com/django-mvp/django-mvp/issues/…`) for anything
  outside the "welcome straight away" list, labelled `ready`.
- **One change.** Unrelated fixes go in separate pull requests. If the change grows past about
  400 lines of hand-written code, not counting tests, built assets and lock files, say so on the
  issue before you go on; it will usually be split.
- **A test** that fails without the change, written to the
  [testing standards](docs/contributing/standards/testing.md). Documentation-only changes need
  none.
- **The documentation, in the same pull request.** A change to a setting, component, attribute,
  template block, view, management command or template tag updates the `docs/` page that
  describes it (Article XVII of the [constitution](CONSTITUTION.md)).
- **A changelog entry** in `changelog.d/` (see [Recording a change](#recording-a-change)).
- **Rebuilt assets**, if you changed a template's classes or anything under `assets/`.
- **A description in your own words:** the problem, what changes for someone using the
  package, and how you checked it. Say what you could not check.
- **Passing checks**, run locally (see [Before you open a pull request](#before-you-open-a-pull-request)).

Leave "Allow edits by maintainers" switched on, so a maintainer can finish small fixes on your
branch. Keep no more than three pull requests open at once until the first has been reviewed.

## Code written with AI tools

Pull requests written with the help of a coding assistant are reviewed like any other, against
the same rules. You don't need to label them. You are the author, so before you open one:

- Read and understand every line of the change.
- Run the checks yourself, and report only results you have seen.
- Check that every function, setting, attribute and file the description or the docs name
  exists on `main`. A pull request that describes code that doesn't exist, or tests that weren't
  run, is closed.
- Don't request an automated AI review on the pull request. Run such tools on your own branch
  first if you want to.

## Development setup

1. Fork and clone the repository.
2. Install dependencies with [uv](https://docs.astral.sh/uv/):

   ```bash
   uv sync
   ```

3. Run the quick test suite to check the setup:

   ```bash
   uv run pytest -m "not e2e and not slow"
   ```

### Run the demo

The repository holds a demo project that shows every page and component. Create its
database, fill it with example records and the sign-in accounts, then start it:

```bash
uv run python manage.py migrate
uv run python manage.py generate_dummy_data
uv run python manage.py seed_accounts
uv run python manage.py runserver
```

`seed_accounts` prints the accounts it creates: `regular.user`, `staff.user` and
`super.user`, each with the password `password`. The staff and superuser accounts see the
edit and delete buttons the regular one does not. The demo opens its create, update and
delete pages to everyone so they can be browsed; a project's own pages do not
(see [Who can reach these pages](docs/views.md#who-can-reach-these-pages)).

### Browser tests

Tests that drive a real browser are marked `e2e`. They are **skipped, and the run still
reports green,** until the browser is installed, so a contributor who has not installed it
has not run them:

```bash
uv run playwright install chromium
uv run pytest -m e2e          # only the browser tests
```

### Front-end builds

The stylesheet (`mvp/static/css/django-mvp.css`, with its compressed copy) and the script
bundle (`mvp/static/js/django-mvp.js`) are committed build outputs. Rebuild them after a
change to a template's classes or to `assets/`, and commit the result:

```bash
npm ci                              # once, and after package-lock.json changes
uv run invoke build-stylesheet      # the stylesheet and its compressed copy
uv run invoke build-js              # the script bundle
```

`uv run npm run watch:css` and `uv run npm run watch:js` rebuild on every save while you work.
The scripts call a plain `python`, so run them through `uv run`, which finds the project's
environment.

## Before you open a pull request

Run these from the repository root. All of them run in CI on every pull request.

```bash
uv run pytest                   # the full suite; install the browser first (see above)
uv run ruff check .
uv run ruff format --check .
uv run mypy mvp
uv run deptry .
uv build
```

`uv run pytest -m "not e2e and not slow"` is the quick suite for while you work. Run the full
one before you push.

## Recording a change

Record each change as a file in `changelog.d/` instead of editing `CHANGELOG.md`. Run `uvx scriv create` (the `[tool.scriv]` settings are in `pyproject.toml`), or add the file by hand: a Markdown file with a `### Added`, `### Changed`, `### Deprecated`, `### Removed`, `### Fixed` or `### Security` heading and one bullet for the change. The release collects the files into `CHANGELOG.md`.

## Component development

A component belongs in this package only if a second, unrelated project would want it, and a
maintainer has agreed to it on an issue (principle 3 in the
[README](README.md#scope--philosophy)).

When creating or modifying Cotton components:

1. **Use snake_case for filenames:** `data_field.html`, `page/title/index.html`
2. **Annotate the component** with its `@description`, `@prop` and `@slot` lines, as the
   [code documentation standards](docs/contributing/standards/code-documentation.md) describe
3. **Provide default values** for optional c-vars
4. **Use semantic HTML** with appropriate ARIA attributes
5. **Test the markup the component publishes:** its element, classes, attributes and slots,
   with the Cotton fixtures the [testing standards](docs/contributing/standards/testing.md#project-additions)
   describe

### Calling daisy-cotton components

Every call a template in this package makes to a daisy-cotton component passes `only`.

A daisy-cotton component can declare an attribute with no default. When the caller does not
pass that attribute, the component reads a page variable of the same name. A page that has a
variable called `text` or `icon` would then show its value inside the component. `only` stops
this: the component sees only the attributes the call passes.

Content you put inside the component still works as usual. What sits between the tags, and
what you place in a named slot, is rendered with the page's variables.

```html
<c-menu.title only>{{ section_name }}</c-menu.title>
```

Here `section_name` comes from the page and is shown. A page variable called `text` is not
picked up, because the call passes `only`.

## Questions

Open an issue. Say what you are trying to do and what you have already read.
