# FS-004 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/024-formset-pages/decisions.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/025-multiple-related-sets/decisions.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/024-formset-pages/data-model.md

The two parts below are kept whole. Decision numbers (D1, D2, …) restart in each part, and so do
the research numbers they cite: a D or R number inside a part means that part's own entry, and
"single-set" means the first part. Both parts belong to FS-004. The data model is not restored;
what it said that the code no longer does is under "Where the code differs".

## Pages with one set of related rows (single-set)

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking. The
spec stands alone; this file explains why it says what it says.

### D1 — The feature owns the view, not only the rendering

**Ambiguous because** the roadmap item lists rendering first and the parent-and-rows case second,
which reads as a template feature with a note attached.

**Chosen**: the feature packages a configured view as well as the rendering components.

**Why defensible**: the package's whole model-to-pages story is view configuration. A developer
reaches a working create page by configuring `MVPCreateView`, not by assembling templates. A
formset feature that stopped at rendering would leave that developer writing the one piece the
package exists to remove — building the formset, validating it against the parent, and saving the
two in the right order inside a transaction. The tracking issue asks for a page that behaves "the
way the single-form pages already do", and the single-form pages are views.

**ADR:** docs/adr/0002-formset-rendering-is-generic-the-configured-view-is-not.md — graduated with D2 and D3; the split between generic rendering and a narrow configured view is the feature's public shape.

### D2 — Rendering is generic, the view is not

**Ambiguous because** the same item asks both for "a form page that renders a formset" (any
formset) and for "a parent object edited alongside its related rows" (one specific shape).

**Chosen**: the rendering component takes any formset and works anywhere the packaged form
components work. The configured view covers a parent with one related set.

**Why defensible**: the two halves have different reasons to exist. Rendering is generic because a
formset is a formset — presentation does not care whether a parent exists. The view is specific
because its value is the decision it makes for the developer, and that decision (validate together,
save atomically, attach rows to a parent that may not exist yet) only has content in the
parent-and-rows case. A standalone formset needs no such decision: it goes on the existing form
view and is saved by the developer's own `form_valid`. Packaging a second view for it would be
machinery with no problem behind it.

**ADR:** docs/adr/0002-formset-rendering-is-generic-the-configured-view-is-not.md

### D3 — One related set, not many

**Ambiguous because** nothing in the issue or the roadmap says how many related sets a page may
have, and real pages sometimes have two.

**Chosen**: the configured view packages exactly one. Two remain buildable by composing the
rendering components.

**Why defensible**: designing a collection API — how sets are named, ordered, validated against
each other, and reported in errors — against a case that has not appeared is the kind of
speculative generality Article III forbids. The single-set case is what both the roadmap and the
issue describe. Widening later is additive and cheap; narrowing a shipped collection API is not.
Sam agreed the boundary at intake in these terms: start simple, revisit when there is a case.

**ADR:** docs/adr/0002-formset-rendering-is-generic-the-configured-view-is-not.md

### D4 — Deletion is deferred to submission

**Ambiguous because** "remove a row" has two coherent readings for a row that already exists: take
it out of the database now, or mark it and act on submission.

**Chosen**: mark and act on submission. An unsaved row is simply dropped from the page and the
management form's count adjusted.

**Why defensible**: this is what Django's own formset machinery is built for — `can_delete` puts a
deletion flag on each row precisely so the decision travels with the submission — and it is what
every established dynamic-formset implementation does. It also keeps the page one thing. Deleting
on click would make a page that otherwise commits nothing until submit start issuing destructive
requests mid-edit, with no undo, and would break the guarantee the whole feature rests on: one
submission, all or nothing. Sam's instruction at intake was to follow standard practice, and this
is what standard practice is.

**ADR:** docs/adr/0004-row-removal-uses-the-delete-flag-and-never-reindexes.md — graduated with D11 and D18.

### D5 — django-crispy-forms and crispy-tailwind become declared dependencies

**Ambiguous because** roadmap item R12 frames the packaged form rendering's reliance on
django-crispy-forms as a defect to be removed, with form pages falling back to "a reduced but
working level of polish" when it is absent. Read that way, this feature would have had to render
formsets without it.

**Chosen**: declare both distributions as runtime dependencies. `c-form.render` loads
`crispy_forms_tags` and `tailwind_filters`, which come from django-crispy-forms and crispy-tailwind
respectively, so both are needed for the template as written.

**Why defensible**: Sam's ruling at intake, and the reasoning holds independently. The package has
called into crispy since form rendering existed. What was wrong was the metadata, not the design —
a project that installs django-mvp as documented and renders a form gets a template error today,
and no amount of guarding makes an undeclared dependency correct. Article VII asks for a stated
justification for a new runtime dependency, and the justification is that this is not a new
dependency, only a newly honest one.

**Consequence for R12**: its first deliverable is now wrong for the form half. R12 keeps the
list-page case, the unguarded module-level import in a view module, and the documented-but-absent
form renderer setting. The roadmap text needs the corresponding correction, and this feature is
where the supersession is recorded.

**ADR:** docs/adr/0006-crispy-forms-is-a-runtime-dependency.md

### D6 — Atomicity is a requirement, not a database assumption

**Ambiguous because** a spec can treat "the parent and its rows save together" as something the
database provides rather than something the feature must arrange.

**Chosen**: FR-011 states it as a requirement on the feature, and SC-006 measures it.

**Why defensible**: it does not happen by itself. A view that saves the parent, then saves the
rows, produces a half-saved page the moment a row fails a database constraint — an order with no
line items, created by a user who thought they had cancelled. The page's entire premise is one
submission, and one submission that half-applies is worse than two that do not, because the user
has no way to see what happened.

**ADR:** docs/adr/0005-the-inline-view-save-path.md — graduated with D19, D25, D26 and D28 as one decision about the save path.

### D7 — No per-row permission surface

**Ambiguous because** a page that edits several records could plausibly ask whether the user may
edit each one.

**Chosen**: none. The page behaves for permissions exactly as the packaged single-form pages
behave.

**Why defensible**: the rows belong to the parent, and the parent's own permission check is the
question the page is already asking. A per-row model is a genuinely larger design — it needs a
policy for a row the user may read but not change, and a presentation for it — with no case behind
it in either the issue or the roadmap. Adding a permission surface speculatively is worse than
adding none, because a half-designed one reads as a guarantee.

**ADR:** none — a statement that this feature adds no permission surface. Nothing downstream inherits a rule from an absence.

### D8 — The worked example lives against the demo application

**Ambiguous because** the package ships no models of its own, so a model-to-page example has
nothing to be written against inside the package.

**Chosen**: the demo application, as with the package's other model-to-pages documentation.

**Why defensible**: it is the existing convention, the demo models already carry the relationships
this feature needs, and Article IX explicitly extends the data-model conventions to `demo/`. An
example against invented models in prose cannot be executed, and an example that cannot be executed
is the documentation failure R20 exists to fix.

**ADR:** none — local to this feature's documentation; which demo models illustrate a page constrains nothing.

### D9 — Rulings inherited from the roadmap decomposition, and the one that was reversed

Two decisions were made when roadmap item R8 was broken down into issues, before this spec existed.

**Carried forward.** Adding and removing rows uses Alpine, not hand-written JavaScript. The
packaged base template already loads Alpine 3 and its sort plugin, and the form component already
carries an Alpine root, so the mechanism is present and a second one would be a second thing to
maintain. This is a constraint on the plan rather than on the requirements, which is why it appears
here and in the spec's assumptions rather than as a functional requirement.

**Reversed.** The decomposition recorded that django-crispy-forms would become a *guarded
integration* and that the work belonged to R12, not here. Sam reversed both at this feature's
intake: crispy-forms and crispy-tailwind become plain declared dependencies, and they are declared
in this feature. The reasoning is in D5. The earlier position is not deleted, because it explains
why R12's first deliverable is now written against a scope it no longer has.

---

*Decisions below were taken at planning. Rationale in full lives in `research.md`; this
section is the record and the ADR-verdict surface.*

**ADR:** none — a record of what the roadmap decomposition ruled and what intake reversed. The surviving half is captured in 0006.

### D10 — The packaged component renders the set, crispy renders the fields

`|crispy` accepts a formset and switches to `<pack>/uni_formset.html`, so the shortest possible
route existed. It is not taken. crispy-tailwind's formset template never renders
`formset.non_form_errors`, which would silently drop every set-level error and violate FR-018,
and its sibling error templates emit raw utility colours rather than DaisyUI classes, which
Article XI forbids in a component template.

Instead `<c-form.formset>` owns the structure — management form, rows, set-level errors, the
blank-row template, the controls — and each row's fields go through `|as_crispy_field`, which is
the same `tailwind/field.html` a single form's fields go through. That identity is what makes
SC-008 true rather than approximately true, and it means FR-016 is satisfied by a template this
repository does not own, so the first task of that story is a test proving it.

**Why defensible**: the alternative was overriding a vendored template at `tailwind/`, which
would have produced a component invisible to `test_render_all.py`, unreachable by a consumer's
`cotton/` override, and in breach of Article XI's rule that reusable markup is a Cotton component.

**ADR:** docs/adr/0003-the-packaged-component-owns-formset-structure.md

### D11 — Removal is uniform; indices are never re-numbered

Removing a row sets Django's `DELETE` flag and hides the row, whether the row is saved or not.
`TOTAL_FORMS` is incremented when a row is added and never decremented.

Django already separates the two cases: `save_new_objects` skips extra forms marked for deletion,
and `save_existing_objects` deletes the saved ones. The page therefore sets one flag and lets
Django decide what it means. Not decrementing is the load-bearing half — Django reads submitted
rows by contiguous index, so removing a row from the middle and decrementing shifts every later
row onto the wrong index.

**Why defensible**: re-indexing is the standard source of off-by-one defects in hand-written
formset pages, it requires rewriting every `name`, `id` and `for` attribute in the surviving
rows, and it buys nothing the `DELETE` flag does not already give. It also makes the invalid-
resubmit edge case fall out for free, since the removal was submitted like any other value.

**ADR:** docs/adr/0004-row-removal-uses-the-delete-flag-and-never-reindexes.md

### D12 — No new page template, and no second view for the standalone case

`form_view.html` gains a `{% block formset %}` whose default content renders `<c-form.formset>`
when a `formset` is in context. Any packaged form view that supplies one gets it rendered in the
right place, which covers US2 scenario 4 and FR-006 without a second configured view, and leaves
the US3 view with no template of its own.

A dedicated `inline_form_view.html` was written into the first draft of this plan and removed:
it carried one line and left the standalone case unsolved.

**Why defensible**: Article II. The block sits where `{% block actions %}` already sits, so the
pattern is the one the template already uses.

**ADR:** none — where a formset reaches the page is a template seam inside this feature, not a rule others follow.

### D13 — `<c-form>` learns about the formset, for one reason

`<c-form>` decides the form's `enctype` from `form_obj.is_multipart` alone. A file field on a row
would therefore submit without the multipart encoding, which is the edge case the spec names. The
component gains an optional `formset` attribute consulted in the same condition, and nothing else.

**Why defensible**: the narrowest change that closes a real defect. Widening `<c-form>` to render
the formset itself was rejected because the actions must follow the set, and the slot cannot
express that ordering.

**ADR:** none — one optional attribute on one component, sealed inside the enctype condition.

### D14 — The view lives in its own module

`mvp/views/inline.py` holds `InlineFormsetMixin`, `MVPInlineCreateView` and `MVPInlineUpdateView`;
tests mirror it at `tests/test_views/test_inline.py`. The testing standard permits either placement, so the
choice is cohesion: `mvp/views/edit.py` already carries four view classes across roughly six
hundred lines, and the parent-and-rows page is a distinct concern with its own configuration
surface. "Inline" is Django's own word for a formset bound to a parent through a foreign key.

The configuration is six class attributes for the common cases plus `get_formset_factory_kwargs()`
for everything else, rather than one attribute per Django parameter.

**Why defensible**: Article X wants related behaviour grouped on a class with an extension
point, and Article III wants no layer between the caller and the work. One mixin with hooks is
both. The mixin is not exported, matching the rule already stated in `mvp/views/__init__.py`.

**ADR:** none — module placement. The testing standard already governs where the tests go, and nothing downstream inherits the choice.

### D15 — `get_formset()` memoises, deliberately

The formset is built once per request and reused. `form_invalid` re-renders through
`get_context_data`, and constructing a second formset there would discard the bound one carrying
the user's values and its errors — the page would come back blank and FR-013 would fail.

**Why defensible**: it is a correctness requirement disguised as a performance detail, which is
why it is recorded rather than left to a developer to rediscover.

**ADR:** none — an implementation invariant of one method, recorded where whoever implements it reads it. It is a correctness note, not a constraint on future work.

### D16 — A startup system check for the crispy apps was declined

Installing the two distributions is not sufficient: Django resolves template tag libraries only
from apps in `INSTALLED_APPS`, so a consumer who installs and does not configure still meets a
`TemplateSyntaxError`. A Django system check would turn that into an actionable startup error.

It is not built. No requirement asks for it, and a check is a public surface of its own needing an
id, documentation and a CHANGELOG entry. The documented setup in README and
`docs/getting-started.md` carries the requirement instead.

**Why defensible**: Article II, and scope. If the failure recurs in the wild it is a small,
well-shaped issue of its own rather than something smuggled into this feature.

---

*Decisions below came out of the design review of the plan (2026-08-05). Three lenses ran in parallel —
spec-compliance, security, architecture — against the plan before any code existed. All three
returned `request_changes`, and every accepted finding is applied in the re-plan.*

**ADR:** none — a declined addition. An ADR records what was decided to build, and there is no surface here to abide by.

### D17 — `inline_max_num` is enforced on the server, not only in the browser

The plan passed `inline_max_num` to Django as `max_num` and had the add control stop at it.
`inlineformset_factory` defaults `validate_max=False`, so `max_num` alone rejects nothing: a view
configured for three rows would have accepted and saved a submission carrying a thousand.
`get_formset_factory_kwargs()` now sets `validate_max=True`, and bounds `absolute_max` to the cap
plus the extras rather than leaving Django's `max_num + 1000`.

The second half is the part that is easy to miss and is not about validity. `full_clean` constructs
and validates every submitted form *before* it reaches the too-many-forms check, so with the
default bound a single request can force a thousand form constructions and a thousand primary-key
lookups while holding a write transaction open. `absolute_max` is what bounds the work.

**Why defensible**: the spec's own edge case says the add control stops "rather than adding a row
the submission will reject", which assumes a rejection the design had not arranged. A cap a
consumer sets and reasonably believes binds is a design property, not a documentation one.

**ADR:** docs/adr/0005-the-inline-view-save-path.md — superseded in part by D25, which withdrew the absolute_max half; the ADR carries the settled position.

### D18 — The set carries two counters, not one

`total` is monotonic and seeds `__prefix__` and `TOTAL_FORMS`. `visible` counts rows not marked for
removal and is what the add control compares against the cap. With one counter, removing a row on a
capped set would permanently forfeit its slot — the page would refuse a replacement the submission
would happily accept, since Django tests `total_form_count() - len(deleted_forms) > max_num`.

`total` is seeded from `{{ formset.total_form_count }}`, never from the management form's DOM value.
That value is a string the server re-emits verbatim after an invalid submission, and substituting it
into cloned markup would put a user-supplied string into a new row's `name` and `id` attributes. The
template variable is an integer Django has already clamped.

**Why defensible**: D11's "never decrement" is about the index Django reads rows by, and it stays.
It was never a statement about what the add control should count, and collapsing the two into one
number is what created the defect.

**ADR:** docs/adr/0004-row-removal-uses-the-delete-flag-and-never-reindexes.md

### D19 — The success message is produced outside the transaction

`super().form_valid()` reaches `SuccessMessageMixin`, and Django's message storage is not
transactional. A flash queued inside the atomic block survives the rollback, so a request that
persisted nothing would still tell the user the record was saved. The transaction wraps the parent
save and the formset save, and nothing else; the message and the redirect follow it.

**Why defensible**: FR-011 and SC-006 are about what persists, and a lie in the interface is a
failure of the same requirement by a different route.

**ADR:** docs/adr/0005-the-inline-view-save-path.md

### D20 — The browser test lives with the components, not in a new directory

The plan created `tests/test_e2e/` and its own Constitution Check then claimed no new
`non-mirror-path` was declared. Both cannot be true. The browser test moves into
`tests/test_components/test_form_formset.py` as its own class, with the `e2e` marker and the
playwright `skipif` at class level.

The separate module had been justified as protection against a module-level `pytestmark` hiding
unit tests. The task always specified a class-level marker, which does not do that, so the module
was solving a problem the plan had already avoided. `tests/test_views/test_error.py` sets the
precedent.

Its coverage grew by one case: **removing the row that was just added**. An added row is a clone of
the `<template>` content, and cloned markup appended into a live Alpine tree is inert until it is
initialised — so its remove control can do nothing while every markup and view test stays green.
That is the one behaviour no server-side test can reach, which is the only justification Article XIV
accepts for a browser test at all.

**Why defensible**: it removes a directory, removes a conformance declaration, and repairs a false
statement in the Constitution Check, while making the remaining test cover the case that needed a
browser.

**ADR:** none — test placement, already governed by the testing standard. The reasoning belongs beside the decision, not in a standing rule.

### D21 — Two test gaps the plan had left

**A valid parent with an invalid row.** The plan tested the reverse and not this. It is the branch
`form_valid` adds: without it, the formset-validation guard could be deleted and every other test in
that story would still pass. FR-010 and the spec's edge case both name it.

**Errors on more than one row.** FR-019 and US4 scenario 3 require every affected row to carry its
own message; the task tagged with FR-019 asserted only the single-error case.

**Why defensible**: a requirement with no test that would fail if the behaviour regressed is not
delivered, whatever the task list says.

**ADR:** none — two missing tests, since written. A gap that has been closed constrains nothing.

### D22 — Three corrections to the plan's own claims

- **`docs/ROADMAP.md` R12 gets a task.** The spec's Assumptions and D5 both commit this feature to
  correcting R12's framing, and no task did it. The annotation lands in this pull request with the
  change that causes it.
- **`demo.OrderLine` needs Article IX work after all.** An earlier draft of R8 said it did not.
  Neither of its fields carries `verbose_name` or `help_text`, both are mandatory, and Article IX
  says explicitly that it applies to `demo/`. It matters beyond conformance: this is the pair the
  worked example renders, and a page demonstrating that a row's field gets the same help text as a
  single form's field cannot demonstrate it with a field that has none.
- **The dependency graph and the parallelisation note were wrong.** The story that builds the view
  asserts against rendered rows, so it depends on the story that puts rows on the page. The two
  stories that follow the component both edit the same template and cannot run concurrently. Both
  notes now name the file rather than the phase.

**ADR:** none — corrections to this feature's own planning artefacts.

### D23 — Work the review removed, and the one thing it flagged that is not ours to fix

**Removed**: a task duplicating the render-smoke floor that already enrols every packaged component
automatically; a `legend` attribute on `<c-form.formset>` with no requirement behind it, which would
have invited someone to build it; and half of the view's configuration-error surface, since
Django's own `modelform_factory` already raises a clear `ImproperlyConfigured` when neither fields
nor a form class is given. The declared-dependency test also moved out of the module about guarded
optional integrations, and now parses `pyproject.toml` rather than installed distribution metadata,
which would not have changed when the fix landed.

**Not ours to fix here**: `mvp/templates/mvp/base.html` loads Alpine and its plugins from a public
CDN at `3.x.x` with no subresource integrity, which a floating range makes impossible anyway. Anyone
who compromises that package or its CDN path runs code in every consuming project's authenticated
pages. It predates this feature and two other script tags in the same block have the same shape, so
fixing it here would be a second feature wearing this one's branch. It is named in the plan's Risks,
the Constitution Check's Article V row is qualified rather than a bare PASS, and the remedy is filed
as issue #170 — the same treatment D16 gave the declined system check.

Writing it up corrected part of the finding. Only the three Alpine tags float at `3.x.x`, which is
what makes subresource integrity impossible for them rather than merely absent. `theme-change@2.0.2`
and `bootstrap-icons@1.13.1` are pinned to exact versions and are only missing an `integrity` hash,
which is a smaller problem and a cheaper fix — the icons stylesheet even carries `crossorigin`
without the hash it exists to accompany. The issue states that split rather than repeating the
review's "same shape" aside. Checking a claim before publishing it is what caught this.

---

*Decisions below came out of the design review's **second** round (2026-08-05). The
spec-compliance lens approved; the security lens returned one verified high finding against the
round-1 remedy itself. The planned design-review rounds were used up, so the question went to Sam, who
authorised a second re-plan cycle rather than treating it as a spec failure.*

**ADR:** none — a record of work removed at review, plus a deferral now tracked as issue #170.

### D24 — This feature settles the whole of R12's undeclared-dependency deliverable, not half

**This one amends the approved spec**, which is why it is recorded here and struck through in
`spec.md` rather than quietly edited.

The spec's Assumptions reserved "the list-page dependency" for R12, on the reading that this
feature fixed only the form-rendering half. That reading was wrong on the facts. The list page and
the form page load the *same* distribution: `mvp/templates/list_view.html` loads
`crispy_forms_tags`, `mvp/templates/cotton/form/render.html` loads `crispy_forms_tags` and
`tailwind_filters`, and an exhaustive search of `mvp/templates/` finds no other third-party tag
library on either path. Declaring the distribution resolves both pages at once, so after this
feature there is no list-page half left to do.

Two further corrections ride with it. R12's "at a reduced but working level of polish" framing is
also settled, because crispy is no longer optional and there is nothing to degrade to. And the
deliverable in question is R12's **second**, not its first — the first is the general
guarded-or-declared rule, which stays.

R12 keeps the unguarded module-level import in a view module, the documented-but-absent form
renderer setting, and the check covering every optional dependency.

**Why defensible**: a roadmap item that still claims a defect the repository no longer has sends a
future feature looking for it. The original text is struck rather than deleted, because it records
why R12 was scoped the way it was.

**ADR:** none — a scope correction to roadmap item R12, recorded in docs/ROADMAP.md where a reader will meet it.

### D25 — `absolute_max` stays at Django's default; the cap is enforced by `validate_max` alone

D17 said `get_formset_factory_kwargs()` should also bound `absolute_max` to the cap plus the
extras. That half is withdrawn. It was wrong, and the design review demonstrated it against this
project's own environment rather than arguing it.

Django's `absolute_max` check reads the **raw** submitted `TOTAL_FORMS` and, unlike the
`validate_max` check beside it, does not subtract the rows marked for deletion. So a user working
inside a cap of three who adds four rows and removes two submits five forms with two `DELETE`
flags — `validate_max` passes, because 5 − 2 = 3, and a cap-derived `absolute_max` rejects it
anyway. Worse, `total_form_count()` clamps to `absolute_max`, so rows past the bound are never
constructed, never validated and never re-rendered, and what the user typed is gone: a direct
breach of FR-013. Worst, a record whose rows already exceed the cap after an import or a lowered
limit could never be brought back into compliance, because the submission that removes the surplus
is exactly the one refused.

The justification D17 gave was also false. It claimed the unbounded default lets a request force a
thousand form constructions "while holding a write transaction open". The formset is validated
**before** `transaction.atomic()` opens, so `full_clean` never runs inside a write transaction.

`validate_max=True` alone gives the enforcement the finding asked for. T021 now tests both
directions — over the cap is rejected, and within-the-cap-after-removals is accepted, which is the
test that pins this decision.

**Why defensible**: it is subtractive. The remaining ceiling is Django's own default, which every
inline formset in every Django project already carries, and the enforcement FR-026 needs is intact.

**ADR:** docs/adr/0005-the-inline-view-save-path.md

### D26 — `form_valid` never calls `super().form_valid()`

D19 moved the success message outside the transaction, which was right, but specified doing it by
calling `super().form_valid()` after the block. That re-enters `SuccessMessageMixin`, which
delegates to `ModelFormMixin.form_valid`, whose first statement is `self.object = form.save()`.
Neither `MVPCreateView` nor `MVPUpdateView` overrides it, so every inline submission would have
saved the parent a second time — outside the transaction, after the rows were written, re-running
`_save_m2m`, and firing a consuming project's `post_save` receivers twice for one user action.

`form_valid` resolves the success URL, does the two saves inside the block, queues the message with
`messages.success`, and returns the redirect itself. `MVPDeleteView.form_valid` already does
exactly this and is the house precedent. T016 now asserts the parent is saved exactly once.

**Why defensible**: the correct shape already existed in the same module. The defect came from
reaching for the inherited hook out of habit rather than reading what it does.

**ADR:** docs/adr/0005-the-inline-view-save-path.md

### D27 — Documentation drift the round-1 edits left behind

Three artefacts contradicted themselves after the first re-plan, and one instance of the standing
falsehood T005 exists to correct was missed:

- `research.md` R3's decision sentence still said `__prefix__` is replaced with "the current
  `TOTAL_FORMS` value" — the exact ambiguity SEC-003 was raised about — while the corrected
  wording sat three lines below it in the same section.
- `data-model.md` opened by saying there is no migration and closed by describing the one this
  feature generates.
- The planning progress record named T041–T043 as the final integration tasks. After the renumbering those
  ids are live US6 story tasks, so the reference resolved to the wrong three rather than failing
  to resolve.
- `docs/index.md` still describes crispy forms as an optional third-party integration. T004 now
  covers it.

**Why defensible**: none of these changes a decision, but each is the kind of stale sentence a
developer reads as normative. The lesson is narrower than "proofread": an edit that corrects a
claim has to correct every copy of it, and a renumbering invalidates every id written down
elsewhere.

**ADR:** none — documentation drift in this feature's planning artefacts, since corrected.

### D28 — The success URL is resolved after the saves, not before them

The round-2 fix for the double parent save (D26) introduced a regression, which round 3 caught. It
specified `success_url = self.get_success_url()` as the first statement of `form_valid`, above the
atomic block. On the create path Django sets `self.object = None` before `form_valid` runs, and
`MVPModelFormBase.get_success_url` needs the saved object:

- With no `success_url` set, it falls through to step 3 — `object.get_absolute_url()` — finds no
  object, and raises `ImproperlyConfigured`. The rows are already committed, so the user gets a 500
  on a submission that saved.
- With `success_url = "detail"`, `get_url_kwargs` has no pk to work with and returns `None`,
  `resolve_crud_url` returns `None`, and the chain falls to step 2b and returns the literal string
  `"detail"` as a relative path. The user is redirected to a 404 on a record that saved fine.

Neither shows up under `success_url = "list"`, which `get_url_kwargs` resolves to `{}` without the
object — and that is the value the contract's own worked configuration uses, so the obvious fixture
would have hidden it. T016 now exercises FR-012 on the create path with an object-dependent success
URL specifically.

The fix is to resolve the URL after the block, which is the same effective order
`ModelFormMixin.form_valid` uses: save, then resolve. The message and the redirect stay outside the
transaction, which is all D19 and D26 ever required.

**Where the mistake came from, because it is the more useful part.** `MVPDeleteView.form_valid` was
cited as the house precedent, and it does resolve the URL first — but for a reason that does not
transfer: its object is about to be deleted, and its success-URL chain has no `get_absolute_url()`
step. It was the right precedent for *producing the message and redirect directly* and the wrong
one for *ordering*. Copying a shape without its reason is what put the statement in the wrong place.

**Why defensible**: it restores Django's own ordering, it is a one-statement move, and the test that
pins it is now written against the case that fails.

**ADR:** docs/adr/0005-the-inline-view-save-path.md

### D29 — One residue from the D25 withdrawal

`research.md`'s technology summary table still listed "a bounded `absolute_max`" after R9 had
withdrawn it, contradicting the contract, the data model, the plan and the task. Removed. This is
the second instance of the pattern D27 named: a correction has to reach every copy of the claim,
including the summary that restates it.

**ADR:** none — one stale sentence in a summary table, since corrected.

### D30 — US1: PEP 508 constraint translation preserves the caret ranges exactly

`[tool.poetry.group.dev.dependencies]` used Poetry's own caret syntax: `^2.7` for
django-crispy-forms, `^1.0.3` for crispy-tailwind. `[project].dependencies` is PEP 508
and takes no caret operator, so each had to be translated to an explicit range rather
than copied. Caret semantics: the range stays open below the left-most non-zero
digit. `^2.7` → `>=2.7,<3.0`; `^1.0.3` → `>=1.0.3,<2.0` (the left-most non-zero digit
is the major version, `1`, so the upper bound is the next major, not `1.1`). Verified
against every other PEP 508 entry already in the list, none of which had an upper
bound to check against, and against `poetry check`, which passed clean.

**Why defensible**: the acceptance criteria said preserve the existing constraints, and
a caret-to-range translation that gets the boundary wrong silently widens or narrows
what the constraint actually allows — worth spelling out rather than trusting by eye.
**Revisit if**: Poetry ever adds native caret support to `[project].dependencies`
resolution, at which point this translation becomes unnecessary indirection.

**ADR:** none — a packaging mechanic of one dependency move, verified and recorded where it happened.

### D31 — US1: docs/integrations.md keeps a crispy section, rewritten rather than deleted

T004's brief says crispy is required setup, not an optional add-on, and to move the
`INSTALLED_APPS`/`CRISPY_*` content into README and Getting Started. It does not say
to delete the section from `docs/integrations.md` outright. Kept a short section there
that states plainly that crispy isn't an integration in this doc's sense (it was
already correctly absent from the file's own guarded-module tree diagram) and links to
Getting Started for setup, so a reader who lands on the integrations doc looking for
crispy is redirected rather than finding nothing.

**Why defensible**: `docs/index.md`'s guide table already only advertises
`integrations.md` for django-tables2 and django-filter after this change, so the
redirect is a courtesy for existing inbound links, not a claim that crispy is an
integration. **Revisit if**: a future story wants integrations.md to only ever discuss
guarded `mvp.integrations` modules — then this redirect line should move to a FAQ or
be dropped once external links have had time to update.

**ADR:** none — an editorial choice about one documentation section.

### D32 — US4: modified-test flag on `tests/test_components/test_form_formset.py` approved

The check for modified tests, run against base `6f3a8a6`, flags the file because it existed at the story's
base commit, having been created by US2. The check is file-granular, so any change to
a file containing pre-existing tests raises a flag regardless of what the change does.

**Why defensible**: the diff over the range deletes and modifies nothing — `git diff`
reports zero removed lines in the file, and comparing the class and test declarations
at base against head shows only additions (four new classes, seven new tests, one new
formset fixture). Every test US2 wrote is byte-identical at head, and the full suite
went from 634 to 641 passing with no failures. Same shape as D30 on US3's
`tests/test_views/test_edit.py`. **Revisit if**: the check gains hunk-level
granularity, at which point neither this entry nor D30 is needed.

**ADR:** none — a modified-test triage. The policy it applies is D4's; the flag itself is a one-off event.

### D33 — US5: three modified-test flags approved, including the playwright skip

The check for modified tests, run against base `5e4d7ef`, raises three flags on this story: the two test files
US5 touches (`tests/test_components/test_form_formset.py` from US2 and
`tests/test_views/test_inline.py` from US3) and one `weakening_patterns_added`.

**Why the two file flags are defensible**: identical in shape to D30 and D32. `git diff`
over the range reports zero removed lines across `tests/`, so every prior-story test is
byte-identical at head, and the suite went from 641 to 651 passing.

**Why the weakening flag is defensible**: the single pattern is T035's
`@pytest.mark.skipif(not _HAS_PLAYWRIGHT, ...)` on `TestFormsetAddRemoveRowsE2E`. It is
specified by the task, copies the existing `tests/test_views/test_error.py` precedent,
and sits on the class rather than the module so it cannot hide the 22 unit tests in the
same file. The `e2e` marker is registered in `pyproject.toml` under `--strict-markers`.
Sam ruled on 2026-08-05 that marking and skipping is the accepted position for now, with
the browser-install gap tracked as its own repository issue.

**What this costs**: the add-then-remove interaction is the one behaviour no server-side
test can reach, so it is currently unexecuted rather than merely unasserted. **Revisit
if**: playwright is added to the dev dependencies and CI installs a browser, at which
point the skip resolves on its own and the flag disappears.

**ADR:** none — modified-test triage, as D32.

### D34 — T043 named the wrong sentence of R12's prose; corrected before it was carried out

T043 as written said to strike "the first sentence of the prose above" R12's deliverables.
It is the **second** sentence that describes the defect this feature removes ("Form and list
pages load a third-party template library unconditionally..."). The first is the framing
sentence, and it says three places do not follow the optional-dependency rule.

**Why it matters**: striking the first sentence would have deleted the framing while leaving
a sentence describing a defect the package no longer has — the exact outcome the amendment in
D24 exists to prevent. The first sentence still needs a correction, because two places remain
rather than three, but a correction is not a strike.

**Resolution**: T043 rewritten before US-6 was started, naming both passages explicitly and
recording the earlier misreading in the task text so it is not reintroduced. **Revisit if**:
R12 is rewritten wholesale by a later roadmap pass, at which point the strike-throughs fold
into the rewrite.

**ADR:** none — a correction to one task's wording before it was carried out.

### D35 — US-6 modified-test flag on `tests/test_smoke.py`: approved, same file-granular cause

The check for modified tests flagged `tests/test_smoke.py` as a modified pre-existing test file. The diff
across US-6's eight commits is 77 insertions and zero deletions: three new test classes
appended (`TestProductOrderLinesWorkedExample`, `TestOrderLineArticleIXCompliance`,
`TestFormsetComponentDocPage`). No pre-existing test in the file was altered.

**Why it fires**: the check is file-granular, so appending to a file that existed at the base
ref reads the same as editing it. Third occurrence in this feature, after D30 and D32.

**Resolution**: approved. **Revisit if**: the check gains function-level granularity, at which
point these three triage entries stop being needed.

**ADR:** none — modified-test triage, as D32.

### D36 — R8 is closed by a status-line flip when the feature is finished, not a strike-through

Whoever implemented US-6 raised that `docs/ROADMAP.md`'s R8 — the item this whole feature
delivers — now reads stale in the same way R12 did ("Nothing in the package refers to
formsets today"), and asked whether it needed the same treatment. It does not.

**Why the two differ**: R12 is a *live* item that this feature partly settled, so the part
that is settled has to be struck or a future reader hunts for a defect that is gone. R8 is
*this feature's own item*, and the repository already has a convention for a delivered item:
the status line changes to `*Delivered · needs verification · advances G4*` and the body
prose stays in its original tense. R7 is the precedent — tagged Delivered, body still reads
"the one stop on the model-to-pages path that does not arrive".

**Resolution**: R8's body is left alone; the status-line flip happens when the feature is finished, with the
rest of the feature-level bookkeeping. They were right to leave it rather than
assume. **Revisit if**: the roadmap adopts a single completion convention that supersedes the
status-line tag.

**ADR:** none — a roadmap status flip recorded in docs/ROADMAP.md itself.

### D37 — T042's README rewrite reverted to the original description of Django's gap

T042 updated the README scope statement on the basis that its formset sentence had gone
stale. It had not. The sentence describes what *Django* leaves you with, and Django has not
changed — the package filling that gap is the paragraph's own claim, which this feature makes
true rather than false. The shipped wording also broke grammatically ("this package does",
with no verb to attach to).

**Resolution**: the original description of Django's shortfall is restored, and the sentence
now names what the package does about it. Committed as `cbad6d6`. **Revisit if**: the scope
statement is rewritten wholesale, at which point the illustration may move.

**ADR:** none — an editorial revert of one README paragraph.
### D38 — the task record holds no per-task evidence because nothing ever required it

While closing US-6 I found all 43 story tasks marked `done` with no `evidence` object, and
said the schema required it and a check had failed to fire. Both halves were wrong, and the
check took one query: `evidence` is optional in the task record's schema, and the check that
closes a stage never reads it. No check failed, because there is no check.

**What is true**: the per-story completion reports do carry per-task evidence and the
completion-report schema requires it. The step that advances the task record from a report
copies `status` and `attempts` and drops `evidence`, so the evidence exists in the reports and
never reaches the task record — which is what the final check reads.

**Resolution here**: backfilled all 43 tasks from the six reports. US-3's report carried no
per-task evidence of its own (the field was omitted, which the report schema should have
refused), so those eleven entries are reconstructed from the commit history and labelled as
such in their own `commands` array — they are not US-3's own red-then-green record and must
not be read as one.

**Two tooling gaps, neither of them this feature's work**: the task record's schema has no
`commits` field, so a task's evidence cannot point at the commit that produced it and the shas
had to go into `commands` as prose; and nothing validated US-3's report against the
completion-report schema on arrival. Both filed against the tooling rather than fixed
mid-feature.

**Revisit if**: the tooling adds evidence propagation, at which point this backfill becomes the
regression fixture — reinstate an evidence-free task record and prove the final check goes red.

**ADR:** none — a defect in the development records and its backfill. It says nothing about the software.

### D39 — US-2 modified-test flag on `tests/test_views/test_edit.py`: approved (recorded as D30 on
the feature branch, renumbered on merge)

The check for modified tests, run against base `3b3ef2f`, raised one flag: `modified_preexisting_test` on
`tests/test_views/test_edit.py`. The check is file-granular, and the file existed at the base, so
any edit to it flags.

The diff is additive only: two import lines, a module-level helper, and one new test class appended
at the end. No pre-existing test function is modified, weakened or deleted, and the file's other 155
tests pass unchanged. T012 named this file explicitly, so the story could not have been done
without touching it.

Approved under the D4 triage rule rather than put to Sam. Recorded here because the policy requires
an approved flag to carry a written reason.

**ADR:** none — modified-test triage, as D32.

### D40 — Whole-feature modified-test triage, and the base that made it look worse than it was

Two flags on the finished feature, both `modified_preexisting_test` and both approved: `tests/test_smoke.py`
(US1 appended the declared-dependency class) and `tests/test_views/test_edit.py` (US2 appended the
standalone-formset case, which T012 named explicitly). Both diffs are additive — 108 and 51 lines
added, zero removed — so no pre-existing test was modified, weakened or deleted. Already triaged
per-story as D30 and D35; recorded again here because the whole-feature check is a separate check.

**The part worth keeping.** The first run of the check against `origin/main` reported six
flags, four of them `deleted_test` on component test files this branch never touched. The branch
deleted nothing. Those four tests were **added on main** after this branch left it, and a diff
against a moved `origin/main` reports the other side's additions as this side's deletions.

So the base for this check is the **merge-base**, not `origin/main`. Against
`git merge-base origin/main HEAD` the same tree reports two flags, both real and both benign. The
failure mode is nasty because it is loud and plausible: four deleted tests reads as a serious
guardrail breach, and the instinct is to act on it rather than to question the base. Confirm what
the base actually contains before believing a deletion.

Main was then merged in (v0.16.1) so the pull request is built against current main rather than a
three-day-old snapshot.

**ADR:** none — a triage record and a tooling gotcha, not a constraint on the software. Worth
carrying into the check's own documentation instead.

### D41 — The single review round, and what it found

The review budget was cut to one cycle on Sam's instruction (2026-08-08), because review rounds
were the largest recurring cost against his weekly quota. One round ran; all four findings were
confirmed and fixed in this pass. Each fix carries a test, and each test was proven by reinstating
the defect and watching it go red before the fix was restored.

**REV-001, high — the counters were localised.** `x-data` interpolated
`{{ formset.max_num }}` straight into a JavaScript object literal. Django runs every template
variable through `localize()`, and `formset_factory` defaults `max_num` to 1000, so a project with
`USE_THOUSAND_SEPARATOR` on rendered `maxNum: 1,000` — a syntax error that kills the entire
component. No server-side symptom, no error anywhere: `addRow()` simply never exists and every
control is dead. The review reproduced it rather than reasoning about it.

Fixed with `{% load l10n %}` and `|unlocalize` on all four interpolated numbers. The fourth was not
in the finding: the hand-written `TOTAL_FORMS` hidden input carries the same hazard, and a formset
with more than 999 rows would have submitted `1,200`. The repository already knew this trap —
`django_tables2/bootstrap5-mvp.html` uses `|unlocalize` for the same reason.

**REV-002, medium — the remove control was gated on the wrong thing.** It keyed on
`formset.can_delete`, which is set-wide, while the `DELETE` field is per row. Under
`can_delete_extra=False` Django gives `DELETE` only to the initial forms and leaves
`formset.can_delete` True, so an extra row got a Remove button with no way to record the removal:
the row would hide and its data would still save. That is the exact inverse of FR-022, and it
breaks FR-026 for precisely the rows that forbid deletion. Now gated on `can_delete and form.DELETE`.

**REV-003, medium — the client-side contract had no running test.** Every executable assertion
about the browser behaviour was a substring check on attribute text, and the one test that drives
`addRow()` is browser-gated and skipped, because playwright is in neither
`[tool.poetry.group.test.dependencies]` nor the lock file. Deleting `addRow()` outright left all
656 tests green.

Rather than add a browser dependency to the test group, the counter contract is now pinned from
rendered markup: the counters seed from `formset.total_form_count` as integers, `TOTAL_FORMS` is
bound to the monotonic counter, `__prefix__` substitutes from it, and `addRow` increments both
without ever decrementing `total`. That is cheaper, runs in CI, and matches Article XIV's
preference for a rendered-template assertion over a browser test. The browser test stays for the
one case markup cannot reach — removing a row that was added moments earlier.

**REV-004, low — `inline_form_class` had no test**, and was the single uncovered line in the new
module. A wrong keyword name would have reached a consumer as a `TypeError` from inside Django.
Now covered both ways, with a negative control proving the generated form is used when the
attribute is unset.

**ADR:** none — findings against this feature's own code and their fixes. The durable positions
they touch are already in ADRs 0003 and 0004.

---

### D42 — The browser behaviour moves out of `x-data`, and two defects it was hiding

Raised by Sam against the demo page: the add control threw on every click, the two controls were
hand-rolled `<button>` markup, and the Alpine logic was an object literal in an `x-data`
attribute against a standing instruction that it be a registered component.

**The component now lives in `mvp/static/js/formset.js`.** `Alpine.data("mvpFormset", ...)` and
`Alpine.data("mvpFormsetRow", ...)` are registered on `alpine:init`, and the templates carry only
the initialiser: `x-data="mvpFormset(2, 1000)"`. The file is loaded by a plain, non-deferred
`<script>` the component emits. Alpine itself is deferred in the packaged base template and
deferred scripts run after plain ones, so the registration lands before `alpine:init` fires;
adding `defer` to that tag would miss the event and neither component would register. Emitting
the tag from the component rather than the base template keeps the set working on a page that
does not extend the packaged base.

**Both controls are `<c-button>`.** Article XI: markup that has a component is not written by
hand. Note that Alpine's `:disabled` shorthand cannot be used on a Cotton tag, because Cotton
reads a leading `:` as its own dynamic-attribute syntax. The long forms `x-bind:` and `x-on:` are
the ones that work.

**Defect 1 — `$el` is the control, not the set.** `addRow()` read the empty-form template with
`this.$el.querySelector("template")`. The method runs from the add control's click handler, so
`$el` is that button, the template is not inside it, and every click threw
`Cannot read properties of null`. The add control did nothing on any page that shipped. `$root`
is the component's own root element regardless of what triggered the method.

**Defect 2 — Alpine 3 has no `$parent` magic.** A row decremented the set's `visible` counter
with `this.$parent.visible--`. There is no such magic, and inside an `Alpine.data` method `this`
is the row's own data object rather than the merged scope chain, so a parent property is
unreachable through it either way. The row now dispatches `mvp-formset-row-removed`, which
bubbles to the set's root, and the set decrements its own counter.

The second defect is the more instructive one. It threw *after* `this.removed = true`, so the row
still disappeared and the page looked correct. The only symptom was a capped set staying at its
cap after a removal — the exact case the two-counter design exists to serve, and one no
server-side test can see.

**Why none of this was caught.** The counter contract was asserted by string-matching the
`x-data` attribute, which pins where the code is written rather than what it does, and passes
just as happily when the code throws. The one test that drives the controls for real is
`@pytest.mark.e2e` and skips when Playwright is absent — which it was, so it had never run. It
also could not have: it built a URLconf holding a single path, and the packaged base template
reverses demo view names, so every page raised `NoReverseMatch` before reaching the formset.

Fixed on all three counts. `pytest-playwright` is now a dev dependency, the E2E URLconf extends
the project's instead of replacing it, the counter tests assert against the component source and
the initialiser, and a new E2E test fills a set to its cap, removes a row and asserts the add
control comes back. Both defects were reinstated and confirmed to turn those tests red.

Running them in CI needs a browser in the runner, which is a change to the shared reusable
workflow rather than to this repository — #171.

**And the gate itself was wrong in the same way.** Every browser test skipped on
``find_spec("playwright")``, which tests whether the package imports. Installing the package and
downloading the browser are two separate steps, so adding the dependency turned the skips into
errors on a runner that had never run ``playwright install`` — including in ``test_renderers.py``,
which had no skip of its own at all. ``tests/conftest.py`` now exposes one ``requires_browser``
marker that checks the browser executable exists, and all three modules use it. Verified both
ways: with a browser, 680 pass and 1 skips; with ``PLAYWRIGHT_BROWSERS_PATH`` pointed at nothing,
669 pass and 12 skip with no errors.

**ADR:** none. Article XI already governs the component rule, and these are defects against this
feature's own code.

---

### D43 — Telling the set apart from the form, and telling its rows apart from each other

Raised by Sam against the demo page: the rows blended into the parent form, nothing said which
object a row was editing, and the remove control sat at the bottom of the row where it read as
one more field.

**The set opens with a divider and a heading.** Unconditional, because the separation is the
point — a set of related rows sitting flush against the parent's fields reads as more of the
same form. `title` defaults to the set's model in plural, so the zero-config case still gets a
usable heading, and `description` is the developer's own help text with no default. The view
carries them as `inline_title` and `inline_description` and hangs them on the formset object
rather than adding context variables, which keeps `form_view.html` unchanged and generalises to
several sets per page when #194 lands.

**Each row carries a hairline and a header.** Left, the object's own label; right, the remove
control. The label answers "which record is this", which is unanswerable from a bare row of
fields. A saved row shows `str(instance)`. An unsaved one cannot: `str()` on an unsaved model
reads `OrderLine object (None)`, so it is named `New <verbose_name>` instead. A plain, non-model
form has no instance and gets no label, and the header is omitted when there is neither a label
nor a control to put in it. The rule leads the row rather than sitting between rows: rows are
hidden rather than detached, and a rule rendered between two of them is orphaned the moment
either one goes. The first row is exempt — the set's own divider is already directly above it,
and a second line there is just noise.

Both labels are `mvp.templatetags.mvp` filters (`formset_row_label`, `formset_label`) rather
than view code, because `_meta` is unreachable from a template — Django rejects any variable
starting with an underscore.

**The remove control is a red trash icon, revealed on hover.** Icon alone, with the label
surviving as the accessible name. `group-hover:opacity-100` **and** `group-focus-within:
opacity-100`: hover alone would put the control out of reach of a keyboard, which Article XIII
forbids. The add control gains a plus icon.

Verified in a browser as well as in the markup tests: opacity moves 0 → 1 on hover, the computed
colour is the error token, the control has no text content, and a row added after load is
labelled `New order line`.

**ADR:** none — presentation of this feature's own components under Articles XI and XIII.

---

### D44 — The presentation is assembled from packaged components, not rewritten

Sam, on reviewing D43: the heading was a hand-written `<div class="divider">`, the description a
bare `<p>` with utility classes, and each row a hand-rolled card. `<c-divider>`, `<c-text>` and
`<c-card>` all already exist. Article XI is explicit — where a component exists, the markup is
not written again — and the first version of this feature broke it in three places at once.

**What changed:**

- The set's heading is `<c-divider>`, centred, which is that component's default. The earlier
  version passed `divider-start` and a font weight of its own. It carries `class="my-8"` for the
  breathing room Sam asked for, which needed a fix to `<c-divider>` itself: it declared no
  `class` and spread no `attrs`, so it could not be adjusted at all. Under Article XI a
  component's attributes are its only supported customization surface, and that one had none.
  Covered by `tests/test_components/test_class_attribute_merge.py`, alongside the other
  components fixed for the same reason in #121.
- The description is `<c-text muted size="sm">`, and the row label `<c-text tight bold>`.
- Rows are not cards. Sam's call, on seeing them: a card per row is too heavy for what is one
  object among several in a list. Rows now carry no box at all.
- Separation between rows is a new `<c-rule>`: one border-width of `base-300`, nothing else.

**Why `<c-rule>` rather than `<c-divider>` or a bare `<hr>`.** A bare `<hr>` in the row template
would repeat the mistake this decision exists to correct. `<c-divider>` is the wrong component
rather than the wrong markup: daisyUI's divider is a thick line with generous vertical margin and
space for a label, which is right for a section break and much too loud repeated between the rows
of one set. The two are different roles, so they are two components — 1px against the divider's
16px of height in the rendered page.

**The tests now assert the components were used**, not merely that the output looks right. A
hand-written reproduction of `<c-divider>` renders identically and would pass every markup
assertion in this file, so `TestFormsetUsesPackagedComponents` reads the templates and checks
that `<c-divider>`, `<c-text>` and `<c-rule>` appear and that `class="divider"` and `<hr` do not.
That is the only form of test that can catch this class of mistake, which is presumably why it
went uncaught twice.

**ADR:** none — Article XI already states the rule. This is a record of breaking it.

## Pages with several sets of related rows (several-sets)

Rationale too long to inline in `spec.md`, plus every ambiguity resolved without asking Sam.
Each entry states what was ambiguous, what was chosen, and why the choice is defensible.

### D1 — The default prefix is derived from the relation, not the model

**Ambiguous**: FR-004 in the first draft said each set's prefix is "derived by default and
overridable" without saying what it is derived from. That decides whether two sets on the same
related model are a configuration error, and the answer changes an acceptance scenario.

**Chosen**: the prefix Django's own `BaseInlineFormSet.get_default_prefix()` returns, which is the
reverse accessor name for the specific foreign key, with any `+` stripped.

**Why defensible**: read from Django's source in the project's own environment rather than
inferred. Because the accessor belongs to the relation, two declarations naming the same related
model through two different foreign keys already differ, and a developer never has to know the
rule to get a working page. Only two declarations on the *same* relation collide, which is the
case FR-005 turns into an error. Inventing a derivation from the model name instead would have
made the common two-relations case fail for no reason, and would have diverged from what
django-extra-views produces for the same configuration.

**ADR:** none — this is Django's own documented behaviour, not a decision this package made. Where it matters to a developer it is stated in [ADR 0007](../../docs/adr/0007-a-row-set-is-declared-as-its-own-class.md) and in the formsets guide.

### D2 — The view class names do not change

**Ambiguous**: the feature folds django-extra-views' two view classes into one and removes the
whole `inline_*` attribute surface. Whether `MVPInlineCreateView` and `MVPInlineUpdateView` keep
their names was not stated anywhere.

**Chosen**: keep both names.

**Why defensible**: the breaking change this feature ships is a configuration change. Renaming the
import as well would double the size of the rewrite a project has to perform, and the migration
note would have to carry two unrelated changes. "Inline" is also still the right word: it is
Django admin's word for exactly this idea, and the rows-only page is an inline page with the
parent's fields hidden rather than a different kind of page. Recorded as FR-024.

**ADR:** none — a migration-cost judgement, local to this release and recorded in the changelog where an upgrading reader will meet it.

### D3 — The declaration class is not an exhaustive parameter surface

**Ambiguous**: whether the declaration class should expose an attribute for every parameter
Django's formset factory accepts (`min_num`, `validate_min`, a custom base formset class, and so
on), or a smaller set with an escape hatch.

**Chosen**: the declaration carries what the six `inline_*` attributes carried, plus the prefix
and the relation name. Anything further is reached by overriding the method that assembles that
group of parameters and mutating the result.

**Partly superseded 2026-08-11 by [D11]**: the boundary is not "what the six attributes carried".
It is Django's own inline surface, which also includes `min_num`. `can_order` stays out, but for
its own reason rather than because this line drew the edge there.

**Why defensible**: this is the pattern the current view already documents and the pattern Django
itself uses for `get_form_kwargs`. It also matches django-extra-views, whose `factory_kwargs` and
`formset_kwargs` are dictionaries a subclass extends rather than a fixed attribute list. An
attribute per Django kwarg would grow the public surface this package has to keep compatible for
every parameter Django ever adds, against constitution Article II. Recorded as FR-020.

**ADR:** docs/adr/0007-a-row-set-is-declared-as-its-own-class.md — graduated as part of the declaration's surface, which is what downstream inherits.

### D4 — The spec uses the repository's glossary, not the issue's wording

**Ambiguous**: the tracking issue says "related set"; `CONTEXT.md` defines **row set** and
**related row** for the same things. Using both would leave the spec and the code disagreeing with
the glossary.

**Chosen**: `CONTEXT.md`'s terms throughout, with a one-line note in the spec saying the issue's
phrase means the same thing. The declaration class itself has no glossary entry, so the feature
adds one rather than introducing an undefined term.

**Why defensible**: the repository glossary is canonical by constitution Article VI, and a spec
that invents a synonym for a defined term is how the glossary rots. Keeping the issue's phrase
visible once means a reader arriving from #194 is not left guessing.

**ADR:** none — a house-style ruling about this repository's glossary, with nothing downstream inheriting it.

### D5 — The row cap keeps the single-set enforcement, per set

**Ambiguous**: whether a page carrying several sets changes what a cap means — in particular
whether the cap could be read against the page's total row count, and whether the ceiling
decision the single-set work arrived at still holds.

**Chosen**: each set's cap is enforced on its own slice of the submission and never against a
page-wide total, using the enforcement the single-set work settled: reject a submission above the cap, and
leave Django's absolute ceiling at its default so a submission that is within the cap after
removals is accepted rather than silently truncated.

**Why defensible**: a cap is declared on a set, so reading it against a page total would mean a
number declared in one place constraining something else. The enforcement itself is not reopened:
The single-set work recorded it as D25 after a design-review round demonstrated that bounding the absolute
ceiling to the cap plus extras rejects legitimate submissions, because Django reads the raw
submitted total before subtracting deleted rows. Recorded as FR-013.

**ADR:** docs/adr/0008-the-inline-pages-save-path-across-many-sets.md — carried into the restated save path, since the reasoning about the absolute ceiling is the part most likely to be undone by someone tidying up.

### D6 — The single-set assumption is annotated, not left standing

**Ambiguous**: The single-set spec states, under Assumptions and in an intake clarification, that the
configured view covers one parent and one row set, and that the shape would be revisited when a
case appeared. That text is now wrong, and it is a landed spec.

**Chosen**: strike the superseded text in place on `specs/004-form-pages/spec.md` and forward-tag
it to the several-sets work, landing in this feature's pull request. Nothing is deleted.

**Why defensible**: a landed spec is a record of what was decided when, so removing the sentence
would erase the decision rather than supersede it, and leaving it untouched would leave a reader
believing a limit that no longer exists. The strike-and-forward-tag form is the established
convention for this.

**ADR:** none — an editorial rule about how superseded specification text is annotated, not an architectural decision.

### D7 — No compatibility shim, and no parity requirement

**Ruled by Sam when approving the specification**, 2026-08-11, confirming one point and correcting another.

**Confirmed**: the `inline_*` attributes are removed outright. The two configuration surfaces
never coexist and nothing is written to accept both. FR-024 already said so; it is restated in
the Clarifications because a shim that keeps the old names working for one release is the obvious
thing to reach for, and it is refused rather than merely unmentioned.

**Corrected**: the first draft required behavioural parity with the removed attributes. US-1 said
the page "behaves exactly as it did before", its independent test judged the story by comparison
with what the old attributes produced, and SC-005 asked for a rewrite "with no behaviour lost".
That is wrong. This feature is an overhaul of the previous one, and the specification is the whole
of what the page must do. A difference from what the removed attributes produced is not by itself
a defect.

**Why it matters beyond the wording**: parity language written into a story becomes a test written
against the old implementation, and a developer reading it would treat the removed code as the
oracle — which would have quietly preserved decisions this feature exists to revisit. Where the
specification is silent, the precedent is the packaged single-form pages, not the removed
attributes.

Amended in place: US-1's narrative, its independent test and its first acceptance scenario;
SC-005; and Assumptions.

**ADR:** none — a scope ruling for this release. Its outcome is in the changelog; nothing downstream inherits the reasoning.

### D8 — Design review, one round: nine findings applied

**Design review, 2026-08-11.** One review, three lenses, against the specification, plan, research and task
list with no diff in existence. Verdict `request_changes`, nine findings, all `verified`.

Every remedy was checked against the finding's own evidence before being accepted, rather than
applied on the review's say-so. Three were high.

- **ARCH-001** — looping `inlines` in `form_view.html` would have deleted the single-set work's standalone
  formset case, which is documented in `docs/formsets.md`, rendered by the demo, and pinned by a
  test at `tests/test_views/test_edit.py:2091`. The plan declared that case out of scope while
  quietly removing it. Both variables now coexist: `formset` for the standalone page, `inlines` for
  the configured one. **Confirmed by reading the doc section and the test.**
- **ARCH-002** — moving the multipart decision to an ambient context flag breaks Article XI, the
  house rule that Cotton components are configured by attributes, and
  `tests/test_components/test_form_index.py:41`, which renders the component directly with a
  `formset` attribute and asserts the encoding. The decision stays on the component. The plan's
  Constitution Check row for Article XI was wrong and is corrected. **Confirmed by reading the
  test.**
- **SPEC-001** — the per-declaration `prefix` override had no assembly point and no test, so
  FR-004 would have gone unimplemented and, worse, FR-005's collision error tells the developer to
  set a prefix, which would have done nothing. Now wired in `get_formset_kwargs()` and tested in
  both directions. **Confirmed by reading the task list.**

The medium and low findings: the invalid-parent test could not have failed (`BaseFormSet.errors`
calls `full_clean()` on access, so the guard could be deleted with the test still green — the same
vacuous-test shape the single-set review caught, and confirmed by reading Django's source); the
documentation sweep both missed `docs/views.md` and would have rewritten ADR 0005 and a released
changelog entry, which are records rather than guidance; a set declared with `exclude` on a model
that reaches the parent twice renders the sibling relation as an unfiltered parent chooser, which
is a documentation fix rather than a code one; formset media were dropped when the variable became
a list.

Two findings **removed** work rather than adding it, which is the asymmetry that keeps design review
cheap:

- **ARCH-003** — `min_num`, `can_order` and `validate_min` were unrequested public surface, outside
  both D3's stated boundary and the prior art's. Dropped from the shorthands; both remain reachable
  through `factory_kwargs`, which is what FR-020 says the escape hatch is for.
  **Half reversed 2026-08-11 by [D11]**: `min_num` and `validate_min` come back, because the
  boundary D3 drew was itself wrong. `can_order` stays out. The finding was right that the three
  had no stated demand behind them and wrong to treat them as one decision — they were adjacent in
  a list, not related to each other.
- **ARCH-004** — the memoisation rationale inherited from the single-set work is false. A rebuilt formset is
  bound to the same POST data and re-renders the same values and errors, so the page does not
  "come back blank". The memoisation is kept for the reasons that do hold; the false one is
  removed, because a fence with a wrong reason on it is a fence someone later removes after
  checking.

The review separately checked and cleared three things rather than flagging them: the row-cap
decision still holds for several sets, row-id hijacking across sets is closed by Django's
parent-scoped queryset, and the rows-only page's authorisation is the same `get_object()` scoping
the single-form pages already use.

**Design review: 1 of 1 planned rounds used.** The review was not repeated on the fixes.

**ADR:** none — a record of one review round and its dispositions, local to this feature.

### D9 — The surface is named after Django, not after its prior art

**Sam's ruling when approving the plan**, 2026-08-11, overturning the naming premise the spec and research
were built on.

The first draft justified its choices by asking whether a developer arriving from django-extra-views
would find the names where they expected them. That is the wrong question. That package is not
widely enough used to be owed compatibility, and the people this surface has to be legible to are
Django developers, who already know `django.contrib.admin`'s inlines.

**Chosen**: name everything after Django's own. The declaration class is `InlineFormSet`, its
options are admin's attribute names — which are also `inlineformset_factory`'s parameter names — and
where the two sources disagree Django wins. `title` and `description` stay ours, because admin's
`verbose_name_plural` covers only half of what they do.

**The research had this backwards and is corrected in place.** R7 previously described `extra`,
`max_num`, `can_delete` and `fk_name` as a "deliberate divergence from django-extra-views" needing
justification. They are Django's names, present both on `InlineModelAdmin` and in the factory
signature; the other package is the one that removed them. An entry that asks for a justification
that was never owed is worse than no entry, because the next reader inherits the false premise.
`InlineFormSetFactory` goes the same way — the class declares a set, it does not manufacture one,
and "Factory" was borrowed rather than chosen.

The prior art keeps its place: the `factory_kwargs`/`formset_kwargs` split is a good idea and is
taken. Read it for ideas, not for names.

**ADR:** docs/adr/0007-a-row-set-is-declared-as-its-own-class.md — graduated. This is the decision that governs every name in the public surface, so it is the one a later reader most needs to find.

### D10 — The rows-only page touches the parent's timestamp, and never saves its form

**Sam's ruling when approving the plan**, and the first draft was wrong about the requirement.

FR-015 originally said the page must leave the parent's stored values unchanged, full stop. Sam's
case is that a record and its related rows are one thing to a reader: a project whose description
changed should show as having changed. Leaving no trace is the surprising outcome, not the safe one.

**Chosen**: the page records the change on the parent's own last-modified timestamp, on by default,
switchable off on the view. But **not** by saving the empty parent form, which is the obvious
implementation and a data-loss bug. Three measurements against the project's database (R12):

- `save(update_fields=[<auto_now fields>])` bumps the timestamp;
- it leaves a concurrent write to other fields intact;
- a full `save()` — what an empty `ModelForm.save()` does — **discards that concurrent write.**

An empty model form is always valid and writes every column from values read when the page was
opened, so the naive version silently loses whatever changed in between. That risk is worst on
exactly this page: a long-lived editing screen for a shared record.

**Why the default is on**: a model with no `auto_now` field has nothing to write, so the feature is
a no-op there. It acts only where the developer has already declared, by putting such a field on the
model, that they care when the record last changed. That bounds it to the case that asked for it.

Two consequences stated rather than left to be discovered: the touch happens inside the rows'
transaction, and it fires the model's save signals and any lifecycle hooks. Both are intended — a
parent-level "something changed" is not observable otherwise — but neither is silent.

**ADR:** docs/adr/0009-a-rows-only-page-touches-the-parent-rather-than-saving-it.md — graduated, with the measurements, because the obvious implementation loses data and someone will reach for it.

### D11 — `min_num` is in, `can_order` is not, and display order is a third thing

The design review dropped `min_num`, `can_order` and `validate_min` together as unrequested surface
(ARCH-003). Half right. They were adjacent in one list and were treated as one decision, which they
are not.

- **`min_num` is in**, with `validate_min` paired to it for the same reason `validate_max` pairs
  with `max_num`: Django's factory defaults both to `False`, so a bound that is not validated
  rejects nothing. Recorded as FR-023.
- **`can_order` is out for now.** It is a user-facing feature — an `ORDER` field on every form so a
  person can reorder rows — and nothing asks for it. It remains reachable through `factory_kwargs`.
- **Display order is neither of those**, and is what was actually wanted: the developer deciding the
  sequence forms appear in, so a set renders in a meaningful order rather than "rows already saved,
  then blanks". It is a method, `sort_forms`, and it is **display only** — reordering the sequence a
  formset validates or writes in would change which submitted row maps to which record. Recorded as
  FR-022, with a test that pins the saved order as unaffected.

**ADR:** docs/adr/0007-a-row-set-is-declared-as-its-own-class.md — graduated as part of the surface; the ADR states why `can_order` is absent and where it remains reachable.

### D12 — Per-form keyword arguments use Django's signature

**Ambiguous**: whether one dictionary of form keyword arguments per set is enough.

It is not. A set that shows one form per permitted kind needs each form to know which kind it is; a
set that validates a row against its siblings needs each form to know what the others hold. Neither
is reachable when every form gets the same dictionary.

**Chosen**: the declaration exposes `get_form_kwargs(index)` — Django's own signature, where `index`
identifies the form and is `None` for the blank template form the browser clones to add a row. The
shared `form_kwargs` attribute stays as the default for the common case.

**Why defensible**: Django has carried this hook since 1.9 and calls it once per form from
`_construct_form`. What hides it is the prior art's `get_form_kwargs(self)`, with no index, whose
result is merged into a single shared dictionary — so a project needing per-form arguments has to
reach around the surface it is using and subclass the formset directly, ending with two APIs for
one job on the same page (R13). Taking Django's signature is a one-parameter difference and it is
the whole of what makes the requirement reachable.

**Scope**: this feature owes the hook and the display order. Building a set whose forms are derived
from a list of permitted kinds — one form per kind, present or not — is a thing a project assembles
on top, using this hook plus the formset's own initial data. Agreed with Sam; it does not come into
this package.

**ADR:** docs/adr/0007-a-row-set-is-declared-as-its-own-class.md — graduated as part of the surface, including why the hook takes an index.

### D13 — US1's modified-test flags are approved; the regressions they hid are not

The check for modified tests flagged two pre-existing test files modified in US1: `tests/factories.py` and
`tests/test_views/test_inline.py`. Both are approved. FR-024 removes the `inline_*` attributes
outright, so the file that tested them has no honest way to survive unchanged, and `factories.py`
gains the fixtures the new tests are built on. Nothing was weakened — the file grew from 525 to
just over a thousand lines and every removed assertion targeted an attribute that no longer exists.

What the flags did not cover, and what mattered more: `T024` deleted the mixin without migrating
its two consumers outside the story's file scope. `demo.ProductOrderLinesView` kept declaring
`inline_model`/`inline_fields`/`inline_extra`, which nothing reads any more, so the worked example
docs walk through silently rendered no rows at all. `tests/test_components/test_form_formset.py`
reached the same surface through a helper imported across files, and the story repointed that
helper at its own fixtures rather than migrating the caller — leaving five tests red that were
green at the branch point. The story's report classified all five as pre-existing; they were not.
Repaired in `842b75b`: the demo view declares an `OrderLineInline`, the component tests build their
own local view class over `Product`/`OrderLine`, and the cross-file helper import is gone.

**The rule this earns:** deleting a public attribute is not scoped to the file that defines it. A
removal task owns every live consumer in the repo, and a story that ends red has to prove the red
predates it — `git checkout <base> -- <paths>` and re-run is one command.

**ADR:** none — a triage record and a working rule for whoever implements a story. The rule belongs in the development method's own notes rather than in this repository's architecture record.

### D14 — US2's modified-test flag is a file-granularity false positive

The check for modified tests flagged `tests/test_views/test_inline.py` again. This time the flag carries no
information: the diff against the branch point is `436 insertions, 0 deletions`. Every US2 test is a
new class appended below the US1 material, and nothing pre-existing was touched. The check reports
at file granularity, so any addition to a file that held tests at `--base` raises it.

Worth knowing for the remaining stories, since US3, US4 and US5 all append to this same file: a flag
on a purely additive diff is not a triage event. `git diff --numstat <base>..HEAD` settles it in one
command, and a nonzero deletion count is the thing that actually warrants reading.

US2 also confirmed something the plan predicted but had not proven. Only `T029` needed production
code — the prefix-collision guard. The loop, the single transaction, the validate-everything-first
pass and per-set formset construction that US1 built for one set already generalise to many, which
is why eleven of the thirteen new tests were green on first run. Verified rather than accepted: the
production change was reverted against the US2 tests, and exactly the two collision tests went red.

**ADR:** none — an observation about a tooling check's granularity, with no bearing on the package's design.

### D15 — the surface rewrite dropped three landed guards, restored at US3

US3's own work held up. Its report claimed one of five tasks needed no production code, and the
revert probe confirms it: with `form_invalid` removed, exactly two of the new tests go red and the
other 56 stay green, T037 among them. Its test for the parent-invalid path reads `formset._errors
is not None` rather than `formset.errors`, which is right — both `errors` and `non_form_errors`
validate on access, so an assertion against either passes whether or not the view validated
anything. The modified-test flag on the test file is D14's shape again: 147 insertions, 0 deletions.

What US3 surfaced by accident is the more interesting finding. T041 re-reads `self.object` before
redisplaying, which is the fix that landed on `main` as PR #195 (issue #193) on 2026-08-10 — and it
had to be written again because US1's `T001` replaced every class in
`tests/test_views/test_inline.py`, dropping that regression test, and US1's rewrite of `inline.py`
dropped the guard it protected. The feature branch carried the #193 defect from US1 until US3
happened to specify the same behaviour from the spec side. Nothing caught it in between.

Comparing class names between `origin/main` and the branch finds two more with no replacement:

- **The single transaction under a save-time failure** (FR-009, SC-002). The branch's remaining
  atomicity test uses a row that fails *validation*, which never enters the transaction at all, so
  it cannot distinguish wrapped writes from merely ordered ones. Restored and probed: replacing
  `transaction.atomic()` with a null context turns it red on the parent's changed name.
- **The remove control.** A submitted `DELETE` flag deleting an existing row, and creating nothing
  for a row added and removed in the same submission — the count FR-013 excludes from a cap.

A third, weaker gap: the create page refused by its own parent form. US3 covers the update path;
create is where `self.object` is `None` throughout. Restored too.

**The rule this earns:** Sam's ruling that this feature is an overhaul, not a port, licenses a
difference in *behaviour* from what the removed attributes produced. It does not license dropping
coverage of behaviour the new spec still requires. When a story replaces a test file wholesale,
diff the class names against the base and account for every one that disappears — a rename is fine,
an absence needs a replacement or a reason. `git show <base>:<path> | grep '^class '` against the
same grep on the branch is the whole check, and it would have caught the #193 regression on the day
US1 landed.

**ADR:** none — a record of guards dropped and restored during the rewrite. The guards themselves are tests in the repository; the incident is recorded here.

### D16 — Two multipart row sets wrote the encoding attribute twice

Found while bringing the stories together, by reading the template diff rather than by a failing test — nothing was red.

`cotton/form/index.html` decided the page's encoding by testing each set in turn inside the
`<form>` tag and emitting `enctype="multipart/form-data"` for each one that needed it. With two
multipart sets the tag came out carrying the attribute twice:

```html
<form x-data="{form: {}}"
      enctype="multipart/form-data"enctype="multipart/form-data"
      method="post">
```

Browsers take the first and the page works, which is why no test caught it and why it would have
survived review by eye. It is still wrong twice over: the markup is invalid, and FR-012 says the
encoding is decided from the parent form and every set **together**, which a per-set emission does
not do.

**Fixed** with an `any_multipart` filter, so the tag carries one condition and one attribute
however many sets need it. Three tests were added to the component's own test module: one set
multipart, several sets multipart (the count assertion), and no set multipart. The fix was proven
by reinstating the old template expression and watching only the count test go red.

The filter is the smallest correct fix available: Django's template language cannot express "any of
these" inline, and the alternative — deciding it in the view and passing a flag — would have taken
the decision off the component, which is what the design review already rejected once.

**ADR:** none — a defect and its guard, both local to this feature's markup. The contract it
enforces is already stated in [ADR 0007](../../docs/adr/0007-a-row-set-is-declared-as-its-own-class.md).

## Where the code differs

What the research, decisions and the single-set data model say that the code on `main` no longer
does. The old text above is kept as written; this section says what the code does instead.

### Redirects and form view base classes

- **A `next` shorthand in the context.** Research ("Redirect after a valid submission", §4)
  planned for `next_url` to carry a recognised CRUD shorthand such as `"list"` as the raw word.
  That never landed. `NextURLMixin.get_context_data()` in `mvp/views/edit.py` puts
  `self.get_next_url()` in the context, and `MVPFormBase.get_next_url()` resolves a shorthand to
  its URL first, so the hidden `next` field in `form_view.html` carries a resolved path, never
  the shorthand. `NextURLMixin.get_next_url()` also rejects any bare word that is not a
  shorthand before it calls `url_has_allowed_host_and_scheme`, and on POST
  `get_next_candidate()` falls back to the submit button's `default_next` when no `next` was
  given (commit 565daea5).
- **No fall-back to the list page.** Research §5 and §6 ("Redirect after a valid submission") and
  FR-008 ("Form view base classes") end the model-form redirect chain with
  `resolve_crud_url("list")`, raising `ImproperlyConfigured` only when that is `None`.
  `MVPModelFormBase.get_success_url()` in `mvp/views/edit.py` does not try the list page. It tries
  `next`, then `success_url` as a CRUD shorthand and then as a path, then the object's
  `get_absolute_url()`, and raises `ImproperlyConfigured` when none gives a URL. The chain was
  revised in the same feature (commit 81e11e12, "FR-008 revised success_url CRUD shorthand +
  get_absolute_url fallback").

### htmx

- **Export.** Research §7 ("Answering htmx submissions") says `HtmxFormMixin` is exported from
  `mvp/views/__init__.py`. It is not, and never was: `mvp/views/__init__.py` exports views only,
  and the mixins are imported from `mvp.views.htmx`.
- **Dependency.** Research §8 adds `django-htmx>=1.0,<2.0` as a required package dependency.
  `pyproject.toml` lists `django-htmx>=1.28.0,<2.0` in the `dev` dependency group only, as it has
  since the mixin was added (commit 51b6f04d added it as a dev dependency). For a project it is
  optional: `mvp/views/htmx.py` imports `django_htmx` at module level, so importing that module
  without the package raises `ImportError` (`docs/integrations.md`, and the unguarded import is
  noted in `docs/ROADMAP.md`).

### How forms and rows are drawn

- **crispy-tailwind is gone.** Research R1 and R5 and decisions D5, D10, D16, D30 and D31
  (single-set) rest on crispy-tailwind and its `tailwind` template pack (`tailwind/field.html`,
  `tailwind/layout/help_text_and_errors.html`, `tailwind_filters`). Forms are now drawn by
  django-crispy-forms with django-mvp-forms' `daisyui` template pack
  (docs/adr/0029-forms-are-drawn-by-django-mvp-forms.md, `pyproject.toml`), and
  `mvp/templates/cotton/mvp/form/render.html` loads only `crispy_forms_tags`. Replaced in commit
  921e5ac2, "Draw forms with django-mvp-forms in place of crispy-tailwind". A row's fields still go
  through `|as_crispy_field`, and through `|as_crispy_cell` in the tabular layout
  (`mvp/templates/cotton/mvp/form/formset/row.html`).
- **Alpine is bundled.** Research R3 and decisions D9 and D23 (single-set) describe Alpine 3 and
  its plugins loaded from a public CDN by `mvp/templates/mvp/base.html`. The base template now
  loads the package's own bundle, `js/django-mvp.js`, and nothing from a CDN (commit fb14cfc8,
  issue #170, "bundle the front-end runtime instead of loading it from a CDN").
- **Where the formset behaviour lives.** Decision D42 (single-set) puts `mvpFormset` and
  `mvpFormsetRow` in `mvp/static/js/formset.js`, loaded by a plain `<script>` the component emits
  and registered on `alpine:init`. They now live in `assets/js/formset.js`, built into the bundle
  and registered by `registerFormset()` in `assets/js/index.js`
  (docs/adr/0035-behaviour-lives-in-registered-alpine-components.md). The move came with the fix
  for a set reached by a boosted link, which had no behaviour (#876, commit 6a34ac3f).
- **The set's heading is not always drawn.** Decision D43 (single-set) makes the divider and
  heading unconditional. On a rows-only page whose only content is one set,
  `InlinesMixin.construct_inlines()` in `mvp/views/inline.py` marks that set `is_whole_page`, and
  `mvp/templates/cotton/mvp/form/formset/index.html` leaves the heading out unless the caller
  passes a `title`, because the page title already names the set (#524). Several sets keep their
  headings.
- **Rows can be reordered.** Research R13 and decision D11 (several-sets) leave Django's
  `can_order` unbuilt. A set declared with `can_order` now draws move controls and keeps each row's
  `ORDER` value in a hidden input (`mvp/templates/cotton/mvp/form/formset/row.html`, the
  `formset_rows` filter in `mvp/templatetags/mvp.py`); that is FS-020
  (docs/adr/0044-reordering-a-row-set-moves-rows-and-writes-order.md).

### The view and its configuration

- **No separate inline view classes.** Research R7 and decisions D14, D15 and D17 (single-set)
  describe `InlineFormsetMixin` with `MVPInlineCreateView` and `MVPInlineUpdateView`, configured
  through `inline_model`, `inline_form_class`, `inline_fields`, `inline_extra`,
  `inline_can_delete`, `inline_max_num`, `inline_title` and `inline_description`, with
  `get_formset_factory_kwargs()` and a memoised `get_formset()`. Decision D2 (several-sets) keeps
  the two view class names. The code has none of these. A set is an `InlineFormSet` subclass in
  `mvp/views/inline.py` (`model`, `fields`, `max_num`, `title`, `description` and the rest), built
  by `get_factory_kwargs()` and `construct_formset()`, and `InlinesMixin` is part of
  `MVPCreateView` and `MVPUpdateView` themselves, where `construct_inlines()` builds the sets once
  per request. The two inline view classes were removed when row sets were put on every model form
  page (#313, commit 2fe26e7e,
  docs/adr/0018-row-sets-are-available-on-every-model-form-page.md).
- **The redisplay after a refused submission.** Research R10 (single-set) records that a refused
  update page shows the values just refused, filed as #193 and not fixed there.
  `InlinesMixin.form_invalid()` in `mvp/views/inline.py` now calls `self.object.refresh_from_db()`
  before redisplaying (PR #195; decision D15, several-sets, records how it was nearly lost).
- **Why the sets are built once.** Decision D8 (several-sets, finding ARCH-004) removed the claim
  that a rebuilt formset would come back blank. The docstring of
  `InlinesMixin.construct_inlines()` in `mvp/views/inline.py` still gives that reason: that a
  second construction "would discard the bound formsets carrying the user's submitted values and
  their errors".

### The single-set data model

The data model of the single-set work is not restored; its account of the parent record, the row
set, the bookkeeping fields and the row states is in `spec.md`. These parts of it no longer match
the code:

- **Names.** It names the related model `inline_model`, reaches `fk_name` through
  `get_formset_factory_kwargs()`, caps rows with `inline_max_num`, and puts the row set in the
  context as `formset`. The code declares the related model as `InlineFormSet.model`, takes
  `fk_name` (and `max_num`) as attributes on the declaration, and puts every declared set in the
  context as the list `inlines`. `formset` remains the context name for a formset a view supplies
  itself.
- **The add control.** It says `MIN_NUM_FORMS` and `MAX_NUM_FORMS` are read by the add control.
  The add control in `assets/js/formset.js` reads only `formset.max_num`, passed in by
  `mvp/templates/cotton/mvp/form/formset/index.html`, and compares it with the rows not marked
  for removal; the minimum is enforced on the server alone, through `validate_min`.
- **Demo labels.** It adds `verbose_name` and `help_text` to `demo.OrderLine`'s two fields with
  `gettext_lazy`. Both fields carry them in `demo/models.py`, but as plain strings, not marked for
  translation.
