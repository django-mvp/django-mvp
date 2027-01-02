# AGENTS.md — Agent Configuration for django-mvp

<!-- Thin index only. Details live in the pointed-to files. -->

django-mvp is a package that gets a Django project to a working product quickly: a
settings-configurable application shell, a library of override-able Cotton components, and
enhanced class-based views with search, ordering and pagination. Components are the public
API and template overrides are the primary extension point — see `CONTEXT.md` for the
vocabulary this repository uses.

## If you are a coding agent working on a change

Read in this order, and only as far as the task needs:

1. [`CONTRIBUTING.md`](CONTRIBUTING.md): *What we accept* and *What a pull request carries*.
   They decide whether the change should be made at all.
2. The issue you are working from. Stay inside it.
3. [`CONTEXT.md`](CONTEXT.md) for the vocabulary, and the ADRs in `docs/adr/` that touch the
   area.
4. [`CONSTITUTION.md`](CONSTITUTION.md) and the standard for the code you are changing, under
   `docs/contributing/standards/`.
5. The `docs/` page that describes the surface you are changing. For demo pages and the demo's
   sidebar, `.github/skills/demo-views/` and `.github/skills/sidebar-menu/`.

Rules:

- Work only from an issue labelled `ready`, unless the change is on CONTRIBUTING's "welcome
  straight away" list. Without one, stop and say what issue is needed.
- Change nothing the issue does not ask for: no renames, reformatting or cleanup in passing.
- Don't edit `.github/`, `GOALS.md`, `CONSTITUTION.md` or dependency versions in
  `pyproject.toml` unless the issue asks for it.
- Never edit the built stylesheet or script bundle by hand; rebuild them.
- Write a failing test first, and update the `docs/` page and add a `changelog.d/` entry in the
  same change.
- Name only functions, settings, attributes and files that exist on `main`. Check before you
  write them into code, docs or a pull request description.
- Run every check in CONTRIBUTING's
  [*Before you open a pull request*](CONTRIBUTING.md#before-you-open-a-pull-request), and report
  in the pull request what you ran and what you could not run.

## Stack & commands

- **Stack:** Python 3.12+ / Django 5.2+, uv-managed (hatchling build backend). Tailwind CSS v4 + DaisyUI 5 for the
  shipped stylesheet (Node, via npm).
- **Setup, checks and front-end builds:** [`CONTRIBUTING.md`](CONTRIBUTING.md#development-setup).
- **Bump the version:** `uv version` — never edit `pyproject.toml` alone, because `uv.lock`
  records this package's own version too
- **Everything before a release pull request:** `uv run invoke prerelease`

## Agent skills

### Issue tracker

GitHub issues via `gh` CLI; external PRs are a triage surface. See `docs/agents/issue-tracker.md`.

### Triage labels

The five triage labels use their default names, and `ready` marks an approved change. See
`docs/agents/triage-labels.md`.

### Domain docs

Single-context layout with `CONTEXT.md` at root and `docs/adr/` for ADRs. See `docs/agents/domain.md`.

### CI checks

Required status checks on the default branch (exact names):

- `call-build / Code Quality`
- `call-build / Security Scan`
- `call-build / Build Package`
- `call-tests / Test Python 3.12, Django 5.2`
- `call-tests / Test Python 3.12, Django 6.0`
- `call-tests / Test Python 3.13, Django 5.2`
- `call-tests / Test Python 3.13, Django 6.0`
- `call-tests / Test Python 3.12, Django 6.1`
- `call-tests / Test Python 3.13, Django 6.1`

Both workflows call reusable workflows from `django-mvp/shared`, pinned to a release tag, which
is why the check names carry the `call-build` / `call-tests` prefix. Neither has a paths filter
on `pull_request`: a path-filtered check never reports on an out-of-scope pull request, and a
required check that never reports blocks the merge.

`Stylesheet` is a repo-native check that proves the CSS still compiles. It is deliberately not
required, because the Tailwind build is non-deterministic and cannot be byte-compared.

## Releases

Releases go through the shared flow, not a local task:

1. Run `uv run invoke prerelease` on a branch, commit the rebuilt stylesheet, and merge that pull request.
2. Run the **Prepare Release** workflow with a bump level. It opens a pull request carrying the
   version bump and the CHANGELOG section.
3. Merging that pull request tags the release and publishes to PyPI.

Nothing pushes to the default branch outside a pull request.

## Specifications

Each specified feature has a `specs/NNN-slug/` directory, written by the maintainers before the
feature is built. A change to specified behaviour updates that feature's `spec.md` in the same
pull request. Writing a new specification is not part of an outside contribution.
