# FS-017 decisions

Built from:

- https://github.com/django-mvp/django-mvp/blob/c425a0e420c7f890fca28c920318c10eba1e830a/specs/051-nav-picker/decisions.md

Every place the issue is silent, settled while writing the specification from the issue and the
agreed design reference (https://github.com/django-mvp/django-mvp/issues/807, branch
`prototype-nav-picker`, its `PROTOTYPE.md`). How the feature is built is not settled here: that is
research and planning, with the notes in `planning-notes.md`.

## Reading of the issue

A developer puts a nav picker anywhere on a page, pointed at an address that searches a list and
answers in Django REST framework's paginated shape, and places its parts (the search box, the list
and Show more) where they want them. A person types to find a link and loads further pages with
Show more. A developer can list the links under headings by a field's value and can draw each row
with their own template. The picker has no frame of its own, needs JavaScript, searches only on
the server and adds no keyboard handling of its own. Those are decisions recorded on the design
reference and are not reopened here.

The issue's four items are one feature. The other open feature requests in the repository (a
robots file and sitemap, and the size the interface is drawn at) share no scope with it, and it
depends on none of them.

## D1: Five stories for the four agreed items

The issue's first item says two things: a developer places the picker and points it at an address,
and a person finds a link by typing. Each story in a specification names one person, so that item
is two stories, US1 for the developer and US2 for the person. The other three items are one story
each: Show more is what a person does (US3), headings and drawn rows are what a developer does
(US4, US5). The agreed split into one feature built in one pull request is unchanged.

**ADR:** none — how this feature is split into stories, nothing downstream inherits it

## D2: When the server is asked, and with what

From the design reference: once with no words when the page loads, and again after a short pause
in typing. The words go under `q`, renamable with `param`. Fixed parameters such as a page size
are written into the address by the developer and sent with every search. The length of the pause
is a build choice and is not specified.

**ADR:** none — local to the nav picker, the component's reference page records the behaviour

## D3: The shape of the answer

JSON with the links under `results` and the next page's address under `next`, both renamable,
which is the shape a paginated Django REST framework list answers with. The server need not use
Django REST framework: any view answering in that shape works, as the demo's hand-written view
does. Nothing else in the answer, such as `count`, is read.

**ADR:** none — local to the nav picker, the component's reference page records the shape

## D4: Late answers are dropped

From the design reference: an answer to a search that a later search has overtaken changes
nothing. Without it a slow answer for "ri" could replace the list for "rift". This applies to
Show more as well, since it is a request like any other.

**ADR:** none — local to the nav picker's script

## D5: Notes for waiting, failure and nothing found

From the design reference: each state shows a note. A failure, meaning an error status, a
network failure or an answer that is not JSON, keeps the links already listed, so a person can
still follow one they had seen. The failure note goes as soon as the next request starts.

**ADR:** none — local to the nav picker's notes

## D6: A new search starts from its first page

The pages Show more added belong to the previous words. A new search replaces the whole list with
its own first page, as the design reference's script does.

**ADR:** none — local to the nav picker's script

## D7: Links with no value for `group`

A link with nothing at the dotted path is listed with the others that have nothing, under no
heading. That group takes its place in the order its first link appeared, like every other group,
as the design reference's script does. The picker's groupings are called headings in this
specification, since "group" already names what one kind found in the site search (CONTEXT.md).

**ADR:** none — local to the nav picker's grouping

## D8: No keyboard handling, no focus management

From the design reference: every row is a link reached with Tab. The picker moves no highlight
and catches no keys. Moving focus into the search box when a dropdown or dialog opens is left to
the host page, through its own event listeners. The site search keeps its own keyboard, and the
two do not clash (`research.md`).

**ADR:** none — the component's reference page records that it adds no keyboard handling, and no other component inherits the choice

## D9: The default row keeps its label within the list

The design reference cuts a long label short with an ellipsis. The specification states the
behaviour behind it, that the label stays on one line within the list's width, so the check is of
the behaviour and not of a class. It is made by eye, against the design reference (D12). A row the developer draws is theirs to keep inside the list.

**ADR:** none — local to the default row

## D10: Nothing new outside the demo page

The design reference adds only the component's demo page and a demo search address. No results
page, no sidebar example and no package view that answers searches are added. Each would be a
screen or an interface the design reference does not have.

**ADR:** none — scope of this feature only

## D11: A failed new search offers no Show more

The design reference keeps the earlier answer's next page address when a new search fails, so Show
more would add the earlier search's second page under links listed for other words. The script
clears the address when a search that is not Show more fails. The links already listed stay
(D5), and a person can search again. This follows FR-013, which offers Show more only while the
latest answer names a next page.

**ADR:** none — local to this feature, nothing downstream inherits it

## D12: A long label is checked by eye, not by a test

US2 scenario 8 and FR-011 state a layout behaviour, a label kept on one line within the list. The
testing standard asks for no test of layout. The demo's "Default" example lists a 57-character
project name, and the comparison with the design reference at 1280 and 390 wide before the
pull request is marked ready shows it.

**ADR:** none — local to this feature, nothing downstream inherits it

## D13: The browser tests serve the picker from a test URLconf

A picker under test is rendered inside the package's base template by a test URLconf, as the
breadcrumbs' browser tests do, and `page.route` is set before the page loads so the request made on
load is stubbed. Nothing is injected into a running page.

**ADR:** none — local to this feature, nothing downstream inherits it
