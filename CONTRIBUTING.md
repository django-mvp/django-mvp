# Contributing to Django MVP

Thank you for your interest in contributing to Django MVP! This guide will help you get started.

## Core Principles

This project follows the rules in [CONSTITUTION.md](CONSTITUTION.md). Please read it before contributing,
together with the two standards it makes binding:

- [Testing standards](docs/contributing/standards/testing.md): what gets a test and what does not,
  the test-first cycle, test structure and fixtures, and the coverage floors.
- [Code documentation standards](docs/contributing/standards/code-documentation.md): docstrings,
  component annotations and comments.
- [Django standards](docs/contributing/standards/django.md): where code lives, and when a new
  abstraction is worth adding.

## What we accept

**Welcome straight away:**

- A fix for a bug, where the package doesn't do what its documentation or a specification says. Include a test that fails without the fix.
- A correction to the documentation.
- A fix to a clear UI bug, such as an overflow, a clipped or hidden element or broken alignment.

**Needs an approved issue first.** A new or changed setting, view attribute, component attribute, slot, template block or registration option, or any change to how something is meant to behave. Open an issue, then wait for a maintainer to add the `ready` label before you write code. Most requests like this are declined, to keep the package small.

django-mvp configures the brand and theme, navigation and menus, the layout regions (sidebar, navbar and secondary sidebar), search, and the base view classes with their declarative per-page attributes (title, eyebrow, lead, actions, width, breadcrumbs, info, and the list toolbar and filters). Anything finer belongs to your project: override the Cotton component in your project's `templates/` and keep its attributes, subclass the view, or bring your own CSS. This is the "Configuration before customization" principle in the [README](README.md#scope--philosophy). [Layout](docs/layout.md), [Views](docs/views.md) and [Components](docs/components.md) show how to override each.

**Improvements.** A change that leaves the public surface and the output identical, and passes the existing tests unedited, is welcome as part of a fix. On its own it needs an issue first. If a project using the package would notice the change, it counts as a behaviour change.

**Not accepted:**

- Refactors with no linked issue.
- Options that serve a single project.

**Why an issue or pull request may be closed:**

- It is already fixed on `main`.
- It duplicates another.
- It can't be reproduced on `main`.
- The project can handle it by overriding or subclassing.
- A question went unanswered for 30 days.

## Development Setup

1. Clone the repository
2. Install dependencies with [uv](https://docs.astral.sh/uv/):

   ```bash
   uv sync
   ```

3. Run tests to verify setup:

   ```bash
   uv run pytest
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
uv run pytest -m "not e2e"    # everything else, which is quicker
```

### Front-end builds

The stylesheet (`mvp/static/css/django-mvp.css`) and the script bundle
(`mvp/static/js/django-mvp.js`) are committed build outputs. Rebuild them after a change to
a template's classes or to `assets/`, and commit the result. The scripts call a plain
`python`, so run them through `uv run`, which finds the project's environment and works on a
system that ships only `python3`:

```bash
npm ci                             # once, and after package-lock.json changes
uv run npm run build:css:prod      # the stylesheet
uv run npm run build:js:prod       # the script bundle
uv run invoke build-stylesheet  # the stylesheet and its compressed copy
```

`uv run npm run watch:css` and `uv run npm run watch:js` rebuild on every save while you work.

## Testing Requirements

### Cotton Component Testing

All Cotton components MUST be tested using the following pattern:

```python
def test_my_component(cotton_render_soup):
    """Test component rendering."""
    # The component name is its tag without the `c-`, in dotted notation
    soup = cotton_render_soup("card.header", title="Quarterly report")

    assert soup.select_one("[class~='card']") is not None
```

**Important:**

- Use the `cotton_render`, `cotton_render_soup`, `cotton_render_string` and
  `cotton_render_string_soup` fixtures this package ships - NOT `Template()` or
  `render_to_string()`. The `_soup` variants need `beautifulsoup4` in your test
  dependencies.
- Use **dotted notation** for component names: `"card.header"` for `<c-card.header>`, not
  `"card/header"`
- Test with c-vars, slots, and edge cases (missing optional vars, etc.)

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=mvp

# Run specific test file
uv run pytest tests/test_components/test_app_header.py

# Run with verbose output
uv run pytest -xvs
```

## Code Quality

Before submitting a pull request:

1. **Run tests:**

   ```bash
   uv run pytest
   ```

2. **Run linting:**

   ```bash
   uv run ruff check .
   ```

3. **Format code:**

   ```bash
   uv run ruff format .
   ```

4. **Format templates:**

   ```bash
   uv run djlint mvp/templates --reformat
   ```

## Pull Request Process

1. Create a feature branch from `main`
2. Write a failing test for the behaviour, then the code that makes it pass
3. Update documentation
4. Run all quality checks
5. Submit PR with:
   - Clear description of changes
   - Link to any related issues
   - Confirmation that tests pass
   - Note any breaking changes

## Component Development

Before building a new component, check that it belongs in this package at all. The test is
repeat use: would a second, unrelated project want this? Components that pass, and that the
maintainers agree on, live here. Specialized or advanced ones belong in a package of their
own — Cotton resolves components from any installed app, so a separate component pack needs no
registration and drops straight in alongside these.

When creating or modifying Cotton components:

1. **Use snake_case for filenames:** `data_field.html`, `page/title/index.html`
2. **Annotate the component** with its `@description`, `@prop` and `@slot` lines, as the
   code documentation standards describe
3. **Provide default values** for optional c-vars
4. **Use semantic HTML** with appropriate ARIA attributes
5. **Test the markup the component publishes:** its element, classes, attributes and slots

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

## Questions?

- Check the [constitution](CONSTITUTION.md) for project rules
- Read the *Scope & philosophy* section of the [README](README.md) for what belongs here
- See [GOALS.md](GOALS.md) for the directions the package is working toward
- Review existing components and tests for examples
- Open an issue for discussion

Thank you for contributing!

## Recording a change

Record each change as a file in `changelog.d/` instead of editing `CHANGELOG.md`. Run `uvx scriv create` (the `[tool.scriv]` settings are in `pyproject.toml`), or add the file by hand: a Markdown file with a `### Added`, `### Changed`, `### Deprecated`, `### Removed`, `### Fixed` or `### Security` heading and one bullet for the change. The release collects the files into `CHANGELOG.md`.
