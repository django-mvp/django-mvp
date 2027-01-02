# Testing components and templates

django-mvp registers a pytest plugin, `mvp.fixtures`, that a project gets when it installs the
package. Its fixtures render a Cotton component, or a string of Cotton markup, with a request, so a test sees the HTML the component draws. Use them to test a
component of your own, or a template override of one of django-mvp's.

The plugin needs no setup. pytest loads it at start-up, through the `pytest11` entry point, and
your project needs `pytest-django` for the Django settings as for any Django test.

## Render a component

`cotton_render` takes a component's name, written as it is in a tag without the `c-`, and the
component's attributes as keyword arguments. It returns the HTML as a string:

```python
def test_card_header_shows_its_title(cotton_render):
    html = cotton_render("card.header", title="Hello")
    assert "Hello" in html
```

An attribute you pass as a keyword is a string. To give an attribute a value or an object, pass
a `context` dictionary:

```python
def test_header_shows_a_title_from_context(cotton_render):
    html = cotton_render("card.header", {"title": "Hello"})
    assert "Hello" in html
```

## Render a string of markup

`cotton_render_string` compiles a template string that holds Cotton tags and renders it. Use it
when a test needs components inside each other, or a slot:

```python
def test_alert_shows_the_message(cotton_render_string):
    html = cotton_render_string(
        "<c-alert>{{ message }}</c-alert>", context={"message": "Saved"}
    )
    assert "Saved" in html
```

A `request` in the context is used. Without one, the fixture builds a `GET /` request.

## Assert on structure

`cotton_render_soup` and `cotton_render_string_soup` do the same as the two fixtures above and
return the HTML parsed by [Beautiful Soup](https://pypi.org/project/beautifulsoup4/), so a test
can look for an element rather than a piece of text:

```python
def test_card_has_a_titled_header(cotton_render_string_soup):
    soup = cotton_render_string_soup(
        "<c-card><c-card.header title='Orders' />"
        "<c-card.body>Nothing yet</c-card.body></c-card>"
    )
    assert soup.select_one(".card h2").get_text(strip=True) == "Orders"
```

django-mvp does not install Beautiful Soup. A test that asks for either `*_soup` fixture raises
an `ImportError` that names the install command until `beautifulsoup4` is in your test
dependencies:

```bash
pip install beautifulsoup4
```

`mvp.fixtures.beautiful_soup()` returns the `BeautifulSoup` class, or raises the same error, for a
test that parses HTML of its own.

## What the fixtures do not do

They render one component or one string. They do not run a view, the URL configuration or a
browser. Test a page through Django's test client, and use these fixtures for the parts of it.

## Change the configuration in a test

The components read `MVP_CONFIG`. A test changes it with Django's `override_settings`, and
django-mvp rebuilds the merged configuration on its own. See
[Configuration](../configuration.md#changing-the-configuration-in-a-test).
