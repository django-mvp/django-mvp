# 0050 — Playgrounds are for documentation and change only the settings a form declares

**Status:** accepted

**Date:** 2026-12-10

## Decision

A view with `PlaygroundMixin` lets any visitor change its settings from the address or a
panel. The package does not refuse to run a playground when `DEBUG` is off. The guide warns
against putting one on a production site, and who may open a playground is the project's
decision, made with its own URL configuration and login rules.

What a visitor can change is limited by the settings form. The mixin reads a name from the
request only when the form declares a field of that name. Each field names the one attribute,
dict key, preset or context variable it changes, and a value the field refuses is ignored.
Nothing else on the view or in its context is reachable from the request.

## Why

The hosted demo is the main place playgrounds are meant to run, and it runs with `DEBUG` off. A
guard on that setting would switch the feature off where it is wanted, and a project that puts a
playground on a public site has chosen to. Because the form is the whole surface, a developer
can see exactly what a visitor can change by reading one class.
