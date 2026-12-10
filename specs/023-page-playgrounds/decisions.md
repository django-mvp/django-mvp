# FS-023 decisions

Decisions taken while specifying, where the request and the prototype were silent. Each one says what was open, what was chosen and why.

## The interpretation, taken as agreed

A developer gives any django-mvp view a live Configure panel by adding `PlaygroundMixin` and a settings form. A reader of that page changes the view's settings and watches the page redraw, resets them, and takes a configuration away as a link or as the Python for the view. Boundary: page size Fill (issue 848), Add in a list's title row (849), falsy titles and their breadcrumbs (850), the lead's length (851) and the demo's playgrounds (852) belong to their own issues. Goals: G9 and G12, with G3. The prototype's screens and the maintainer's recorded decisions are agreed.

## Self-resolved

1. **No production guard.** Open: whether a setting should refuse playgrounds when `DEBUG` is off (the prototype left it as a question). Chosen: no guard, a warning in the documentation. Why: the hosted demo (G12) is the main place playgrounds are meant to run, and it runs with `DEBUG` off. A guard there would switch off the feature where it is wanted, and a project that puts a playground on a public site has already chosen to. The panel only accepts the values its form offers. **ADR:** docs/adr/0050-playgrounds-are-for-documentation-and-change-only-declared-settings.md

2. **The info switch with no text of the view's own.** Open: the prototype turned on a generic sentence. Chosen: a view's own info text is what the switch shows. When a view has none, the switch shows the text the settings form declares, which a subclass can replace. Why: it keeps the switch the prototype shows, and the form stays what the page uses.

3. **Context settings in the code.** Open: the prototype wrote them as a comment. Chosen: written as code that runs, so the pasted class draws what the playground draws (FR-025). Why: a comment cannot be copied into a working view, and that is the point of "In your view".

4. **Translatable text and imports in the code.** Open: the prototype wrote lazy text as a plain string and no imports. Chosen: translatable text is marked for translation and the code carries the import lines it needs. Why: the code must run when pasted (FR-025), and the package's own views keep their text translatable.

5. **A site without sessions.** Open: the prototype assumed session support. Chosen: the playground works from the address alone and only keeping a configuration across the page's own links is lost. Why: the address is the main record of a configuration, and requiring sessions for a documentation tool is a needless install step.

6. **The address against the session.** Chosen as the prototype does it: values in the address replace the session's, and an address with none uses the session's. Reset clears both. Why: the session exists so the page's own filters and pager, which drop the address's query, keep the configuration.

7. **Announcing the redraw.** Open: the prototype announced only the changed count. Chosen: assistive technology is told the page was updated after each redraw (FR-016). The wording is the build's.

8. **The size field follows `PageWidth`.** Chosen: `PAGE_WIDTHS` lists the sizes `PageWidth` has, so Fill appears once issue 848 adds it, and this feature does not depend on 848.

9. **Measured on the feature's own test views.** Success criteria are measured on five test views (basic page, list, form, detail, delete) that this feature carries in its test suite, and on its documentation example. The demo's playgrounds belong to issue 852. No demo page is added here.

10. **Where the panel changes form.** The breakpoint between the sheet and the card is part of the prototype's look, carried across with its styles, so the spec states the behaviour (a sheet on a phone, a card at the end on a wide screen) without the width.

11. **The copied class carries the playground's own settings.** Open: FR-024 says the code sets each changed value, but a list, form, detail or delete view needs its `model` and `fields` to route and draw. Chosen: the code first writes the settings the playground class declares in its body, then the changed values. Why: FR-025 and SC-005 ask for code that draws the page when pasted. FR-024 now says so, and US-3 scenario 3 now reads "opened in a new browser session" to agree with FR-022 (approved with the plan).

12. **Text in the code is written with `repr()` and `%` is doubled for model form titles.** Why: a lead can hold a line break, and a title on a form or delete view goes through `%` formatting.

13. **Only declared fields are read from the request.** Why: nothing a reader sends may name an attribute the developer did not put on the settings form. **ADR:** docs/adr/0050-playgrounds-are-for-documentation-and-change-only-declared-settings.md

14. **The stylesheet's growth budget goes from 13 KB to 14 KB.** Open: the compressed stylesheet had 482 bytes of headroom under the budget in `tests/test_smoke.py`, and the panel's styles, carried across from the prototype, add about 720. Chosen: raise the budget by 1 KB and keep the panel's styles as the prototype has them. Why: FR-013 puts the panel's styles in the package's stylesheet, and trimming rules that the agreed screens use would change the look. **ADR:** none, local to this feature.

15. **Tests of this feature changed in the review's fix round.** Open: the tamper check flags `tests/test_playground/test_mixin.py`. Chosen: the edits are the review's own findings against this feature's tests (assertions that pinned wording, one that could not fail, and ones that assumed the whole form is applied). The unchanged-view assertion was checked by breaking the code builder to write a body for no changes: the test went red. **ADR:** none, local to this feature.
