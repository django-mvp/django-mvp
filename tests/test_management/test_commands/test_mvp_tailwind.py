"""Tests for the ``mvp_tailwind`` command and the packaged Tailwind sources.

The command builds a project's stylesheet from every installed app that names
a Tailwind stylesheet on its AppConfig (FS-002, docs/styling.md).
"""

import os
import re
import runpy
from io import StringIO
from pathlib import Path

import daisy_cotton
import pytest
from django.apps import apps
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

import mvp.config
from tests import testapp_tailwind_first, testapp_tailwind_second
from tests.daisy_cotton_classes import safelisted_classes

FIRST = "tests.testapp_tailwind_first"
SECOND = "tests.testapp_tailwind_second"
MISSING = "tests.testapp_tailwind_missing"
IMPORT = re.compile(r'^@import "(?P<path>.+)";$', re.MULTILINE)


@pytest.fixture
def entry(tmp_path):
    """A project's entry stylesheet, with ``_apps.css`` to be written beside it."""
    path = tmp_path / "tailwind.css"
    path.write_text('@import "tailwindcss" source(none);\n@import "./_apps.css";\n')
    return path


def run(entry, *args):
    """Run the command against an entry stylesheet and return what it printed."""
    out = StringIO()
    call_command("mvp_tailwind", *args, "-i", str(entry), stdout=out)
    return out.getvalue()


def imported(entry):
    """Return the stylesheets ``_apps.css`` imports, in the order it imports them."""
    text = (entry.parent / "_apps.css").read_text()
    return [Path(match["path"]) for match in IMPORT.finditer(text)]


class TestApps:
    def test_lists_every_installed_app_that_names_a_stylesheet(self, entry):
        with override_settings(INSTALLED_APPS=[*apps_installed(), FIRST]):
            output = run(entry)

        assert FIRST in output
        assert "django.contrib.auth" not in output

    def test_writes_the_stylesheet_of_django_mvp_without_being_asked(self, entry):
        run(entry)

        mvp_config = apps.get_app_config("mvp")
        assert (Path(mvp_config.path) / mvp_config.tailwind_css).resolve() in imported(
            entry
        )

    def test_imports_each_app_once(self, entry):
        with override_settings(INSTALLED_APPS=[*apps_installed(), FIRST, SECOND]):
            run(entry)

        paths = imported(entry)
        assert len(paths) == len(set(paths))

    def test_imports_the_first_installed_app_last(self, entry):
        with override_settings(INSTALLED_APPS=[FIRST, SECOND, *apps_installed()]):
            run(entry)

        paths = imported(entry)
        first, second = (
            Path(package.__file__).parent / "tailwind" / "index.css"
            for package in (testapp_tailwind_first, testapp_tailwind_second)
        )
        assert paths.index(second.resolve()) < paths.index(first.resolve())
        assert paths[-1] == first.resolve()

    def test_a_named_file_that_is_missing_stops_with_the_apps_name(self, entry):
        with (
            override_settings(INSTALLED_APPS=[*apps_installed(), MISSING]),
            pytest.raises(CommandError, match=re.escape(MISSING)),
        ):
            run(entry)

    def test_a_missing_entry_stylesheet_stops(self, tmp_path):
        with pytest.raises(CommandError, match="entry"):
            run(tmp_path / "absent.css")

    def test_scans_the_installed_daisy_cotton_templates(self, entry):
        run(entry)

        templates = Path(daisy_cotton.__file__).resolve().parent / "templates"
        assert (
            f'@source "{templates.as_posix()}";'
            in (entry.parent / "_apps.css").read_text()
        )

    def test_leaves_an_unchanged_apps_file_untouched(self, entry):
        run(entry)
        apps_file = entry.parent / "_apps.css"
        os.utime(apps_file, ns=(1_000_000_000, 1_000_000_000))

        run(entry)

        assert apps_file.stat().st_mtime_ns == 1_000_000_000

    def test_rewrites_the_apps_file_when_the_installed_apps_change(self, entry):
        run(entry)
        before = (entry.parent / "_apps.css").read_text()

        with override_settings(INSTALLED_APPS=[*apps_installed(), FIRST]):
            run(entry)

        assert (entry.parent / "_apps.css").read_text() != before


class TestBuild:
    @pytest.fixture
    def tailwind(self, monkeypatch):
        """Stand in for the Tailwind CLI and record how it was run."""
        calls = []

        def fake_run(command, **kwargs):
            calls.append((command, kwargs))
            return type("Completed", (), {"returncode": 0})()

        monkeypatch.setattr(
            "mvp.management.commands.mvp_tailwind.subprocess.run", fake_run
        )
        monkeypatch.setattr(
            "mvp.management.commands.mvp_tailwind.shutil.which", lambda name: "/bin/npx"
        )
        return calls

    def test_build_writes_the_apps_file_then_runs_tailwind_once(
        self, entry, tailwind, tmp_path
    ):
        run(entry, "build", "-o", str(tmp_path / "app.css"))

        command = tailwind[0][0]
        assert len(tailwind) == 1
        assert (entry.parent / "_apps.css").is_file()
        assert str(entry) in command
        assert str(tmp_path / "app.css") in command
        assert "--minify" not in command
        assert "--watch" not in command

    def test_minify_is_passed_on(self, entry, tailwind):
        run(entry, "build", "--minify")

        assert "--minify" in tailwind[0][0]

    def test_watch_is_passed_on(self, entry, tailwind):
        run(entry, "watch")

        assert "--watch" in tailwind[0][0]

    def test_defaults_come_from_the_setting(self, entry, tailwind, tmp_path):
        with override_settings(
            MVP_TAILWIND={"input": str(entry), "output": str(tmp_path / "set.css")}
        ):
            out = StringIO()
            call_command("mvp_tailwind", "build", stdout=out)

        command = tailwind[0][0]
        assert str(entry) in command
        assert str(tmp_path / "set.css") in command

    def test_a_failed_build_stops_the_command(self, entry, monkeypatch):
        monkeypatch.setattr(
            "mvp.management.commands.mvp_tailwind.subprocess.run",
            lambda command, **kwargs: type("Completed", (), {"returncode": 2})(),
        )
        monkeypatch.setattr(
            "mvp.management.commands.mvp_tailwind.shutil.which", lambda name: "/bin/npx"
        )

        with pytest.raises(CommandError, match="2"):
            run(entry, "build")

    def test_build_without_node_stops(self, entry, monkeypatch):
        monkeypatch.setattr(
            "mvp.management.commands.mvp_tailwind.shutil.which", lambda name: None
        )

        with pytest.raises(CommandError, match="npx"):
            run(entry, "build")


class TestPreset:
    def test_safelists_the_classes_only_settings_name(self):
        """A project's own build scans the package's templates, not its
        settings module, so a class that is only a setting's default has to be
        safelisted or the region it styles is left without it."""
        directory = Path(apps.get_app_config("mvp").path) / "tailwind"
        stylesheet = "\n".join(
            path.read_text(encoding="utf-8") for path in directory.glob("*.css")
        )
        packaged = runpy.run_path(str(Path(mvp.config.__file__)))["MVP_CONFIG"]
        named = set(packaged["layout"]["navbar"]["class"].split())

        assert named <= safelisted_classes(stylesheet)


def apps_installed():
    """Return the installed apps of the test settings, by dotted name."""
    return [config.name for config in apps.get_app_configs()]
