"""Sign-in, second-factor verification, and sign-out pages.

These views handle the request and the session and nothing else. Whether the
credentials or the code are right, whether the attempt is throttled, and what
is recorded are decided by `caipo.accounts.services`.

An account with a second factor is signed in by two requests. After the
password the session holds only a pending challenge, and the visitor is still
anonymous to every other view. The session becomes a signed-in one only when
the code is accepted.
"""

import ipaddress
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import login, logout
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST

from caipo.accounts import selectors, services
from caipo.accounts.selectors import Permission
from caipo.accounts.services import MfaOutcome, SignInOutcome
from caipo.web import instance, sessions
from caipo.web.access import public
from caipo.web.forms import SecondFactorCodeForm, SignInForm

NEXT_FIELD = "next"

# One message for a wrong password, an unknown email address, and a
# deactivated account.
REFUSED_MESSAGE = _("The email address or password is not correct.")
THROTTLED_MESSAGE = _("Too many sign-in attempts. Wait a while and try again.")
# One message for a wrong code, a code already used, and a sign-in that took
# too long or was completed elsewhere.
CODE_REFUSED_MESSAGE = _("The code was not accepted. Try the next code, or sign in again.")
CODE_THROTTLED_MESSAGE = _("Too many codes were refused. Wait a while and try again.")

# How a sign-in with Google that did not succeed ended, as a word in this
# page's address (ADR-0027). There is one message for every refusal, and it
# does not say whether an address has an account.
GOOGLE_RESULT_FIELD = "google"
GOOGLE_REFUSED = "refused"
GOOGLE_CANCELLED = "cancelled"
GOOGLE_MESSAGES = {
    GOOGLE_REFUSED: _(
        "This Google account cannot be used here. If you have an account, sign in"
        " with your email address and password."
    ),
    "unavailable": _("Google did not answer. Try again, or sign in with your email address."),
    "throttled": THROTTLED_MESSAGE,
    GOOGLE_CANCELLED: _("Signing in with Google was cancelled."),
}

# Which way in this browser last used, so that the sign-in page can mark its
# button. The cookie holds one of these two words and nothing else: it names
# no account, and a value it does not hold is ignored. It is written when a
# password or Google's return is accepted, never on a refusal, and is kept
# after signing out, because it is for the next sign-in.
LAST_METHOD_COOKIE = "caipo_last_sign_in"
LAST_METHOD_LIFETIME = timedelta(days=180)
EMAIL_METHOD = "email"
GOOGLE_METHOD = "google"


def source(request: HttpRequest) -> str:
    """Return the address the request came from, for throttling and the record of a sign-in.

    By default the peer address, as this process saw it: no header is read,
    because a client can write any of them. Where the settings name a header
    that only the host's own edge writes (the public instance, ADR-0026),
    the address is that header's value. If the header is
    missing, or holds anything but one IP address, the peer address is used:
    coarser, since it may be a proxy's, but never the client's to choose.
    """
    peer = str(request.META.get("REMOTE_ADDR", ""))
    header = str(settings.CLIENT_ADDRESS_HEADER)
    if not header:
        return peer
    try:
        return str(ipaddress.ip_address(str(request.META.get(header, "")).strip()))
    except ValueError:
        return peer


def safe_destination(request: HttpRequest, candidate: str) -> str:
    """Return the candidate if it is a path on this site, and the sign-in page otherwise."""
    if candidate and url_has_allowed_host_and_scheme(
        candidate, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return candidate
    return reverse("login")


def remember_method(response: HttpResponse, method: str) -> HttpResponse:
    """Mark the way in that was just accepted, for this browser's next sign-in.

    Precondition: `method` is `EMAIL_METHOD` or `GOOGLE_METHOD`. Side effect:
    sets the cookie on the response, secure wherever the session cookie is.
    """
    if method not in (EMAIL_METHOD, GOOGLE_METHOD):
        raise ValueError("Unknown sign-in method")
    response.set_cookie(
        LAST_METHOD_COOKIE,
        method,
        max_age=int(LAST_METHOD_LIFETIME.total_seconds()),
        secure=settings.SESSION_COOKIE_SECURE,
        httponly=True,
        samesite="Lax",
    )
    return response


def remembered_method(request: HttpRequest) -> str | None:
    """Return the way in this browser last used, or None if its cookie holds anything else."""
    value = request.COOKIES.get(LAST_METHOD_COOKIE)
    return value if value in (EMAIL_METHOD, GOOGLE_METHOD) else None


@public
@sensitive_post_parameters("password")
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def sign_in(request: HttpRequest) -> HttpResponse:
    """Show the sign-in page, and sign in on POST.

    Public: an anonymous visitor must be able to reach it. For someone already
    signed in, the same page shows who they are and offers to sign out.
    """
    destination = request.POST.get(NEXT_FIELD) or request.GET.get(NEXT_FIELD) or ""
    # Only ever a path on this site, so it is safe to keep and to put back in
    # the page.
    local_destination = destination if safe_destination(request, destination) == destination else ""
    status = 200
    error = None

    if request.method == "POST":
        form = SignInForm(request.POST)
        if form.is_valid():
            result = services.sign_in(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
                source=source(request),
            )
            if result.outcome == SignInOutcome.SIGNED_IN and result.user is not None:
                # A sign-in that was waiting for another account's code is
                # abandoned, and the session key is replaced, so that a key
                # known before signing in is worth nothing afterwards.
                sessions.end_pending_sign_in(request)
                login(request, result.user)
                return remember_method(
                    HttpResponseRedirect(safe_destination(request, destination)), EMAIL_METHOD
                )
            if (
                result.outcome == SignInOutcome.SECOND_FACTOR_REQUIRED
                and result.challenge is not None
            ):
                # Nobody is signed in yet: the session only remembers which
                # challenge the code is for.
                sessions.begin_pending_sign_in(
                    request, challenge=result.challenge, destination=local_destination
                )
                return remember_method(HttpResponseRedirect(reverse("login-verify")), EMAIL_METHOD)
            if result.outcome == SignInOutcome.THROTTLED:
                status, error = 429, THROTTLED_MESSAGE
            else:
                error = REFUSED_MESSAGE
    else:
        form = SignInForm()
        if settings.GOOGLE_SIGN_IN_OPEN:
            # Only one of these fixed messages is shown, never the address's text.
            error = GOOGLE_MESSAGES.get(request.GET.get(GOOGLE_RESULT_FIELD, ""))

    actor = sessions.authentication_context(request)
    can_manage_second_factor = instance.may(actor, Permission.MFA_MANAGE_OWN)
    context = {
        "form": form,
        "error": error,
        "next_field": NEXT_FIELD,
        "next": local_destination,
        "can_manage_second_factor": can_manage_second_factor,
        # Shown to the account whenever it is signed in, and to no other: when
        # its second factor was last revoked by a recovery (ADR-0017 point 78).
        "last_recovery": (
            selectors.last_recovery_of(actor)
            if actor is not None and can_manage_second_factor
            else None
        ),
        "can_approve_enrollments": selectors.can(actor, Permission.MFA_ENROLLMENT_APPROVE),
        "can_see_recoveries": selectors.can(actor, Permission.MFA_RECOVERY_AUTHORIZE),
        "can_create_accounts": selectors.can(actor, Permission.ACCOUNTS_CREATE),
        "can_read_registry": selectors.can(actor, Permission.REGISTRY_READ),
        "can_enter_registry": selectors.can(actor, Permission.REGISTRY_INSTITUTIONS_MANAGE),
        "activated": "activated" in request.GET,
        "password_reset": "reset" in request.GET,
        "last_method": remembered_method(request),
        # The email form is behind its button, except where the visitor was
        # just using it, or was just told to use it.
        "email_open": request.method == "POST"
        or error is not None
        or bool({"activated", "reset"} & set(request.GET)),
        # The public instance publishes its shared account (ADR-0024 point 5).
        "shared_account": (
            {"email": settings.SHARED_ACCOUNT_EMAIL, "password": settings.SHARED_ACCOUNT_PASSWORD}
            if settings.SHARED_ACCOUNT_EMAIL and settings.SHARED_ACCOUNT_PASSWORD
            else None
        ),
    }
    return render(request, "web/sign_in.html", context, status=status)


@public
@sensitive_post_parameters("code")
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def verify_second_factor(request: HttpRequest) -> HttpResponse:
    """Ask for the second-factor code of a pending sign-in, and check it on POST.

    Public: whoever reaches it is not signed in yet. Without a pending sign-in
    in the session there is nothing to verify, and the visitor is sent to the
    sign-in page, whoever they are. The account the code is checked for comes
    from the challenge held on the server; the request cannot name one.
    """
    pending = sessions.pending_sign_in(request)
    if pending is None:
        return HttpResponseRedirect(reverse("login"))
    status = 200
    error = None

    if request.method == "POST":
        form = SecondFactorCodeForm(request.POST)
        if form.is_valid():
            result = services.verify_second_factor(
                challenge=pending.challenge, code=form.cleaned_data["code"], source=source(request)
            )
            if result.outcome == MfaOutcome.ACCEPTED and result.context is not None:
                sessions.end_pending_sign_in(request)
                # Replaces the session key once more: the key that carried
                # the pending state does not carry the signed-in one.
                login(request, result.context.user)
                sessions.record_verified_second_factor(request, result.context)
                return HttpResponseRedirect(safe_destination(request, pending.destination))
            if result.outcome == MfaOutcome.THROTTLED:
                status, error = 429, CODE_THROTTLED_MESSAGE
            else:
                error = CODE_REFUSED_MESSAGE
    else:
        form = SecondFactorCodeForm()

    return render(
        request, "web/verify_second_factor.html", {"form": form, "error": error}, status=status
    )


@public
@never_cache
@csrf_protect
@require_POST
def sign_out(request: HttpRequest) -> HttpResponse:
    """End the session. POST only, so that a link or an image cannot sign anyone out.

    Public, because signing out when not signed in must be harmless, not an
    error. It also abandons a sign-in that is waiting for its second factor.
    It always goes to the sign-in page and takes no destination.
    """
    if request.user.is_authenticated:
        services.record_sign_out(user=request.user, source=source(request))
    pending = sessions.pending_sign_in(request)
    if pending is not None:
        services.cancel_second_factor_challenge(challenge=pending.challenge)
    # Deletes the session's data and its cookie, signed in or not, and with
    # them the pending state and the note of a verified second factor.
    logout(request)
    return HttpResponseRedirect(reverse("login"))
