"""The privacy notice and the terms of use of this demonstrator.

Public: they hold no record. Their text says only what the project's
documents already decide, and is marked as prepared with an AI assistant and
as not legal advice. What applies only where registration, Google, or the
public instance is on comes from the same settings the pages themselves use.
"""

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from caipo.web.access import public
from caipo.web.authentication import LAST_METHOD_COOKIE, LAST_METHOD_LIFETIME


@public
@require_safe
def privacy(request: HttpRequest) -> HttpResponse:
    """Say what this site keeps about the people who use it, for how long, and where it goes."""
    return render(
        request,
        "web/privacy.html",
        {
            "repository": settings.SOURCE_REPOSITORY_URL,
            "session_hours": settings.SESSION_COOKIE_AGE // 3600,
            "last_method_cookie": LAST_METHOD_COOKIE,
            "last_method_days": LAST_METHOD_LIFETIME.days,
        },
    )


@public
@require_safe
def terms(request: HttpRequest) -> HttpResponse:
    """Say what this site is, what it offers, and on what terms its text and code may be used."""
    return render(request, "web/terms.html", {"repository": settings.SOURCE_REPOSITORY_URL})
