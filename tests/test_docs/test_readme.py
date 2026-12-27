"""A project built from the README's quick start passes its checks and draws a page.

The settings, URLs, user model and template are the README's own text, run in a
fresh interpreter, so a line the quick start leaves out fails here the way it
fails a newcomer.
"""

import re
import subprocess
import sys
import textwrap

from tests.test_docs.documents import ROOT, code_blocks

PREAMBLE = """
SECRET_KEY = "x"
DEBUG = True
ALLOWED_HOSTS = ["*"]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
ROOT_URLCONF = "project_urls"
STATIC_URL = "static/"
USE_I18N = True
LANGUAGES = [("en", "English"), ("de", "German")]
"""

#: What every Django project has and a README quick start does not repeat: the
#: contrib apps, the middleware around the lines it shows, and two processors.
POSTAMBLE = """
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    *INSTALLED_APPS,
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    *MIDDLEWARE,
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.common.CommonMiddleware",
]
TEMPLATES[0].update(
    BACKEND="django.template.backends.django.DjangoTemplates",
    DIRS=[TEMPLATE_DIR],
    APP_DIRS=True,
)
TEMPLATES[0]["OPTIONS"]["context_processors"] = [
    "django.contrib.auth.context_processors.auth",
    "django.contrib.messages.context_processors.messages",
    *TEMPLATES[0]["OPTIONS"]["context_processors"],
]
"""

URLS_TAIL = """
from django.views.generic import TemplateView

urlpatterns.append(path("", TemplateView.as_view(template_name="dashboard.html")))
"""

START = """
import sys
sys.path.insert(0, {path!r})
import os
os.environ["DJANGO_SETTINGS_MODULE"] = "project_settings"
import django
django.setup()
from django.core.management import call_command
call_command("check", fail_level="ERROR")
from django.test import Client
client = Client()
for url, expected in {pages!r}.items():
    response = client.get(url)
    assert response.status_code == 200, (url, response.status_code)
    assert expected in response.content.decode(), (url, expected)
print("ok")
"""


def quick_start() -> dict[str, str]:
    """Return the README's quick start code, keyed by what each block is."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    section = text.split("## Quick start", 1)[1].split("\n## ", 1)[0]
    found = {}
    for block in code_blocks(section):
        first = block.source.lstrip().splitlines()[0]
        if first.startswith("# settings.py"):
            found["settings"] = block.source
        elif first.startswith("# urls.py"):
            found["urls"] = block.source
        elif first.startswith("# accounts/models.py"):
            found["models"] = block.source
        elif block.language == "html":
            found["page"] = block.source
    return found


def without_ellipsis(source: str) -> str:
    """Drop the lines of a block that only say the rest of the file goes here."""
    return "\n".join(
        line for line in source.splitlines() if line.strip() not in {"...", "...,"}
    )


def installed_apps(path: str) -> set[str]:
    """Return the apps the first ``INSTALLED_APPS`` list in a document names."""
    text = (ROOT / path).read_text(encoding="utf-8")
    for block in code_blocks(text):
        if "INSTALLED_APPS = [" in block.source:
            listed = block.source.split("INSTALLED_APPS = [", 1)[1].split("\n]", 1)[0]
            return set(re.findall(r'"([\w.]+)"', listed))
    raise AssertionError(f"{path} has no INSTALLED_APPS list")


class TestReadmeQuickStart:
    def test_a_project_set_up_from_the_readme_passes_its_checks_and_draws_a_page(
        self, tmp_path
    ):
        blocks = quick_start()
        assert set(blocks) == {"settings", "urls", "models", "page"}
        (tmp_path / "accounts").mkdir()
        (tmp_path / "accounts" / "__init__.py").write_text("")
        (tmp_path / "accounts" / "models.py").write_text(blocks["models"])
        (tmp_path / "templates").mkdir()
        (tmp_path / "templates" / "dashboard.html").write_text(blocks["page"])
        (tmp_path / "project_urls.py").write_text(
            "from django.urls import include, path\n"
            + without_ellipsis(blocks["urls"])
            + URLS_TAIL
        )
        settings = without_ellipsis(blocks["settings"]).replace(
            '"your_app"', '"accounts"'
        )
        (tmp_path / "project_settings.py").write_text(
            PREAMBLE
            + f"TEMPLATE_DIR = {str(tmp_path / 'templates')!r}\n"
            + settings
            + POSTAMBLE
        )
        pages = {"/": "Dashboard", "/account/login/": "development"}

        result = subprocess.run(  # noqa: S603 - the interpreter running a script this test wrote
            [
                sys.executable,
                "-c",
                textwrap.dedent(START.format(path=str(tmp_path), pages=pages)),
            ],
            capture_output=True,
            text=True,
            cwd=tmp_path,
            check=False,
        )

        assert result.returncode == 0, result.stderr[-3000:]
        assert result.stdout.strip().endswith("ok")

    def test_the_setup_lists_name_the_same_apps(self):
        full = installed_apps("docs/getting-started.md")
        needed = {name for name in full if not name.startswith("django.contrib")}
        needed -= {"your_app"}

        for path in ("README.md", "skills/django-mvp/SKILL.md"):
            missing = needed - installed_apps(path)

            assert not missing, f"{path} leaves out {sorted(missing)}"
