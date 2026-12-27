"""Build a project's Tailwind stylesheet from every installed app that has one.

An app takes part by naming its stylesheet on its AppConfig, relative to the
app's own directory::

    class MvpFormsConfig(AppConfig):
        name = "mvp_forms"
        tailwind_css = "tailwind/index.css"

That file holds what the app adds to the build: an ``@source`` for its own
templates and code, ``@source inline(...)`` for the classes it puts together at
render time, and any CSS of its own. ``@source`` paths in it are read from the
file's own location, so ``@source ".."`` is the app's directory wherever it is
installed.

The project keeps one entry stylesheet of its own, which imports ``_apps.css``
from beside it::

    @import "tailwindcss" source(none);
    @plugin "daisyui" { themes: all; }
    @import "./_apps.css";
    @source "../templates";

Usage::

    python manage.py mvp_tailwind                 # list the apps and write _apps.css
    python manage.py mvp_tailwind build           # write _apps.css, then build
    python manage.py mvp_tailwind build --minify
    python manage.py mvp_tailwind watch           # rebuild on every change

``_apps.css`` holds absolute paths into this machine's site-packages, so it is
rewritten whenever its content changes and belongs in ``.gitignore``. It also
scans daisy-cotton's installed templates, which every django-mvp project needs.
"""

import shutil
import subprocess
from pathlib import Path

import daisy_cotton
from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

__all__ = ["app_stylesheets", "write_apps_file"]


APPS_FILE = "_apps.css"
# Scanned from the installed package, so a project's build styles whatever
# classes daisy-cotton's components write, wherever it is installed.
DAISY_COTTON_TEMPLATES = Path(daisy_cotton.__file__).resolve().parent / "templates"

HEADER = """\
/* Written by `python manage.py mvp_tailwind`. Do not edit: it is rewritten on
   every run, from INSTALLED_APPS, with the paths on this machine. One line per
   installed app that names a stylesheet in its AppConfig.tailwind_css, the
   first-listed app last so its rules win a tie, as its templates do. */
"""


def app_stylesheets():
    """Return ``(app_config, path)`` for every installed app that names one.

    Last-listed app first, so the first app in INSTALLED_APPS is imported last
    and its rules win a tie, as its templates do. Raises CommandError when an
    app names a file that is not there, so a typo fails the build rather than
    dropping its styles.
    """
    found = []
    for config in reversed(list(apps.get_app_configs())):
        relative = getattr(config, "tailwind_css", None)
        if not relative:
            continue
        path = (Path(config.path) / relative).resolve()
        if not path.is_file():
            raise CommandError(
                f"{config.name} names tailwind_css = {relative!r}, "
                f"but {path} does not exist."
            )
        found.append((config, path))
    return found


def write_apps_file(entry, stylesheets):
    """Write ``_apps.css`` beside the entry stylesheet and return its path."""
    lines = [HEADER]
    for config, path in stylesheets:
        lines.append(f"/* {config.verbose_name} ({config.name}) */")
        lines.append(f'@import "{path.as_posix()}";')
    lines.append("/* The classes daisy-cotton's components write. */")
    lines.append(f'@source "{DAISY_COTTON_TEMPLATES.as_posix()}";')
    target = entry.parent / APPS_FILE
    content = "\n".join(lines) + "\n"
    # Rewriting an unchanged file would set the watcher off for nothing.
    if not target.exists() or target.read_text() != content:
        target.write_text(content)
    return target


class Command(BaseCommand):
    """Collect the installed apps' stylesheets and run the Tailwind CLI."""

    help = (
        "Import the Tailwind stylesheet of every installed app that names one "
        "in AppConfig.tailwind_css, then build or watch the project's stylesheet."
    )

    def add_arguments(self, parser):
        """Add the action, the entry and output paths, and --minify."""
        parser.add_argument(
            "action",
            nargs="?",
            choices=["apps", "build", "watch"],
            default="apps",
            help="apps (default): list the apps and write _apps.css. "
            "build: then run Tailwind once. watch: then rebuild on change.",
        )
        default = getattr(settings, "MVP_TAILWIND", {})
        parser.add_argument(
            "-i",
            "--input",
            dest="entry",
            default=default.get("input", "assets/tailwind.css"),
            help="The project's entry stylesheet. _apps.css is written beside it.",
        )
        parser.add_argument(
            "-o",
            "--output",
            default=default.get("output", "static/css/app.css"),
            help="Where Tailwind writes the built stylesheet.",
        )
        parser.add_argument("--minify", action="store_true")

    def handle(self, *args, action, entry, output, minify, **options):
        """Write _apps.css, then hand over to the Tailwind CLI."""
        entry = Path(entry).resolve()
        if not entry.is_file():
            raise CommandError(f"No entry stylesheet at {entry}.")

        stylesheets = app_stylesheets()
        apps_file = write_apps_file(entry, stylesheets)
        for config, path in stylesheets:
            self.stdout.write(f"  {config.name:<24} {path}")
        self.stdout.write(f"Wrote {apps_file} ({len(stylesheets)} apps).")

        if action == "apps":
            return

        npx = shutil.which("npx")
        if npx is None:
            raise CommandError("npx is not on PATH: install Node.js to build.")
        command = [
            npx,
            "--no-install",
            "tailwindcss",
            "-i",
            str(entry),
            "-o",
            str(Path(output).resolve()),
        ]
        if minify:
            command.append("--minify")
        if action == "watch":
            command.append("--watch")
        # Run from the entry's directory, so Node resolves tailwindcss and
        # daisyui from the project's own node_modules.
        result = subprocess.run(command, cwd=entry.parent, check=False)  # noqa: S603
        if result.returncode:
            raise CommandError(f"Tailwind exited with {result.returncode}.")
