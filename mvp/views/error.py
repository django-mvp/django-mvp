"""Django error handler view functions for mvp."""

import logging

from django.conf import settings
from django.core.exceptions import DisallowedHost
from django.forms import Media
from django.http import HttpRequest, HttpResponse, HttpResponseServerError
from django.shortcuts import render
from django.template import loader

from ..config import MVP_CONFIG

__all__ = ["bad_request", "not_found", "permission_denied", "server_error"]

logger = logging.getLogger(__name__)


def bad_request(request: HttpRequest, exception: Exception) -> HttpResponse:
    """Render the 400 Bad Request page.

    Args:
        request: The current request.
        exception: The exception that triggered the 400 response.

    Returns:
        The rendered 400 response.
    """
    return render(request, "400.html", status=400)


def permission_denied(request: HttpRequest, exception: Exception) -> HttpResponse:
    """Render the 403 Forbidden page.

    Args:
        request: The current request.
        exception: The exception that triggered the 403 response.

    Returns:
        The rendered 403 response.
    """
    return render(request, "403.html", status=403)


def not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    """Render the 404 Not Found page.

    Args:
        request: The current request.
        exception: The exception that triggered the 404 response.

    Returns:
        The rendered 404 response.
    """
    return render(request, "404.html", status=404)


def server_error(request: HttpRequest) -> HttpResponse:
    """Render the 500 Internal Server Error page.

    The handler may be running because the database is down, so it renders the
    page the way Django's own does: with a plain context and no request, which
    runs none of the project's context processors, and no database query. The
    page names the site from the configuration or the host and never asks the
    sites framework. When the page cannot be rendered at all, the response is
    a bare 500 page like Django's own, never an error from this handler.

    Args:
        request: The current request.

    Returns:
        The rendered 500 response.
    """
    try:
        support_email = getattr(settings, "DEFAULT_FROM_EMAIL", None) or None
        try:
            name = MVP_CONFIG["site_name"] or request.get_host()
        except DisallowedHost:
            name = ""
        icon_stylesheet = MVP_CONFIG["icon_stylesheet"]
        context = {
            "support_email": support_email,
            "site_name": name,
            "mvp_config": MVP_CONFIG,
            "icon_stylesheet_url": icon_stylesheet
            and Media().absolute_path(str(icon_stylesheet)),
        }
        content = loader.get_template("500.html").render(context)
    except Exception:
        logger.exception("The styled 500 page could not be rendered")
        return HttpResponseServerError(
            "<h1>Server Error (500)</h1>", content_type="text/html"
        )
    return HttpResponse(content, status=500)
