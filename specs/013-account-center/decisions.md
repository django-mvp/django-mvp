# FS-013 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/028-move-account-center/decisions.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/030-development-sign-in/decisions.md
- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/045-user-preferences/decisions.md

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic.

## The Account Center area

Rationale too long for the spec, plus every ambiguity resolved without asking the maintainer.

### D1 — The menu keeps the name django-accounts-center already uses

**Ambiguous:** django-accounts-center declares a root menu named `AccountCenterMenu`. This
feature declares one too. Menus attach to a single global tree and templates look them up by
name, and the lookup returns the first match in tree order, so in a project running both, one
package's entries render and the other's silently do not. Which one wins depends on app import
order, so it is not even reliably wrong.

**Chosen:** keep the name here. The overlap is resolved by django-accounts-center dropping its own
declaration in its next release, and this package's changelog states the version relationship.

**Why defensible:** the alternative is a name chosen to dodge a collision that lasts one release
of one downstream package, and that name would then be the package's permanent public vocabulary.
CONTEXT.md's rule against two names for one concept applies to the code's own vocabulary, and the
area is called the Account Center. Article XVI permits the change pre-1.0 against a changelog
entry. The maintainer's instruction at intake was explicit that django-accounts-center's reduced
scope is decided separately and is not this feature's concern.

**ADR:** none — a transitional compatibility call that ends when django-accounts-center adopts this surface. The standing record is the changelog entry, not an architectural rule.

### D2 — An includable URLconf, un-namespaced

**Ambiguous:** the package ships no URLconf at all today, so nothing establishes how a project
would reach a packaged view.

**Chosen:** ship a URLconf the project includes at a prefix of its choosing, with the landing
page's URL name un-namespaced as `account-center`.

**Why defensible:** the shell's own user menu already reverses `account-center`, and so does every
page any project has written against django-accounts-center. Namespacing would break both for no
gain the package can name today. The prefix is the project's because the package has no basis to
choose one, and every link the area draws reverses by name rather than assuming a path.

**ADR:** docs/adr/0019-a-packaged-area-is-reached-by-including-a-urlconf.md

### D3 — Mounting is the only switch

**Ambiguous:** whether the area needs a setting to disable or relocate it.

**Chosen:** neither. A project that does not include the URLconf does not have the area.

**Why defensible:** Article XII reserves settings for layout and behaviour that a project must
change without touching templates. Presence of a URL is not that: Django projects already decide
what exists by what they include. A disable setting would also have to be consulted by every
reverse in shipped markup, where a missing URL name is already the natural signal and is already
handled conditionally.

**ADR:** docs/adr/0019-a-packaged-area-is-reached-by-including-a-urlconf.md

### D4 — The area gates its own page and nothing else

**Ambiguous:** whether a page an app contributes inherits an authentication requirement from the
area.

**Chosen:** the landing page requires a signed-in user. A contributed page decides for itself.

**Why defensible:** the area contributes a layout and a menu entry, and neither sits in the
request path of another app's view, so an inherited guarantee would be one the package cannot
keep. The honest mechanism already exists for the visible half: an entry carries a check and is
hidden from people it does not apply to.

**ADR:** docs/adr/0020-an-area-gates-its-own-pages-and-no-others.md

### D5 — The landing page lists cards, not menu entries

**Ambiguous:** what the landing page shows when no app has contributed a card.

**Chosen:** its own heading and introduction, with an empty card region.

**Why defensible:** the menu is on the same page, so a fallback listing would draw the same links
twice, in two visual languages, and would change what the page means depending on what is
installed. Article II asks for the simplest design that satisfies the spec.

**ADR:** none — how one page presents itself when nothing is contributed; nothing downstream inherits it.

### D6 — The layout stays account-specific

**Ambiguous:** the two-column arrangement is not specific to accounts, and a general version would
serve any section of an application.

**Chosen:** build it for the account area alone.

**Why defensible:** raised at intake and deferred by the maintainer in the same exchange, together
with the general question of attaching a menu to a view class or a group of addresses. Designing
for a generalisation that has not been specified is the abstraction Article III rules out.

**ADR:** none — a deferral, recorded in the specification's assumptions. An ADR would record a rule where there is only a not-yet.

### D7 — The trail rides the shell's header, not a second bar in the content

**Ambiguous:** FR-015 asks for a trail above the content naming the area and the current section.
django-accounts-center draws one inside the page, which is where the package's own trail used to
be.

**Chosen:** supply `page.breadcrumbs`, which the shell renders in its header, and draw nothing in
the layout.

**Why defensible:** `mvp/templates/cotton/app/header/navbar.html` renders the trail for every page
that sets one, and `mvp/templates/page_view.html` records the move out of the content. Drawing a
second trail would put two of them on one page in two visual languages. The cost is that the trail
comes from a view rather than a template, so a contributed page gets it by using the packaged page
mixin; a page that uses neither still renders correctly, without a trail.

**Withdrawn 2026-09-14** by the maintainer, with the mixin that carried it. A page in the area
declares its own `breadcrumbs` through `PageMixin`, like every other page in a project built on
this package. The area's landing page names itself; nothing resolves a trail from the menu.

**ADR:** none — the decision it recorded no longer stands.

### D8 — The icon keys overlap the same way the menu name does

**Ambiguous:** the two icon keys this package adds are also defined in django-accounts-center's
pack, and django-easy-icons merges packs with last-wins precedence
(`easy_icons/utils.py::load_and_merge_packs`), so in a project running both under that package's
documented settings its glyphs win.

**Chosen:** add the keys anyway and state the overlap in the changelog beside the menu name.

**Why defensible:** both keys resolve to a valid glyph either way, so the consequence is a
different picture rather than a broken page, and the alternative is leaving the shell naming an
icon that no pack in this package defines — which is the defect US-1 exists to close.

**ADR:** none — the same transitional overlap as D1, and recorded in the same changelog entry.

### D9 — Implemented T008 before T007

**Ambiguous:** `tasks.md` lists T007 (`mvp/urls.py`) before T008 (`mvp/views/account.py`), but
`mvp/urls.py` imports `AccountCenterView` from the module T008 creates.

**Chosen:** implement T008 first, so every commit's tree stays importable, and commit each under
its own task id regardless of the swap.

**Why defensible:** the tree has to parse and lint between slices; writing
`urls.py` first would commit a module that raises `ModuleNotFoundError` on import. The task graph's
numbering is a presentation order, not a dependency graph — nothing in the brief or the tasks
themselves says T007 must land first, and the commit messages and `progress.md` still tie each
change to its task id.

**ADR:** none — the order two commits landed in, inside one story.

### D10 — The navigation panel builds its own landmark rather than delegating to the shared sidebar container

**Ambiguous:** `{% render_menu "AccountCenterMenu" renderer="sidebar" %}` is the one-line way to
render a menu through the packaged sidebar renderer, and it is what django-accounts-center's own
implementation calls (`dac/templates/dac/base.html`). But the renderer's depth-0 template,
`menus/sidebar/container.html`, hardcodes `<c-menu label="{% trans "Main Navigation" %}">` — every
menu rendered through it gets that exact label, regardless of which menu it is.

**Chosen:** `<c-account.nav>` calls `{% process_menu "AccountCenterMenu" as account_menu %}`
directly and iterates `account_menu.visible_children` with `{% render_item child renderer="sidebar" %}`,
wrapped in its own `<c-menu label="{% trans "Account navigation" %}">` — built twice, once per
breakpoint region, rather than through the shared container.

**Why defensible:** T003's acceptance criterion is a landmark with an accessible name for *this*
panel, and the app shell's own sidebar already renders a landmark labelled "Main Navigation" on
every page the Account Center appears on (`mvp/templates/cotton/app/sidebar/index.html` ->
`menus/sidebar/container.html`). Reusing the same hardcoded label would put two navigation
landmarks with an identical accessible name on one page — worse accessibility than what django-
accounts-center shipped, not parity with it. `process_menu`/`render_item` are the documented public
seam for exactly this (`skills/django-mvp/references/menus.md` "Rendering a menu elsewhere"), so
this is not new machinery, just skipping the one template that assumes it is always the app's main
sidebar.

**Revisit if:** a later story wants a shared "menu panel with landmark" component — at that point
this and the app sidebar's own wrapping become two callers of one abstraction, which is when
Article III says building it is justified.

**ADR:** none — a local workaround for a defect in the shared renderer, filed as issue #343. The fix belongs there, not in a rule about this panel.

### D11 — The icon dependency makes "red before T009" read as "red before T010" in practice

**Observed, not chosen:** `tasks.md` marks T002/T003/T004 "Red before T009", but every one of them
renders `<c-account.nav>`, whose `overview` menu entry carries `icon="overview"`. `easy_icons.icon()`
raises `IconNotFoundError` for an unregistered name whenever `EASY_ICONS_FAIL_SILENTLY` is false —
and pytest-django forces `DEBUG=False` during tests regardless of `demo/settings.py`'s own
`DEBUG=True`, so `fail_silently` (which defaults to `DEBUG`) is false in every test run. T009's
templates alone are not enough; T010's icon registration is load-bearing for the same three test
files to go green.

**Left as-is:** the task graph's ordering (T009 immediately before T010) already puts them one
commit apart, so this did not change the plan, only the point at which "confirmed green" actually
lands — recorded here so a future run does not read "red before T009" as a promise the suite goes
green the moment T009's commit lands.

**ADR:** none — an observation about a task's stated dependencies, not a decision anything inherits.

### D12 — The empty card region is a static anchor, not app-walk logic

**Ambiguous:** the plan's Design section describes `AccountCenterView.get_context_data` walking
installed app configs to collect cards, and lists `overview.html`'s card region as part of that
same description — but T022 (US-3) is the task that actually implements the walk, and this
story's prohibitions rule out building US-2/US-3 mechanisms early.

**Chosen:** `overview.html` renders `<div id="account-center-cards" class="grid gap-4 sm:grid-cols-2"></div>`
with nothing inside it — no context variable, no loop, no app-config walk. FR-019's "empty card
region" is satisfied because nothing populates it yet, not because a mechanism is proven to
produce zero results.

**Why defensible:** this is a landing-page template decision (T009's own scope) that gives T023
(US-3) a concrete, already-tested anchor to render into, without guessing at the context variable
name US-3 will actually choose or building any part of the collection logic itself. `T002`'s "no
cards" test asserts against this exact div via regex, which stays meaningful once T023 starts
rendering cards inside it — a card appearing between the tags is what turns that specific
assertion red, which is the point of the div's id existing at all.

**ADR:** none — markup detail inside one template.

### D13 — The introduction reuses `page_subtitle`, not a new field

**Ambiguous:** FR-019 and the acceptance scenarios ask for a "heading and introduction", which
`PageMixin` has no field named for.

**Chosen:** `AccountCenterView.page_subtitle` carries the introduction text, rendered through the
existing `<c-page.title :subtitle="page.subtitle" />`.

**Why defensible:** `page_subtitle` already renders as a paragraph under the heading — exactly the
shape "introduction" describes — and `PageMixin` is already the mechanism every other MVP view
uses for this. Adding an `page_introduction` field alongside it would be a second name for the same
concept, which Article III's anti-abstraction rule and CONTEXT.md's one-name-per-concept rule both
rule out before a second, differently-shaped caller exists.

**ADR:** none — reuses a field the package already has rather than adding one.

### D14 — Corrected `tests/test_utils.py`'s stale companion-package prose, touched nothing else in it

**Ambiguous:** the module docstring and the `SUPPLIED_BY_A_COMPANION_PACKAGE` comment both stated,
as fact, that `BS5_ICONS` "deliberately does not carry" `account_center` — true before T010, false
after it. A story may not modify or delete a test authored in an earlier one, and this file
predates FS-013 entirely.

**Chosen:** rewrote the two explanatory comments to describe the post-T010 reality (D8's overlap),
without touching a single assertion, the `SUPPLIED_BY_A_COMPANION_PACKAGE` frozenset's membership,
or any test method — verified by re-running the full file (323 passed, unchanged count) before and
after.

**Why defensible:** the prohibition protects test *behaviour* — what a story cannot know it is safe
to change. A comment stating something this story makes false is not behaviour; leaving it would
mean landing a change that makes existing documentation incorrect on sight, in the same PR that
had the context to fix it. Removing "account_center" from the frozenset itself was considered and
rejected: it is unowned by this task, still true in the sense that the companion package's pack
wins the glyph when both are installed (D8), and removing it changes what
`test_the_companion_package_exemption_is_still_referenced` actually verifies even though it would
still pass.

**ADR:** none — a prose correction in one test file.

### Design review — dispositions

One review, three lenses, over `spec.md`, `plan.md`, `research.md`, `tasks.md`, the constitution
and targeted reads of the code the plan names. Verdict `approve`, risk medium, no critical or high
findings, so no re-plan. The security lens reported nothing: the only new surface is the landing
page, card content is trusted app-authored code rather than user input, and no dependency or
setting is added.

- **ARC-001 (medium, verified) — fixed in the task graph.** The fixture app carrying US-2's menu
  entries was also going to carry US-3's card, which would have turned T002's "renders with no
  cards" assertion red two stories after it was written, with no task owning the repair. T024 now
  uses separate card-contributing apps, activated per test rather than installed globally, and T021
  says so.
- **ARC-002 (low, verified) — recorded as D8** and folded into T012's changelog entry.
- **SPC-001 (low, verified) — closed by a test rather than a spec change.** FR-008 claims entries
  can be reordered and removed, and no acceptance scenario exercised either. T016 now covers both,
  which is the smallest thing that makes the requirement provable under SC-006. The requirement
  itself is unchanged, so the approved spec stands.

### D15 — Fixture views compose `AccountPageMixin` at T019, not T015 *(both the mixin and this decision were withdrawn on 2026-09-14)*

**Decision:** `tests/testapp_account/views.py`'s three pages extend `MVPTemplateView` alone at
T015. T019 edits this file to add `AccountPageMixin` to their bases once that mixin exists.

**Why:** `AccountPageMixin` is T019's own deliverable. Importing it from the fixture at T015 would
leave the tree with a broken import the moment anything resolves `tests.testapp_account.urls` —
never leaving the package in a state where an import fails is a hard rule between commits, and it
outranks having the fixture "complete" a few commits early. T017's trail
tests still get a correct red: with the mixin absent, `page.breadcrumbs` is the `PageMixin` default
(`[]`), so the assertions against the expected trail fail on their own terms — an assertion
failure, not a collection error — until T019 wires the mixin in.

**Revisit if:** a future story needs the fixture's breadcrumbs before T019 lands, e.g. a reordered
task graph. Then either bring the mixin's creation forward or stub a matching
`get_breadcrumbs()` on the fixture view directly, rather than importing ahead of its own task.

**ADR:** none — fixture wiring inside one story.

### D16 — The demo's card lives in its own `demo.account_showcase` app, excluded from `tests/settings.py` *(still stands; the app now contributes through the card block rather than an application-configuration attribute)*

**Decision:** T025's "the demo application contributes one card" (G9) is not implemented by adding
`account_center_card_template` to `demo`'s own `DemoConfig`. It is a separate, tiny app,
`demo/account_showcase/`, added to `demo/settings.py`'s `INSTALLED_APPS` and explicitly filtered
back out in `tests/settings.py`.

**Why:** `AccountCenterView.get_context_data` (T022) walks *every* installed app config with no
scoping — that is the spec (FR-018) and the reference shape (`dac/views.py:25-37`). `demo` is
installed in `tests/settings.py` for every test in the suite (it owns the `Product`/`Category`/
`Article` models `tests/factories.py` builds on), via `from demo.settings import *`. Putting the
card attributes directly on `DemoConfig` would therefore make `demo` contribute a card to *every*
account-center test that doesn't explicitly override `INSTALLED_APPS` — including
`TestAccountCenterView.test_signed_in_request_shows_no_cards` (US-1, not mine to change, D5,
ARC-001) and every one of T021's `TestAccountCenterCards` list-equality assertions, which depend on
`account_center_cards` containing exactly the fixtures each test installs. A satellite app that
`demo/settings.py` lists and `tests/settings.py` filters out gets the demo project a real, visible
card (a human running `manage.py runserver` sees it) without `demo` itself — the app the rest of
the suite depends on — ever declaring the attribute. This mirrors T024's own reasoning for keeping
the card fixtures separate from `testapp_account` (ARC-001), applied to the demo project instead of
the test suite.

**Alternatives rejected:** (1) a settings flag (e.g. `DEMO_ACCOUNT_CARD_ENABLED`) checked in
`DemoConfig.ready()`, defaulted differently per settings module — functionally equivalent but
invents a new mechanism where the story already has one (a separate app, exactly like T024's
fixtures); (2) removing `demo` from `tests/settings.py`'s `INSTALLED_APPS` entirely — breaks every
test that uses `demo`'s models, far outside this story's scope; (3) modifying
`test_signed_in_request_shows_no_cards` — prohibited outright.

**Revisit if:** a future story wants the demo to showcase two or more cards, or wants the demo's
card content to react to demo data (a product count, say) — the satellite-app shape still holds,
it would just gain an `account_center_card_context`.

**ADR:** none — demo wiring; the demo is not part of the shipped package.

### Code review — dispositions

One review over the feature diff, carrying correctness, spec compliance, security and
documentation lenses. Verdict `request_changes`, risk medium, one verified high finding.

- **COR-001 (high, verified) — fixed.** Every contributing app's card context was merged into the
  landing page's own template context, so a card naming `user`, `page` or another card's key
  replaced it for the whole render, with a 200 in the log and no error anywhere. The review
  reproduced it: a card context returning a string for `user` left the page rendering without its
  signed-in user. Cards are now rendered one at a time, each against its own context and with the
  request, and the page receives finished markup. A regression test asserts the view's own context
  no longer carries a card's key; it was proved red against the merging version and green against
  the fix.
- **COR-002 (low, verified) — fixed with it.** The documentation described only the narrower
  card-versus-card collision. Both the guide and the shipped skill now state the isolation rule
  and why it exists.
- **COR-003 (low, verified) — declined.** The finding is that `_iter_leaves` carries a leading
  underscore. The package's own convention is the opposite of the review's premise:
  `mvp/config.py`, `mvp/fixtures.py` and `mvp/templatetags/mvp.py` all name module-level helpers
  that way. Renaming one of four would make the package less consistent, and renaming all four is
  not this feature's work.
- **COR-004 (low, likely) — recorded as issue #344.** The menu is processed twice per render of an
  account page, once for the trail and once for the panel, so every entry's visibility check runs
  twice. Harmless at today's menu sizes and with today's checks, and the fix changes how the view
  and the panel share state, which is more than this feature needs.

**ADR:** none — review dispositions, not a decision anything inherits. The rule COR-001 established
is recorded where it binds: in `AccountCenterView`'s docstring and in the card documentation.

## Development sign-in and sign-out pages

Rationale too long to carry inline in `spec.md`, plus every ambiguity resolved without
escalation. Each entry records what was unclear, what was chosen, and why the choice is
defensible on evidence already in this repository.

### D1 — The packaged pages stand down when allauth is installed, rather than being shadowed by mount order

**ADR:** docs/adr/0024-a-stand-in-page-withdraws-when-the-real-app-arrives.md

**Ambiguous because** the obvious reading of "register the same URL names and let the
account-management package take over" is that mount order decides which view answers. It does
not, and the way it fails is silent.

**Chosen**: the packaged sign-in and sign-out entries are not registered at all when allauth's
account application is installed. Which view answers an address never depends on the order two
URLconfs were mounted in.

**Why this is defensible on this repository's own evidence.** Django resolves a request by
walking the URL patterns and taking the **first** match, and reverses a name by taking the
**last** registration of it. The two disagree whenever a name is registered twice. Both packages
are documented to mount at the same prefix, and every example of that mounting puts this
package's URLconf first:

- `mvp/urls.py` is included before `dac.urls` in django-accounts-center's `example/urls.py`.
- The same order appears in its `tests/urls.py`.
- `dac/urls.py`'s own module docstring documents that order to consumers.

With that order and duplicate names, a request for the sign-in address is answered by this
package's page while every link in shipped markup points at allauth's registration. The address
string is identical, so nothing looks wrong: the page renders, the form submits, a session is
created. What is missing is everything the project installed allauth for — sign-up, password
reset, email verification, whatever second factor is configured. Nothing raises, nothing warns,
and the check for it is a browser visit nobody makes because sign-in appears to work.

Reversing the documented mount order would make requests resolve correctly, but it makes
correctness depend on a rule with no local cue, contradicts the order three existing files
already teach, and fails the same silent way when someone gets it wrong.

Registering conditionally has none of those properties, and it is already how the other side of
this pairing behaves: `dac/urls.py` guards its own integration URLs with
`mvp.utils.app_is_installed`, a helper this package already exports and documents.

**Keyed on allauth's account application, not on django-accounts-center.** allauth is what
registers the competing addresses. django-accounts-center is one way it arrives in a project, and
a project may install allauth directly.

### D2 — The pages are not gated on `DEBUG`

**ADR:** docs/adr/0025-shipped-behaviour-is-not-gated-on-debug.md

**Ambiguous because** the pages exist for development, which invites a debug gate to keep them
out of production.

**Chosen**: no gate. The pages work wherever they are mounted, and the on-page notice is what
stops them being relied on.

**Why.** A gate would make a project's URL configuration differ between environments, so the
first time anyone discovers the pages are absent is after a deployment, on a staging build that
still needs to be signed in to. It also contradicts the notice: telling a reader to install
account management before production only makes sense if the pages would otherwise still be
there. The failure mode a gate prevents — someone shipping these as their real sign-in — is a
decision a person makes, and the honest place to intervene is on the page they are looking at
when they make it.

### D3 — The pages live in the Account Center's URLconf, not a second include

**ADR:** none — an application of ADR 0019, which already settles that a packaged area arrives as one includable URLconf.

**Ambiguous because** a separate includable URLconf would let a project take the pages without
taking the Account Center.

**Chosen**: they are part of `mvp.urls`, which is what a project already mounts to get the
Account Center.

**Why.** The problem being solved is that a developer has to wire something up before they can
sign in. A second include is another thing to find, read about and wire up, which leaves most of
the problem in place. The combination a separate include would serve — a project that wants the
sign-in pages but not the Account Center — is not one this package has seen, and the shell's
sign-in and sign-out controls both live in the sidebar footer beside the Account Center link, so
the three already travel together.

### D4 — Signing in lands on the Account Center by default

**ADR:** none — the default destination of one page. Nothing downstream inherits it.

**Ambiguous because** Django has a default for this and the feature statement did not mention it.

**Chosen**: the Account Center, unless the project has set its own destination, which wins.

**Why.** Django's default is `/accounts/profile/`, an address most projects do not have, so
leaving it in place turns a successful sign-in into a 404. The Account Center is guaranteed to
exist in any project that has mounted these pages, since they are mounted by the same URLconf.
Deferring to `LOGIN_REDIRECT_URL` when the project has set one keeps this a default rather than a
policy.

### D5 — The notice has no setting to suppress it

**ADR:** none — local to this notice. The general stance it follows from is ADR 0025.

**Ambiguous because** a project that has deliberately chosen to keep these pages might want the
notice gone.

**Chosen**: the notice is part of the page template, with no setting.

**Why.** A setting whose only effect is to hide a warning gets set by the person the warning is
for. The package already has the right answer for a project that wants different markup, and it
is the same answer it gives for every other packaged template: ship your own at the same path.
That requires the project to own the page, which is the appropriate price for removing the
warning on it.

### D6 — Django's own auth URL names are left alone

**ADR:** none — it decides to change nothing, so there is no standing rule for future work to abide by.

**Ambiguous because** `c-actions.login` falls back to a URL named `login` when the
account-management name does not resolve, and `django.contrib.auth.urls` registers that name, so
a project mounting both hits the same duplicate-registration question one level down.

**Chosen**: out of scope. The packaged pages register the account-management names the shell
prefers and nothing about Django's auth URLconf changes.

**Why.** A project that mounts `django.contrib.auth.urls` has made that choice explicitly, and
the fallback continues to behave exactly as it does today, so nothing regresses. Widening this
feature to arbitrate between the package's pages and Django's auth URLconf would change behaviour
for projects that never asked for these pages. It is recorded as an edge case in `spec.md` so
that planning reads it rather than rediscovering it.

---

Decisions from planning. Same bar as the entries above: what was unclear, what was chosen,
and why the choice is defensible on evidence already in this repository.

### D7 — allauth becomes a test dependency of this package

**ADR:** none — a test-group dependency local to this feature, with its reason recorded beside it in pyproject.toml.

**Ambiguous because** FR-003 is a claim about what happens when allauth is installed, and allauth
is not a dependency of this package in any group.

**Chosen**: `django-allauth` joins the **test** dependency group. The published runtime
dependency set does not change.

**Why.** `override_settings(INSTALLED_APPS=[..., "allauth.account"])` calls
`apps.set_installed_apps()`, which imports the app, so there is no way to execute FR-003's claim
without allauth present. The alternative is to assert the guard against a fabricated app list,
which tests the helper rather than the requirement and leaves the requirement itself unexecuted.
D1 exists precisely because this failure is silent — a sign-in page that renders, submits and
creates a session while everything the project installed allauth for is missing. An untested
claim about allauth is the same class of thing D1 was written to prevent.

Article VII asks for a stated justification and gets one. `deptry`'s `DEP001` ignore list needs no
entry for it. Deptry reads the installed distribution's own top-level-module metadata, so
`django-allauth` resolves to `allauth` without help. The names already on that list are there
because their distribution and module names disagree in a way it cannot work out.

### D8 — Signing out renders a page rather than redirecting

**ADR:** none — the response one view returns. Nothing downstream inherits it.

**Ambiguous because** Django's `LogoutView` can either redirect to `next_page` or render a
template, and `demo/settings.py` already sets `LOGOUT_REDIRECT_URL = "/"`.

**Chosen**: the packaged view sets `template_name` and no `next_page`, so a successful sign-out
renders `mvp/account/logout.html`.

**Why.** FR-011 requires the notice on *both* packaged pages, and a redirect leaves only one page
to put it on. The moment after signing out is also the moment a developer is most likely to be
looking at what these pages are, which is where the notice is worth its space. A project that
prefers a redirect sets `LOGOUT_REDIRECT_URL` and gets one, because Django's own view honours it
ahead of the template.

### D9 — The notice is an included partial, not a Cotton component

**ADR:** docs/adr/0026-a-component-is-public-api-internal-markup-is-a-partial.md

**Ambiguous because** this package's answer to reusable markup is normally a Cotton component,
and the notice appears on two pages.

**Chosen**: `mvp/templates/mvp/account/_development_notice.html`, included by both pages.

**Why.** Article XI makes a component this package's public API — something a project is invited
to use, compose with and override by name. The notice is none of those: it exists to be read once
by a developer and then to stop existing, because installing account management takes the pages
away. Shipping it as a component would publish an interface with no consumer and no successor.
The override point a project actually needs is the page template, which it already has.

### D10 — "The project has not chosen a destination" is decided against Django's global default

**ADR:** none — the technique implementing D4, sealed inside one method.

**Ambiguous because** FR-007 makes the Account Center a default that a project's own
`LOGIN_REDIRECT_URL` beats, and `LOGIN_REDIRECT_URL` always has a value.

**Chosen**: compare `settings.LOGIN_REDIRECT_URL` with
`django.conf.global_settings.LOGIN_REDIRECT_URL`, and use the Account Center only when they are
equal.

**Why.** A project that has expressed no preference has exactly the framework's default, so the
comparison is a fact rather than a guess. Importing the default from `global_settings` rather
than writing `"/accounts/profile/"` into this package keeps it a fact if Django ever changes it.

### D11 — One repair to the base, recorded because it is not this feature's work

**ADR:** none — a repair to pre-existing code, not a decision this feature's design rests on.

**Ambiguous because** the conformance check was already red on `main` when this branch was cut,
and a feature branch is not where unrelated drift belongs.

**Chosen**: declare `tests/test_full_page_fill_e2e.py` among the conformance check's
`non-mirror-paths` in `pyproject.toml` on this branch, and nothing else.

**Why.** That module measures computed layout in a real browser; its subject is a stylesheet and
two templates, so the Python module the mirror rule looks for can never exist. Every sibling in
that position — the other `_e2e` modules, the template and brand-asset suites — is already
declared there for the same reason. The declaration is one line and the accurate statement about
that file; leaving the check red would have meant either building on an ungated base or fixing
something larger inside a feature branch.

### D12 — The demo drops `LOGOUT_REDIRECT_URL`, and gains `LOGIN_URL`

**ADR:** none — configuration of the demo project, which ships as an example rather than as a public interface.

**Ambiguous because** FR-014 says the demo must use the packaged pages, and the demo already has
settings that decide where sign-in and sign-out land.

**Chosen**: `LOGOUT_REDIRECT_URL = "/"` is removed from `demo/settings.py` and
`LOGIN_URL = "account_login"` is added. `LOGIN_REDIRECT_URL = "/"` stays.

**Why.** Django's `LogoutView` returns `resolve_url(settings.LOGOUT_REDIRECT_URL)` whenever
`next_page` is unset and that setting is truthy, and only falls through to rendering its template
when it is not. With the setting in place the demo redirects to the home page on sign-out, so the
packaged signed-out page — the one carrying the notice FR-011 requires — is never rendered
anywhere a person can look. FR-014 exists to make the demo show what the package does, and that
setting is what stops it.

`LOGIN_URL` is added for the opposite reason: without it the demo is not configured the way the
documentation tells a consumer to configure a project, and the first protected page a visitor
opens sends them to Django's global default, which this URLconf does not register.

`LOGIN_REDIRECT_URL` stays because it is the one of the three that is genuinely a project
preference, and leaving it is what demonstrates FR-007's precedence in something that can be
opened rather than only in a test.

### D13 — A `next` that points back at the sign-in page is left to Django

**ADR:** none — it accepts Django's own behaviour unchanged, so there is nothing here to abide by.

**Ambiguous because** `redirect_authenticated_user` plus an attacker-supplied `next` pointing at
the sign-in address makes Django's own loop detector raise `ValueError` for a signed-in visitor.

**Chosen**: inherited and left alone.

**Why.** It is `LoginView.dispatch`'s own guard, it requires a same-host URL that a person has to
be handed, and the consequence is a 500 for the person who followed it, not a security boundary
crossed. Overriding `dispatch` to catch it would be a second mechanism no requirement asks for,
against a constitution that asks for the simplest design satisfying the spec. Recorded so the
next reader knows it was seen rather than missed.

### D14 — Non-disclosure is stated against the backend the package ships for

**ADR:** none — a documented caveat about a project's own choice of authentication backend, with no code behind it.

**Ambiguous because** FR-006 requires that a failed sign-in not reveal whether an account exists,
and `AuthenticationForm.confirm_login_allowed` raises a distinct "This account is inactive"
message when a backend authenticates an inactive user.

**Chosen**: no code, and one sentence in the documentation naming the condition.

**Why.** Django's default `ModelBackend` rejects inactive users before that branch is reachable,
so under the configuration this package ships against both failure cases collapse to the same
message and FR-006 holds. A project configuring `AllowAllUsersModelBackend` has chosen the other
behaviour. A package cannot decide a consumer's authentication backend, and pretending otherwise
by overriding the form would override a decision that is properly the project's.

### D15 — T009's override test uses a scoped `TEMPLATES` `DIRS` override, not a fixture app

**ADR:** none — a testing technique, local to one test module.

**Ambiguous because** FR-010 needs a test proving a project's own template at the same path wins,
and the codebase's one existing precedent for that shape (`TestAccountCenterCards`, overriding
`mvp/account/overview.html`) uses a dedicated fixture app inserted into `INSTALLED_APPS` ahead of
`mvp` via `override_settings`. `demo` already precedes `mvp` in `INSTALLED_APPS`, so a template
placed at `demo/templates/mvp/account/login.html` would shadow the packaged page permanently, for
every test in the module — including T002 through T008's own assertions against the real page,
run in the same file.

**Chosen**: `demo/templates/tests/mvp/account/login.html`, reached only through
`override_settings(TEMPLATES=...)` with `DIRS` pointed at `demo/templates/tests` for the one test
that needs it. Django's default `TEMPLATES` loader order checks `DIRS` before each app's own
`APP_DIRS` entry, so the fixture wins there without touching `INSTALLED_APPS` at all.

**Why.** A fixture app would have worked too, but costs a new `tests/testapp_*` package for a
single assertion, and reordering `INSTALLED_APPS` for one test — even scoped — reads as if
`INSTALLED_APPS` order is what this story's override point depends on, when the real, documented
mechanism (`docs/account-center.md`, research R6) is the ordinary Django app-template convention.
Verified empirically before writing the test: a throwaway probe against
`engines['django'].get_template`, and confirmed non-tautological by removing the fixture and
watching the test fail against the real packaged page's content before restoring it.

**Revisit if**: a later story needs to override more than one packaged template in the same test
module — at that point a small fixture app pays for itself and this per-test `DIRS` override stops
being the cheaper option.

### D16 — Two pre-existing tests are rewritten to describe the sign-in page this story introduces

**ADR:** none — test maintenance following the address change that ADR 0024 records.

**Ambiguous because** the guardrail on modifying tests that existed before the branch exists to
stop a failing assertion being edited into a passing one. Both of these tests went red on this
branch, and both edits are to their assertions.

**Chosen**: rewrite both, and record here why neither is a weakening.

`tests/urls_without_logout.py` exists to describe a project that provides no `account_logout`
name, and it did so by including `mvp.urls`. Mounting that URLconf now always registers the name,
so the configuration supplied exactly what it was built to withhold and the test asserting the
shell's log-out row is absent could never pass again. It now wires the landing page up directly.
The behaviour under test — the row is absent rather than dead when the name does not resolve — is
untouched, and the test still fails if the shell's guard is removed.

`TestAccountCenterView::test_anonymous_request_is_redirected_to_sign_in` asserted the redirect
lands on `/accounts/login/`, Django's default. D12 points `LOGIN_URL` at the packaged page, so
that address no longer resolves to anything at all, and the assertion had stopped describing
where an unauthenticated visitor goes. It now names the packaged sign-in page, and additionally
asserts the old default is *not* the destination, so the test still distinguishes the two.

**Why.** The claim each test makes is unchanged. What changed underneath both is the address of
the sign-in page, which is the whole subject of this feature. Leaving either as it was would
require reverting D12.

**Also triaged, no action**: `tests/test_components/test_sidebar_footer.py` and
`tests/test_components/test_sidebar_user_menu_admin_link.py` are flagged for modified lines that
are `ruff format` line-wrapping of assertions whose text is byte-identical, alongside new test
classes. No assertion changed meaning.

### D17 — `allauth_installed` moves into `tests/conftest.py`, keyed off `request.module`

**ADR:** none — where a test fixture lives, sealed inside the test suite.

**Ambiguous because** the guardrail on touching a pre-existing test exists to stop a story quietly
reaching into test infrastructure it does not own, and `allauth_installed` (T011) lived at module
scope in `tests/test_urls.py` — invisible to `tests/test_views/test_account.py`, which T015 needs
it from.

**Chosen**: move `allauth_installed` and its `_reload_urlconfs` helper to `tests/conftest.py`.
`_reload_urlconfs` now takes the module to rebuild as a parameter instead of reading
`sys.modules[__name__]`, and the fixture passes `request.module` — pytest's own name for the
module of the test currently requesting it. No assertion in `tests/test_urls.py` changed; its
seven allauth-dependent tests pass in both fixed and random order after the move.

**Why.** Importing a fixture across test modules is worse than moving it: it hides where the
fixture actually lives from anyone reading either file, and pytest's own convention for a fixture
more than one module needs is `conftest.py`. `sys.modules[__name__]`, evaluated where the function
was originally *defined*, only ever meant "`tests/test_urls.py`" — moved as-is to `conftest.py` it
would silently reload the wrong module for every caller. `request.module` is the caller's module
regardless of where the fixture is defined, which is exactly "the test's own URLconf module" this
mechanism was already built to describe (T011), generalising to both callers with no special case
for either.

## Preferences

Ambiguities resolved while the specification was written, with what was chosen and why.

### D1 — The language switcher writes the preference

The shell already has a language switcher, which posts to Django's `set_language` view and is
remembered per browser. For a signed-in person, a choice made there
also becomes their stored language preference (FR-008). The alternative, leaving the switcher
per-browser, makes the stored preference win on the next sign-in or in another browser, so the
switcher would appear to undo itself. Treating both as one choice is what a person expects.

**ADR:** none — a behaviour of one view, documented on the Account Center page.

### D2 — The theme stays in the browser

The shell's theme switch keeps its choice in the browser today. Moving it to a stored preference
would change how an existing, delivered feature behaves for every project, and nobody has asked
for it. It is left out of scope, and a later change can move it once preferences exist.

**ADR:** none — a scope boundary for this feature, nothing built on it.

### D3 — The timezone is a searchable Tom Select control

The timezone is django-timezone-field's `TimeZoneFormField` drawn with django-mvp-forms' `TimeZoneSelect` (0.10.0), a searchable Tom Select control with the zones grouped by region (Sam, 2026-11-10: the field belongs in django-mvp-forms, built on django-timezone-field). django-mvp declares no timezone choices of its own. The field cleans to a `ZoneInfo`, which django-object-preferences 0.3.1 stores as the zone's name and reads back as a `ZoneInfo`, so the middleware activates it directly. Tom Select ships with django-mvp-forms (0.9.0), so G14 holds, and the page merges every group's media.

**ADR:** none — a widget choice local to this page.

### D4 — The language switcher posts to a small view of django-mvp's own

Django's `set_language` cannot be told to save a preference. A view in `mvp.urls` saves the
signed-in person's choice and then calls Django's view, so the cookie, the redirect and the
validation stay Django's.

**ADR:** none — local to the language view, documented on the Account Center page.

### D5 — Preferences are for signed-in people only

A visitor who is not signed in has no account to store choices on. They keep what Django and the
shell do today: the browser's language, the language switcher's cookie, and the project's
timezone.

**ADR:** none — a scope boundary for this feature.

### D6 — The design review's findings and what was done

- **The landing page is never empty now (high).** The preferences card supersedes the empty card region FS-013 first shipped with. T006 updates the three tests, the docs section and the docstring that assert it.
- **The person's language is put back after each request (high).** Without `LocaleMiddleware`, nothing else resets the active language per thread. The middleware restores the previous language and sets `Content-Language` itself.
- **The language view enforces CSRF itself**, with `csrf_protect` and `require_POST`, because Django's `set_language` relies on the project's middleware.
- **`mvp.E004`'s hint names the mixin**, so an upgrading project learns both steps on its first startup.
- **The language view stores nothing when the project offers one language**, where the group has no language field.
- **The timezone choices are built once per process.**
- **No `locale_of` helper and no unloadable-zone fallback.** The first had one caller, the second could not happen. `language` is `required=False`.
- **SC-002 was wrong as written** ("no new setting"). Sam approved the correction at plan approval: two installation lines.

**ADR:** docs/adr/0042-every-user-model-carries-preferences.md for the required field; the review's other remedies are local to this feature.

### D7 — Two existing test files change, and why

`tests/test_views/test_account.py` (three tests asserting an empty card region) and `tests/test_menus.py` (one test listing the Account Center menu's entries) assert what FS-013 first delivered: an Account Center with no card and only its landing entry. The preferences requirement FR-001 adds the preferences card and menu entry that every project now has, so each assertion changes to expect them. No assertion was weakened: each still pins the exact list or count.

**ADR:** none — local to this feature, nothing downstream inherits it.

## Where the code differs

- **The sign-in pages stand down for django-mvp-accounts, not for allauth** (sign-in D1, D7, D17;
  research R1, R7, R8, R11). `mvp/urls.py` guards the `account_login` and `account_logout` entries
  with `app_is_installed("mvp_accounts")`, not `app_is_installed("allauth.account")`, and the two
  entries sit at `account/login/` and `account/logout/` in the URLconf itself. `django-allauth` is
  no longer in the test dependency group in `pyproject.toml`, the `allauth_installed` fixture and
  its `_reload_urlconfs` helper are gone from `tests/conftest.py`, and the mount-order tests are
  gone from `tests/test_urls.py`. Why, from #896 ("Stand the development sign-in pages down for
  django-mvp-accounts, and drop django-allauth", 2026-12-13), its changelog entry and the amended
  `docs/adr/0024-a-stand-in-page-withdraws-when-the-real-app-arrives.md`: django-mvp-accounts
  supplies the real sign-in and sign-out pages under the same two names, so installing it is what
  stands the packaged pages down; this package has no dependency on any account app, at runtime or
  in development; and the stand-down is a one-line check on `INSTALLED_APPS`, with
  django-mvp-accounts' own tests exercising its pages. D1's closing point is reversed as a result:
  the guard is now keyed on the companion package rather than on allauth. A project that installs
  django-allauth without django-mvp-accounts now gets both packages' pages under the same two
  names, and the changelog tells it to install django-mvp-accounts or leave `mvp.urls` out.
- **`mvp.urls` is included at the site root, not at a prefix the project chooses** (area D2; the
  research finding that the package ships no URLconf). A project includes it with
  `path("", include("mvp.urls"))` and each route picks its own address, so the Account Center's
  pages stay at `/account/` (`mvp/urls.py` module docstring). Changed in #398 (2026-09-24) and
  recorded in `docs/adr/0027-the-package-urlconf-is-mounted-at-the-site-root.md`, which supersedes
  the mounting part of ADR 0019. The rest of 0019 still applies: no namespace, and including the
  URLconf is the only switch.
- **Cards arrive through a template block, not an application-configuration walk** (area research
  "Card contribution"; D12, D16; the code review's COR-001 and COR-002). `AccountCenterView` in
  `mvp/views/account.py` has no `get_context_data`: nothing walks `apps.get_app_configs()`, and
  there is no `account_center_card_template` or `account_center_card_context`.
  `mvp/templates/mvp/account/overview.html` declares `{% block account.cards %}` inside
  `#account-center-cards`, and an app contributes by shipping its own `mvp/account/overview.html`
  that extends the same name and adds to the block through `{{ block.super }}`. The maintainer cut
  the attribute walk while reviewing the delivering pull request (2026-09-14, #338): Django
  resolves a same-name `{% extends %}` to the next template in the loader path, so apps chain
  through one block, which composes across several apps, the reason the walk existed. The demo's
  `demo/account_showcase` app moved to the block the same way. The block is no longer empty: it
  holds the Preferences card (preferences D6).
- **There is no navigation panel beside the area's pages** (area D6, D10, D11; the research
  finding that the responsive behaviour is a class swap at the shell's breakpoint; COR-004).
  `<c-account.nav>` was folded into `mvp/account/base.html` (2026-09-14) and then removed when the
  Account Center became the first mounted app (#408): `AccountCenterApp` in `mvp/views/account.py`
  declares `menu = AccountCenterMenu`, and on the area's pages the shell's sidebar draws that menu
  under a "Back to *site name*" link (FS-014). `mvp/account/base.html` draws no second navigation,
  so the two-column layout and the separate "Account navigation" landmark are gone; that label is
  now the menu's own `extra_context` label in `mvp/menus.py`.
- **The landing entry's icon is `account_center`, not `overview`** (area D11). `AccountCenterMenu`
  in `mvp/menus.py` gives its `overview` entry `"icon": "account_center"`, changed when the entry
  was relabelled "Account Center" (2026-09-27).
- **The introduction is `page_lead`, not `page_subtitle`** (area D13). `AccountCenterView` sets
  `page_lead`, and `overview.html` renders it in the `lead` slot of `<c-mvp.page.title>`.
  `page_subtitle` was renamed `page_lead`, with no deprecation, when the page title gained its
  eyebrow, lead and actions (#595, 2026-10-23).
- **The timezone is not a choice built from `zoneinfo.available_timezones()`** (preferences
  research, Approach step 3). `LocalePreferences.timezone` in `mvp/preferences.py` is
  django-timezone-field's `TimeZoneFormField` with django-mvp-forms' `TimeZoneSelect`. Preferences
  D3 records why (the maintainer, 2026-11-10: the field belongs in django-mvp-forms, built on
  django-timezone-field).
