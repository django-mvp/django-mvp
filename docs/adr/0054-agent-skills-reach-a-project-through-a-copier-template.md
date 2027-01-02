# 0054 — Agent skills reach a project through a copier template

**Status:** accepted.

**Date:** 2027-01-02

## Context

django-mvp ships one skill for coding agents, [`skills/django-mvp/SKILL.md`](../../skills/django-mvp/SKILL.md).
It is a map over the documentation: the decisions to get right first, a quickstart, and a table
naming the page that answers each kind of question. The README tells a developer to copy it into
wherever their agent loads skills from. None of the other django-mvp packages ships a skill.

Copying by hand has three costs. A copied skill never changes again, so it falls behind the
package. It links to `blob/main/docs/…`, so a project on an older release is sent to documentation
for a newer one. And an agent working in a project that also uses django-mvp-forms, django-mvp-tables
or django-mvp-accounts gets nothing for those packages.

A developer should be able to install skills for the packages their project uses, in the folder
their agent reads, and bring them up to date with one command.

Two facts about the tools shape the answer:

- **Copier versions a template by its repository's git tags.** `copier update` moves a project
  from the tag recorded in its answers file to the newest tag, replaying the template's change
  since then and merging it with local edits. Copier's documentation recommends one template per
  repository for this reason: tags belong to the whole repository.
- **Agents read skills from different folders.** Each skill is a folder holding a `SKILL.md` whose
  front matter has a `name` (lowercase letters, digits and hyphens, matching the folder) and a
  `description`. Claude Code reads `.claude/skills/`. Codex reads `.agents/skills/`. GitHub Copilot
  reads `.github/skills/`.

## Decision

### A template repository of its own

The skills are a copier template in their own public repository,
[django-mvp/django-mvp-skills](https://github.com/django-mvp/django-mvp-skills). A project
applies it beside whatever template it was generated from, with its own answers file:

```bash
copier copy gh:django-mvp/django-mvp-skills .
copier update -a .copier-answers.django-mvp-skills.yml
```

Copier supports several templates in one project as long as each records its answers in a
different file. This was checked by applying a test template beside a second copier template in
the same project and updating each one separately.

The places that already exist do not fit:

- **django-mvp itself.** The template's tags would be django-mvp's release tags, so a fix to the
  django-mvp-forms skill would wait for a django-mvp release, and every `copier update` would clone
  the whole package repository.
- **django-mvp/shared.** It carries the development standard for the package repositories, not
  anything a project using the packages installs.
- **django-mvp/django-mvp-cookiecutter.** It generates a package once and, being cookiecutter,
  has no update.

### Each package writes its own skill

A package's skill lives in that package's repository at `skills/<distribution-name>/SKILL.md`,
next to the documentation it points into, as django-mvp's does now. It changes in the same pull
request as the code and documentation it describes. The template repository holds copies and
never edits them.

### One skill per package, with django-mvp as the core

Each package has one skill, named after its distribution: `django-mvp`, `django-mvp-forms`,
`django-mvp-tables` and so on. The `django-mvp` skill is the core and is always installed: it covers
the shell, the components, the views and menus, and the settings every other package assumes. A
package's skill covers only what that package adds, and names the `django-mvp` skill for the rest
rather than repeating it. One combined skill would load every package's rules into the agent's
context whether the project uses them or not.

### Layout

In the template repository:

```text
copier.yml
packages.toml        # each package, and the release its skill is copied from
scripts/sync.py      # copies each skill at its release and pins its links
skills/<name>/SKILL.md            # the copies, written by sync.py
template/                         # what copier renders, built from skills/
tests/
```

In a project, for each agent chosen:

```text
.claude/skills/django-mvp/SKILL.md
.claude/skills/django-mvp-forms/SKILL.md
.agents/skills/django-mvp/SKILL.md
...
.copier-answers.django-mvp-skills.yml
```

Copier cannot loop over a list to render one folder several times, so `template/` holds one copy
of the skills per agent folder, each behind a condition in its folder name
(`{% if 'claude' in agents %}.claude{% endif %}/skills/…`). `sync.py` writes these copies, so
nobody keeps them in step by hand.

The template asks two questions, both multiple choice:

- **Which agents?** Claude Code, Codex and other agents that read `.agents/skills/`, and GitHub
  Copilot. The default is the first two.
- **Which packages?** Every package with a skill. django-mvp is always installed. The others
  default to off, because a skill for a package the project does not have sends the agent after
  an API that is not there.

The template never writes `AGENTS.md`: the project owns that file. The README gives the line to
add to it for an agent that reads only `AGENTS.md`.

### Package versions and skill versions

`packages.toml` names the release of each package whose skill the template carries. Until a
package has published a release containing its skill, it names the commit on `main` instead:

```toml
[packages]
django-mvp = "v0.54.0"
django-mvp-forms = "v0.12.0"
django-mvp-tables = "v0.4.1"
```

`sync.py` copies each skill from its package at that tag or commit and rewrites every
`https://github.com/django-mvp/<package>/blob/main/` link to point at it, so the agent reads the
documentation for the release the skill was written against, not whatever is on main. It adds one
line under each skill's heading naming that release.

The template is released with its own semantic version. A release that moves any package to a
newer release is a minor version. A fix to the template alone is a patch. Its changelog lists the
package releases each version carries.

A project normally wants the newest skills, and its dependencies follow. A project held on an
older release of a package can stay on the template version that carries it with
`copier update --vcs-ref <tag>`, and the changelog says which tag that is.

### How `copier update` keeps a project current

The skill folders the template writes belong to the template. `copier update` replaces them,
adds skills for packages newly chosen or newly supported, and removes the files of a package or
agent the project no longer chooses. Both behaviours were checked. A project's own skills go in
folders of their own names, which copier never touches. A local edit to a template skill is
merged like any other: usually it survives, and where the template changed the same lines it
becomes a conflict to resolve by hand. So a project changes a template skill upstream, in the
package, rather than locally.

The template's tests render every combination of agents and packages into a temporary project
and check that each `SKILL.md` has front matter whose `name` matches its folder, that no link
points at `blob/main`, and that a project copied from the previous tag updates to the current one
cleanly.

## Consequences

- A developer installs skills for exactly the packages and agents they use, and one command
  brings them current.
- A skill describes a known release and links to that release's documentation.
- Each package takes on a `skills/` folder, kept current in the same way as its documentation.
- A new package release reaches projects only after the template is released with it. A
  scheduled workflow in the template repository can open that pull request when a package
  publishes a release; until it exists, the template is released by hand.
- The README's instruction to copy `skills/django-mvp/SKILL.md` by hand is replaced by the
  `copier copy` command once the template is published.

## Revisit if

Agents settle on one skills folder, which would remove the per-agent copies, or Python packaging
gains a standard way for an installed package to offer skills to an agent, which would let each
skill travel with the package version the project has installed.
