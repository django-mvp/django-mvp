# Feature Specification: Nav picker

**Feature Branch**: `051-nav-picker`

**Created**: 2026-12-04

**Status**: Draft

**Serves**: G2 (a component library covering what a data-centric web application needs, with
small attribute APIs and deliberately limited variation)

**Roadmap**: none. No roadmap item covers a search over a server's links. This may be a gap in the
roadmap.

**Issue**: https://github.com/django-mvp/django-mvp/issues/815

**Input**: A search box over links that a server finds, like a code host's repository switcher.
The picker has no frame of its own: a developer puts it in a dropdown, a card, a sidebar or a
dialog. It is built from parts (`<c-nav-picker>`, `<c-nav-picker.search>`, `<c-nav-picker.menu>`
and `<c-nav-picker.show-more>`) and draws only the parts put inside it. It asks a search address
for links as the person types and reads a paginated answer in Django REST framework's shape.

After this feature, a developer puts a nav picker anywhere on a page, pointed at any address that
searches a list, and arranges its parts where they want them. A person using the site finds a link
by typing and loads the server's next page of links with Show more. A developer can list the links
under a heading for each value of a field, and can draw each row themselves.

The look and the behaviour are already agreed on the design reference at
https://github.com/django-mvp/django-mvp/issues/807. How it is built is left to research and
planning, with the notes in `planning-notes.md`.

## Clarifications

### Session 2026-12-04

All answered from the issue and the agreed design. The reasoning for each is in `decisions.md`.

- Q: When does the picker ask the server, and what does it ask? → A: Once with no search words
  when the page loads, and again each time the person stops typing for a moment. The search words
  go in a query parameter, `q` unless the developer renames it, added to the developer's address
  with every parameter it already carries kept (D2).
- Q: What shape must the server's answer have? → A: JSON in the shape of a paginated Django REST
  framework list: the links under one key and the next page's address under another, `results`
  and `next` unless the developer renames them. Nothing else in the answer is read. The server
  does not have to use Django REST framework (D3).
- Q: What happens to an answer that arrives late? → A: An answer to a search that a later search
  has overtaken is thrown away, so the list always shows the latest search (D4).
- Q: What does the person see while waiting, on a failure and when nothing is found? → A: A note
  for each. On a failure the links already shown stay where they are (D5).
- Q: Does a new search keep the pages Show more added? → A: No. A new search starts the list
  again from its first page (D6).
- Q: Where does a link with no value for the grouping field go? → A: Into a group with no
  heading, placed in the order its first link appeared, like any other group (D7).
- Q: Does the picker handle the keyboard itself? → A: No. Every row is a link, reached with Tab
  like any other. Moving focus into the search when a dropdown or dialog opens is the host page's
  own business (D8).
- Q: Is the picker split into a developer's story and a person's story? → A: Yes. The issue's
  first item, a developer placing the picker and a person searching with it, is two stories, so
  the four agreed items make five stories (D1).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A developer puts a nav picker on a page (Priority: P1)

A developer building on django-mvp gives people a quick way to jump to one of many records, such
as their projects. They put `<c-nav-picker>` wherever it belongs, inside a dropdown, a card, a
sidebar or a dialog, and point it at an address that searches a list and answers in Django REST
framework's paginated shape, with any fixed parameters, such as a page size, written into the
address. Inside it they place the parts they want, in any order and mixed with their own markup:
the search box, the list of links and the Show more button. Where their server uses other names,
they rename the search parameter and the keys of the answer. They set the search box's
placeholder, what the list says when nothing is found, and the Show more button's label.

**Why this priority**: Nothing else in the feature can happen until a developer has placed a
picker and pointed it at an address.

**Independent Test**: In a test project, render a picker with each of its parts against a search
address that answers in Django REST framework's paginated shape, then check that the page asks
that address and lists the links it answers with. Render it again with the parameter and the
answer's keys renamed against an address that uses those names, and with only some of the parts.

**Acceptance Scenarios**:

1. **Given** a picker pointed at an address with the search box and the list inside it,
   **When** the page loads, **Then** the address is asked once with no search words and the links
   it answers with are listed.
2. **Given** a picker whose address already carries parameters, such as a page size, **When** it
   asks the address, **Then** those parameters are sent unchanged alongside the search words.
3. **Given** a picker with its search parameter renamed, **When** a person types, **Then** the
   words are sent under that name and not under `q`.
4. **Given** a picker with the answer's keys for the links and the next page renamed, **When** the
   server answers under those keys, **Then** the links are listed and Show more fetches the next
   page from the renamed key.
5. **Given** a picker holding only some of its parts, **When** the page is drawn, **Then** only
   those parts appear, and the picker adds no frame, heading or other markup of its own.
6. **Given** a picker whose parts sit apart, with the developer's own markup between them, such
   as the search box in a card's header and Show more in its footer, **When** a person searches
   and loads more, **Then** every part acts on the same search.
7. **Given** a developer's own placeholder, nothing-found message and Show more label, **When**
   the picker is drawn, **Then** each is used in place of the package's default, and the
   placeholder is also the search box's accessible name.
8. **Given** two pickers on one page pointed at different addresses, **When** a person searches
   in one, **Then** the other's list and requests are unchanged.
9. **Given** a project that loads django-mvp's packaged base template, **When** a page holds a
   picker, **Then** every script it needs comes with the package, and nothing is fetched from
   another site.

---

### User Story 2 - A user finds a link by typing (Priority: P1)

A person using a site built on django-mvp opens wherever the developer put the picker, sees the
first links the server offers, and types a few words. After a short pause the list shows the
links the server found for those words. They follow a link with a click or a tap, or reach it with
Tab and open it with Enter. While the server is being asked they see that it is working, and if
nothing matches or the server cannot be reached, a note tells them so.

**Why this priority**: This is what the feature is for.

**Independent Test**: In the demo, type a project's name into each example at desktop and phone
width, check the list narrows to matching projects, follow one with the mouse and another with
the keyboard alone, then type words that match nothing.

**Acceptance Scenarios**:

1. **Given** a picker on a page, **When** a person types words and pauses, **Then** the server is
   asked once with those words and the list is replaced by the links it answers with.
2. **Given** a person typing several characters in quick succession, **When** they pause, **Then**
   the server is asked for the words as they stand at the pause, not once per character.
3. **Given** a search still waiting for its answer, **When** the person changes the words and a
   later answer arrives first, **Then** the list shows the later search's links and the earlier
   answer, arriving after, changes nothing.
4. **Given** a search waiting for its answer, **When** the person looks at the picker, **Then** a
   loading note is shown, and it goes once the answer arrives.
5. **Given** a search the server answers with no links, **When** the answer arrives, **Then** the
   nothing-found note is shown in place of the list.
6. **Given** a server that answers with an error or cannot be reached, **When** a search is made,
   **Then** a note says the results could not be loaded, and links already listed stay listed.
7. **Given** a listed link with the default row, **When** a person reaches it with Tab and presses
   Enter, or clicks or taps it, **Then** the browser goes to that link's address.
8. **Given** a link whose label is longer than the list is wide, **When** it is listed with the
   default row, **Then** the label stays on one line within the list.
9. **Given** the person clears the search box, **When** they pause, **Then** the list goes back to
   the links the server offers with no search words.

---

### User Story 3 - A user loads more links with Show more (Priority: P2)

A person who has not found what they want among the first page of links presses Show more, and the
server's next page of links is added under the ones already listed. They can keep pressing it
while the server has more pages.

**Why this priority**: Most searches find the link on the first page. Show more matters when they
do not, or when a person browses without typing.

**Independent Test**: In the demo, against a search with more links than fit on one page, press
Show more until it goes, and check every link the server holds was listed once, in the server's
order.

**Acceptance Scenarios**:

1. **Given** an answer that names a next page, **When** it is shown, **Then** Show more is offered.
2. **Given** Show more is offered, **When** the person presses it, **Then** the next page's address
   is asked and its links are added after the links already listed, which stay where they are.
3. **Given** an answer that names no next page, **When** it is shown, **Then** Show more is not
   offered.
4. **Given** a request is waiting for its answer, **When** the person looks at the picker,
   **Then** Show more is not offered until the answer arrives.
5. **Given** a list that Show more has added pages to, **When** the person changes the search
   words, **Then** the list starts again from the first page of the new search.
6. **Given** a next page that fails to load, **When** the answer arrives, **Then** a note says the
   results could not be loaded and the links already listed stay listed.

---

### User Story 4 - A developer lists the links under headings (Priority: P3)

A developer whose links fall into groups, such as projects belonging to teams, passes `group`, a
dotted path into each result such as `owner.name`. The picker lists the links under a heading for
each value of that field, in the order the values first appear in the server's answer.

**Why this priority**: Grouping helps a long list, but a picker without it is already complete.

**Independent Test**: In a test project, render a grouped picker against an address whose answer
holds links with several values at the path, interleaved, and check each value has one heading
with its links under it, in order of first appearance. Load the next page and check its links
join the headings already there.

**Acceptance Scenarios**:

1. **Given** a picker with `group` set to a dotted path, **When** the answer arrives, **Then** each
   distinct value at that path is a heading, with the links holding that value listed under it.
2. **Given** links whose values appear in the order B, A, B, **When** they are listed, **Then** the
   heading for B comes before the heading for A, and both B links sit under B.
3. **Given** a grouped list, **When** Show more adds a page whose links hold a value already
   headed, **Then** those links join that heading, and a new value gets a new heading after the
   existing ones.
4. **Given** a link with no value at the path, **When** it is listed, **Then** it is listed with
   the other links that have none, under no heading.
5. **Given** a picker with no `group`, **When** the answer arrives, **Then** the links are listed
   with no headings, in the server's order.

---

### User Story 5 - A developer draws each row (Priority: P2)

A developer whose results carry more than a label and an address, such as a description, a lock
on private records or the owning team, draws the row themselves. They put an Alpine template for
the whole row, its link included, inside the list part, and read the result through `item`. The
picker repeats it for every link it lists, under headings when the picker is grouped.

**Why this priority**: The default row is deliberately minimal, since the shape of a server's data
is unknown, and most developers are expected to draw their own.

**Independent Test**: In a test project, render a picker whose list part holds a row template
reading several fields of `item`, and check each listed result is drawn from that template with
its own values, and the default row is not drawn.

**Acceptance Scenarios**:

1. **Given** a list part holding a row template, **When** links are listed, **Then** each row is
   drawn from that template with `item` set to its own result, and the default row is not drawn.
2. **Given** a row template that reads fields other than the label and the address, **When**
   links are listed, **Then** each row shows its own result's values.
3. **Given** a grouped picker with a row template, **When** links are listed, **Then** the
   developer's rows appear under their headings.
4. **Given** a row template, **When** Show more adds a page, **Then** the added links are drawn
   from the same template.

---

### Edge Cases

- An answer missing the links key lists nothing and shows the nothing-found note. An answer
  missing the next page key, or naming none, offers no Show more.
- A next page's address may be absolute or relative to the page, as Django REST framework and
  hand-written views answer.
- A picker inside a closed dropdown or dialog asks its address when the page loads, not when it
  is opened, so its links are ready on opening.
- Typing `/` in the picker's search box types the character. The site search's shortcut, read
  from `assets/js/search.js`, ignores `/` pressed inside a text field, so the two do not clash.
- A picker in a card, with its search box in the card header's `end` slot and Show more in the
  footer: `c-card.header` and `c-card.footer` on `main` both offer that slot, read from
  `mvp/templates/cotton/card/`.
- A row the developer draws is theirs to keep inside the list. The package keeps only the default
  row's label within the list.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The package MUST provide `<c-nav-picker>`, taking the address to search, and its
  parts `<c-nav-picker.search>`, `<c-nav-picker.menu>` and `<c-nav-picker.show-more>`, each working
  anywhere inside the picker, in any arrangement and mixed with other markup (US1).
- **FR-002**: The picker MUST draw only the parts placed inside it, adding no frame or markup of
  its own around them (US1).
- **FR-003**: The picker MUST send the search words under `q`, or under the name a developer
  gives it, added to the developer's address with every parameter the address already carries
  kept (US1, US2).
- **FR-004**: The picker MUST read the server's answer as JSON with its links under `results` and
  the next page's address under `next`, each key renamable by the developer (US1, US3).
- **FR-005**: The search part MUST accept a placeholder, which is also its accessible name. The
  list part MUST accept the message shown when nothing is found. The Show more part MUST accept
  its label. Each MUST have a default (US1).
- **FR-006**: Every script the picker needs MUST ship with the package, and none may be fetched
  from another site (US1).
- **FR-007**: Each picker on a page MUST be independent of the others (US1).
- **FR-008**: The picker MUST ask its address once with no search words when the page loads, and
  again after the person pauses in typing, with the words as they stand (US2).
- **FR-009**: An answer to a search that a later search has overtaken MUST change nothing (US2).
- **FR-010**: The list part MUST show a note while waiting for an answer, a note when the server
  answers with an error or cannot be reached, and the nothing-found message when the answer lists
  no links. On a failure the links already listed MUST stay listed (US2, US3).
- **FR-011**: The default row MUST be a link to the result's `url` reading its `label`, and MUST
  keep a label too long for the list on one line within the list's width (US2).
- **FR-012**: Every row MUST be reachable with Tab and followed with Enter, as an ordinary link.
  The picker MUST NOT add keyboard handling of its own (US2).
- **FR-013**: The Show more part MUST be offered only while the latest answer names a next page
  and no request is waiting, and pressing it MUST add the next page's links after those already
  listed (US3).
- **FR-014**: A new search MUST replace the list with the first page of its own answer (US3).
- **FR-015**: With `group` set to a dotted path, the picker MUST list the links under a heading
  for each value at that path, in the order the values first appear, with links from later pages
  joining the headings already there and links with no value listed under no heading (US4).
- **FR-016**: The list part MUST accept, as its content, a template for the whole row, drawn once
  for each listed result with `item` set to that result, in place of the default row and under
  headings when grouped (US5).

### Key Entities

- **Nav picker**: a search over links that a server finds, holding the address it asks and how
  it reads the answer, with no look of its own beyond the parts placed inside it.
- **Part**: one piece of a nav picker that a developer places inside it: the search box, the list
  of links, or the Show more button.
- **Search address**: the developer's address that answers a search with a page of links and the
  address of the next page.
- **Row**: how one listed result is drawn, by default its label as a link, or the developer's own
  template reading `item`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer adds a working picker over any address that answers in Django REST
  framework's paginated shape without writing any JavaScript.
- **SC-002**: A developer places the picker in a dropdown, a card, a sidebar or a dialog, with
  its parts where they want them, and the picker draws nothing they did not place.
- **SC-003**: A person reaches and follows every listed link with the keyboard alone.
- **SC-004**: The list never shows the answer to a search older than the latest one.
- **SC-005**: The component's demo page shows the picker on its own, in a dropdown, in a card and
  in a dialog, each working at phone and desktop width.

## Assumptions

- Pages without JavaScript are not supported. The picker is an Alpine component and needs
  scripts to work.
- The search runs on the server. The picker does not search in the browser and takes no links
  written into the page.
- The page size is the server's, set by the developer as a parameter in the address.
- The server decides what a person may see. The picker shows whatever the address answers.
- The default row is minimal and shows no mark for the current page.
- Moving focus into the search box when a dropdown or dialog opens is left to the host page.
- The package's own strings are translatable, as the constitution requires of every user-facing
  string.

## Boundary

- No page or screen is added beyond the component's demo page. A full results page for a search,
  a sidebar example and a view that answers searches for the developer are outside this feature.
- The site search dialog (https://github.com/django-mvp/django-mvp/issues/666) is unchanged.
