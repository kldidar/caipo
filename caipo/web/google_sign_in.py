"""Registration and sign-in with Google: where it begins, and where Google returns (ADR-0027).

These views handle the request, the cookie, and the session. What Google says
is checked in `caipo.accounts.google`, and whether it signs anyone in, makes
an account, or is throttled, and what is recorded, is decided by
`caipo.accounts.services.sign_in_with_google`.

Between the two requests a signed cookie holds what only this browser must
bring back. Nothing is stored on the server. A return that this browser did
not begin reaches no service: it calls nobody, records nothing, and counts
towards no limit. Any other site can send a browser here, so otherwise it
could use up the sign-in attempts of everyone behind that browser's address.
"""

import functools
import logging
import secrets
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import login
from django.core import signing
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.debug import sensitive_variables
from django.views.decorators.http import require_GET, require_POST

from caipo.accounts import services
from caipo.accounts.services import GoogleSignInOutcome
from caipo.web import sessions
from caipo.web.access import public
from caipo.web.authentication import (
    GOOGLE_CANCELLED,
    GOOGLE_METHOD,
    GOOGLE_REFUSED,
    GOOGLE_RESULT_FIELD,
    NEXT_FIELD,
    remember_method,
    safe_destination,
    source,
)

logger = logging.getLogger(__name__)

COOKIE = "caipo_google"
COOKIE_LIFETIME = timedelta(minutes=10)
_SALT = "caipo.web.google_sign_in"
MAX_CODE_LENGTH = 2048
# So that the cookie stays well within what a browser keeps.
MAX_DESTINATION_LENGTH = 1000


@dataclass(frozen=True)
class _Flow:
    """What this browser must bring back for its sign-in to go on."""

    state: str = field(repr=False)
    nonce: str = field(repr=False)
    verifier: str = field(repr=False)
    # A path on this site, or nothing. Checked again before it is followed.
    destination: str


def _only_when_open[**P](view: Callable[P, HttpResponse]) -> Callable[P, HttpResponse]:
    """Answer 404 while sign-in with Google is off, before anything else is looked at."""

    @functools.wraps(view)
    def checked(*args: P.args, **kwargs: P.kwargs) -> HttpResponse:
        if not settings.GOOGLE_SIGN_IN_OPEN:
            raise Http404
        return view(*args, **kwargs)

    return checked


def return_address() -> str:
    """The address Google returns to: the configured site's, never the request's host."""
    return f"{settings.PUBLIC_BASE_URL}{reverse('google-callback')}"


# The exemption only moves the check of the token: `csrf_protect`, below it,
# makes it on every POST once sign-in with Google is known to be on. Otherwise
# the middleware would answer 403 where the address must not be found.
@public
@csrf_exempt
@_only_when_open
@never_cache
@csrf_protect
@require_POST
@sensitive_variables("flow")
def start(request: HttpRequest) -> HttpResponse:
    """Begin a sign-in with Google, and send the browser there.

    Public: whoever begins is not signed in. A POST with a CSRF token, so that
    no other site can begin one. Nothing is stored on the server.
    """
    destination = request.POST.get(NEXT_FIELD) or ""
    if (
        len(destination) > MAX_DESTINATION_LENGTH
        or safe_destination(request, destination) != destination
    ):
        destination = ""
    flow = _Flow(
        state=secrets.token_urlsafe(32),
        nonce=secrets.token_urlsafe(32),
        verifier=secrets.token_urlsafe(64),
        destination=destination,
    )
    response = HttpResponseRedirect(
        services.google_authorization_url(
            redirect_uri=return_address(),
            state=flow.state,
            nonce=flow.nonce,
            verifier=flow.verifier,
        )
    )
    response.set_cookie(
        COOKIE,
        signing.dumps([flow.state, flow.nonce, flow.verifier, flow.destination], salt=_SALT),
        max_age=COOKIE_LIFETIME,
        path=reverse("google-callback"),
        secure=settings.SESSION_COOKIE_SECURE,
        httponly=True,
        # Sent when Google sends the browser back, and not with what another
        # site embeds.
        samesite="Lax",
    )
    return response


# Exempt for the same reason, and only from a check that a GET never has: any
# other method is refused below.
@public
@csrf_exempt
@_only_when_open
@never_cache
@require_GET
@sensitive_variables("flow", "code")
def callback(request: HttpRequest) -> HttpResponse:
    """Take Google's return, and sign in on it.

    Public: whoever returns is not signed in. Always answers with a redirect
    to an address without the code, and removes the cookie.
    """
    flow = _flow(request)
    if flow is None or not constant_time_compare(request.GET.get("state", ""), flow.state):
        logger.warning(
            "A return from Google that this browser did not begin",
            extra={"event": "authentication.google_return_unrecognised"},
        )
        return _to(_sign_in_page(GOOGLE_REFUSED))
    if "error" in request.GET:
        # Google's own word for someone who chose not to go on.
        cancelled = request.GET["error"] == "access_denied"
        return _to(_sign_in_page(GOOGLE_CANCELLED if cancelled else GOOGLE_REFUSED))
    code = request.GET.get("code", "")
    if not 0 < len(code) <= MAX_CODE_LENGTH:
        return _to(_sign_in_page(GOOGLE_REFUSED))

    result = services.sign_in_with_google(
        code=code,
        verifier=flow.verifier,
        nonce=flow.nonce,
        redirect_uri=return_address(),
        source=source(request),
    )
    if result.outcome == GoogleSignInOutcome.SIGNED_IN and result.user is not None:
        # As after a password: a sign-in that was waiting for another
        # account's code is abandoned, and the session key is replaced.
        sessions.end_pending_sign_in(request)
        login(request, result.user)
        return remember_method(_to(safe_destination(request, flow.destination)), GOOGLE_METHOD)
    if (
        result.outcome == GoogleSignInOutcome.SECOND_FACTOR_REQUIRED
        and result.challenge is not None
    ):
        sessions.begin_pending_sign_in(
            request, challenge=result.challenge, destination=flow.destination
        )
        return remember_method(_to(reverse("login-verify")), GOOGLE_METHOD)
    return _to(_sign_in_page(result.outcome.value))


def _flow(request: HttpRequest) -> _Flow | None:
    """Return what this browser began with, or None if its cookie is not a valid one."""
    try:
        values = signing.loads(request.COOKIES.get(COOKIE, ""), salt=_SALT, max_age=COOKIE_LIFETIME)
    except signing.BadSignature:
        # Missing, altered, or older than its lifetime.
        return None
    # Signed here, so it has this shape unless an earlier version signed it.
    if not isinstance(values, list) or len(values) != 4:
        return None
    if not all(isinstance(value, str) for value in values):
        return None
    return _Flow(*values)


def _sign_in_page(result: str) -> str:
    return f"{reverse('login')}?{GOOGLE_RESULT_FIELD}={result}"


def _to(address: str) -> HttpResponse:
    response = HttpResponseRedirect(address)
    response.delete_cookie(COOKIE, path=reverse("google-callback"), samesite="Lax")
    return response
