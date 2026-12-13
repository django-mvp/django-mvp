# 0024 — A stand-in page withdraws when the real application arrives, rather than competing with it

**Status:** accepted

**Date:** 2026-09-22

## Context

The package ships a sign-in and a sign-out page so that a page behind `LoginRequiredMixin` is
reachable while someone is still building. They are deliberately thin: no sign-up, no password
reset, no second factor. The moment a project installs a real account-management application,
those pages have a competitor, and both register the same two URL names at the same prefix.

The obvious reading is that mount order settles it — whichever URLconf is included first wins.
It does not, and the way it fails is silent.

Django resolves a request by walking the URL patterns and taking the **first** match. It reverses
a name by taking the **last** registration of it. Those two rules disagree whenever one name is
registered twice. Every documented way of mounting these two packages puts this URLconf first, so
in practice a request for the sign-in address is answered by the thin packaged page while every
link built with `reverse()` in shipped markup points at the other one.

The addresses are identical strings, so nothing looks wrong. The page renders, the form submits,
a session is created. What is missing is everything the project installed the account-management
app for. Nothing raises, and nothing warns.

## Decision

When `mvp_accounts`, the app of the companion package
[django-mvp-accounts](https://github.com/django-mvp/django-mvp-accounts), is in `INSTALLED_APPS`,
`mvp/urls.py` does not register `account_login` or `account_logout` at all. It is a guard around
the two `path()` entries:

```python
if not app_is_installed("mvp_accounts"):
    urlpatterns += [
        path("account/login/", SignInView.as_view(), name="account_login"),
        path("account/logout/", SignOutView.as_view(), name="account_logout"),
    ]
```

The landing page at `account-center` is unaffected and always registered.

Installing django-mvp-accounts is what stands the packaged pages down. That package supplies the
real sign-in and sign-out pages under the same two names, so a project that installs it gets
them in place of the stand-ins, whatever order the URLconfs are included in.

This generalises: anything this package ships as a stand-in for software a project will eventually
install withdraws when that software appears. It does not try to win a contest of precedence.

## Consequences

Which view answers those two addresses never depends on the order two URLconfs were mounted in.

A project cannot keep the packaged pages alongside django-mvp-accounts. That is intended: wanting
both means wanting two sign-in pages, and the one a person reaches would be decided by something
as incidental as a line's position in a list.

A project that brings its own account app without django-mvp-accounts keeps the packaged pages,
and its app's pages compete with them for the same two names. Such a project leaves `mvp.urls`
out of its URLconf, or names its own pages differently.

This package has no dependency on any account app, at runtime or in development. The stand-down
itself is a one-line check on `INSTALLED_APPS`, and django-mvp-accounts' own tests are where
its pages are exercised.

## Alternatives considered

**Let mount order decide, and document the recommended order.** This is the failure the decision
exists to prevent. It is silent, it depends on a project reading the documentation in the right
order, and the symptom — a sign-in page that works but skips everything the account app offers —
looks like correct behaviour.

**Register the packaged names only as a fallback, checked at reverse time.** Django offers no such
hook, and building one would mean a resolver wrapper the package would then own forever.

**Namespace the packaged names so they cannot collide.** The shell's own markup reverses the bare
names, and so does every page already written against them. Namespacing would break those to
prevent a collision that this guard removes outright.
