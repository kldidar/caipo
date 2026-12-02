"""The pages of registration and sign-in with Google (ADR-0027)."""

import re
import urllib.parse
from datetime import timedelta
from typing import Any

import pytest
from django.conf import LazySettings
from django.contrib.sessions.models import Session
from django.core import signing
from django.test import Client
from django.utils import timezone

from caipo.accounts import google
from caipo.accounts.models import AuthenticationEvent, ExternalIdentity, User
from caipo.accounts.selectors import Role
from caipo.accounts.tests.fixtures import UserFactory, enrolled_device
from caipo.accounts.tests.google_fake import CODE, EMAIL, FakeGoogle, http_error
from caipo.web import google_sign_in
from caipo.web.google_sign_in import COOKIE
from caipo.web.tests.helpers import signed_in, verified

pytestmark = [pytest.mark.services, pytest.mark.django_db]

LOGIN = "/login/"
START = "/login/google/"
CALLBACK = "/login/google/callback/"
SECOND_FACTOR = "/account/second-factor/"
BUTTON = "Continue with Google"


def _text(response: Any) -> str:
    return str(response.content.decode())


def _start(client: Client, fake: FakeGoogle, destination: str = "") -> dict[str, str]:
    """Begin a sign-in, have Google answer for it, and return what Google sends back."""
    response = client.post(START, {"next": destination} if destination else {})
    assert response.status_code == 302
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(response["Location"]).query)
    fake.claims = {**fake.claims, "nonce": query["nonce"][0]}
    return {"state": query["state"][0], "code": CODE}


def _return(client: Client, fake: FakeGoogle, destination: str = "") -> Any:
    return client.get(CALLBACK, _start(client, fake, destination))


def _is_signed_in(client: Client) -> bool:
    return "_auth_user_id" in client.session


def _assert_untouched(fake: FakeGoogle) -> None:
    """No call was made, and nothing was recorded, stored, or counted."""
    assert fake.requests == []
    assert not AuthenticationEvent.objects.exists()
    assert not User.objects.exists() and not Session.objects.exists()


# --- While it is off ---------------------------------------------------------------------


def test_while_it_is_off_there_is_no_button_and_its_addresses_are_not_found() -> None:
    client = Client(enforce_csrf_checks=True)

    for page in (LOGIN, "/register/", f"{LOGIN}?google=refused"):
        text = _text(client.get(page))
        assert BUTTON not in text and START not in text
        assert "This Google account" not in text
    for address in (START, CALLBACK, f"{CALLBACK}?state=TEST&code=TEST"):
        assert client.get(address).status_code == 404
        assert client.post(address).status_code == 404


# --- Beginning ---------------------------------------------------------------------------


@pytest.mark.usefixtures("fake_google")
@pytest.mark.parametrize("page", [LOGIN, "/register/"])
def test_the_button_is_a_form_and_says_what_is_shared_and_kept(client: Client, page: str) -> None:
    text = _text(client.get(page))

    (form,) = re.findall(rf'<form method="post" action="{START}">.*?</form>', text, re.S)
    assert BUTTON in form and "csrfmiddlewaretoken" in form
    assert "Google learns that you are signing in to CAIPO" in text
    assert "CAIPO keeps your email address and Google&#x27;s identifier" in text or (
        "CAIPO keeps your email address and Google's identifier" in text
    )
    assert "cannot be recovered" in text
    # The page itself contacts nobody, and offers nothing that is not there.
    assert not re.search(r'(src|href|action)="(https?:)?//', text)
    assert "Apple" not in text


def test_it_begins_with_a_post_that_carries_a_token_and_stores_nothing(
    fake_google: FakeGoogle,
) -> None:
    client = Client(enforce_csrf_checks=True)

    assert client.post(START).status_code == 403
    assert client.get(START).status_code == 405
    assert client.post(CALLBACK, {"state": "TEST", "code": CODE}).status_code == 405
    client.get(LOGIN)
    response = client.post(START, {"csrfmiddlewaretoken": client.cookies["csrftoken"].value})

    assert response.status_code == 302
    assert response["Location"].startswith(google.load().authorization_endpoint + "?")
    assert "no-store" in response["Cache-Control"]
    _assert_untouched(fake_google)


def test_the_cookie_is_signed_short_lived_and_limited_to_the_return(
    client: Client, fake_google: FakeGoogle, settings: LazySettings
) -> None:
    for secure in (True, False):
        settings.SESSION_COOKIE_SECURE = secure
        cookie = client.post(START).cookies[COOKIE]

        assert cookie["path"] == CALLBACK
        assert cookie["max-age"] == 600
        assert cookie["httponly"] and cookie["samesite"] == "Lax"
        assert bool(cookie["secure"]) is secure

    first, second = (client.post(START)["Location"] for _ in range(2))
    for name in ("state", "nonce", "code_challenge"):
        values = [
            urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)[name][0]
            for url in (first, second)
        ]
        assert values[0] != values[1] and min(map(len, values)) >= 43


def test_google_returns_to_the_configured_address_whatever_the_host_says(
    client: Client, fake_google: FakeGoogle, settings: LazySettings
) -> None:
    settings.PUBLIC_BASE_URL = "https://caipo.test"
    settings.ALLOWED_HOSTS = ["testserver", "other.test"]

    response = client.post(START, headers={"host": "other.test"})

    query = urllib.parse.parse_qs(urllib.parse.urlsplit(response["Location"]).query)
    assert query["redirect_uri"] == [f"https://caipo.test{CALLBACK}"]


# --- Returning ---------------------------------------------------------------------------


def test_a_new_person_is_signed_in_with_a_new_session_and_no_code_in_the_address(
    client: Client, fake_google: FakeGoogle
) -> None:
    client.get(LOGIN)
    session = client.session
    session["TEST"] = "before"
    session.save()
    before = session.session_key

    response = _return(client, fake_google, "/policies/?corpus=core")

    assert (response.status_code, response["Location"]) == (302, "/policies/?corpus=core")
    assert _is_signed_in(client) and client.session.session_key != before
    assert response.cookies[COOKIE].value == "" and response.cookies[COOKIE]["path"] == CALLBACK
    assert "no-store" in response["Cache-Control"]
    assert client.get("/policies/").status_code == 200
    assert fake_google.sent_form()["redirect_uri"] == [f"http://testserver{CALLBACK}"]
    assert EMAIL in _text(client.get(LOGIN))


def test_an_account_of_somebody_else_that_was_signed_in_is_left(
    client: Client, fake_google: FakeGoogle, user_with_roles: UserFactory
) -> None:
    administrator = user_with_roles(Role.ADMINISTRATOR)
    verified(client, administrator)

    _return(client, fake_google)

    person = ExternalIdentity.objects.get().user
    assert client.session["_auth_user_id"] == str(person.pk) != str(administrator.pk)
    # Nothing of the Administrator's session is carried over.
    assert "caipo.mfa_verified_device" not in client.session
    assert client.get("/administration/accounts/").status_code == 403


@pytest.mark.parametrize(
    "destination",
    ["https://evil.example/", "//evil.example/", "javascript:alert(1)", "/\\evil.example"],
)
def test_no_other_site_is_ever_the_destination(
    client: Client, fake_google: FakeGoogle, destination: str
) -> None:
    assert _return(client, fake_google, destination)["Location"] == LOGIN


def test_a_destination_too_long_for_a_cookie_is_left_out(
    client: Client, fake_google: FakeGoogle
) -> None:
    # A browser keeps no cookie above about 4,096 bytes, and without it the
    # return would be refused.
    longest = "/policies/?q=" + "x" * (google_sign_in.MAX_DESTINATION_LENGTH - 13)
    client.post(START, {"next": longest})
    assert len(client.cookies[COOKIE].value) < 3000

    assert _return(client, fake_google, longest + "x")["Location"] == LOGIN


def test_a_destination_in_the_cookie_is_checked_again(
    client: Client, fake_google: FakeGoogle
) -> None:
    answer = _start(client, fake_google)
    values = signing.loads(client.cookies[COOKIE].value, salt=google_sign_in._SALT)
    values[3] = "https://evil.example/"
    client.cookies[COOKIE] = signing.dumps(values, salt=google_sign_in._SALT)

    assert client.get(CALLBACK, answer)["Location"] == LOGIN


@pytest.mark.parametrize(
    "spoil", ["no-cookie", "altered", "other-salt", "other-shape", "expired", "other-browser"]
)
def test_a_return_this_browser_did_not_begin_reaches_nothing(
    client: Client, fake_google: FakeGoogle, monkeypatch: pytest.MonkeyPatch, spoil: str
) -> None:
    answer = _start(client, fake_google)
    value = client.cookies[COOKIE].value
    if spoil == "no-cookie":
        del client.cookies[COOKIE]
    elif spoil == "altered":
        client.cookies[COOKIE] = ("A" if value[0] != "A" else "B") + value[1:]
    elif spoil == "other-salt":
        client.cookies[COOKIE] = signing.dumps(signing.loads(value, salt=google_sign_in._SALT))
    elif spoil == "other-shape":
        client.cookies[COOKIE] = signing.dumps([answer["state"]], salt=google_sign_in._SALT)
    elif spoil == "expired":
        later = timezone.now().timestamp() + timedelta(minutes=10, seconds=5).total_seconds()
        monkeypatch.setattr("django.core.signing.time.time", lambda: later)
    else:
        client = Client()
        _start(client, fake_google)

    response = client.get(CALLBACK, answer)

    assert (response.status_code, response["Location"]) == (302, f"{LOGIN}?google=refused")
    assert response.cookies[COOKIE].value == ""
    _assert_untouched(fake_google)


@pytest.mark.parametrize("state", [None, "", "TEST-wrong", "состояние"])
def test_a_return_with_another_state_reaches_nothing(
    client: Client, fake_google: FakeGoogle, state: str | None
) -> None:
    answer = {**_start(client, fake_google), "state": state or ""}
    if state is None:
        del answer["state"]

    assert client.get(CALLBACK, answer)["Location"] == f"{LOGIN}?google=refused"
    _assert_untouched(fake_google)


def test_another_site_cannot_use_up_the_sign_in_attempts(
    client: Client, fake_google: FakeGoogle, settings: LazySettings
) -> None:
    # What any page can make a visitor's browser do, more often than the limit.
    for _attempt in range(settings.LOGIN_THROTTLE_SOURCE_FAILURES + 5):
        client.get(CALLBACK, {"state": "TEST", "code": "TEST"})

    _assert_untouched(fake_google)
    assert client.post(LOGIN, {"email": EMAIL, "password": "TEST"}).status_code == 200


def test_a_return_used_again_is_refused(client: Client, fake_google: FakeGoogle) -> None:
    answer = _start(client, fake_google)
    cookie = client.cookies[COOKIE].value
    assert client.get(CALLBACK, answer)["Location"] == LOGIN
    calls = len(fake_google.requests)

    # In the same browser the cookie is gone...
    assert client.get(CALLBACK, answer)["Location"] == f"{LOGIN}?google=refused"
    assert len(fake_google.requests) == calls
    # ...and if it was kept, Google refuses the code the second time.
    fake_google.token_answer = http_error(400, {"error": "invalid_grant"})
    again = Client()
    again.cookies[COOKIE] = cookie
    assert again.get(CALLBACK, answer)["Location"] == f"{LOGIN}?google=refused"
    assert not _is_signed_in(again)


@pytest.mark.parametrize(
    ("changes", "result"),
    [
        ({"error": "access_denied"}, "cancelled"),
        ({"error": "TEST<script>"}, "refused"),
        ({"code": ""}, "refused"),
        ({"code": "x" * 2049}, "refused"),
    ],
)
def test_a_return_without_a_usable_code_calls_nobody(
    client: Client, fake_google: FakeGoogle, changes: dict[str, str], result: str
) -> None:
    response = client.get(CALLBACK, {**_start(client, fake_google), **changes})

    assert response["Location"] == f"{LOGIN}?google={result}"
    _assert_untouched(fake_google)


def test_every_refusal_gives_the_same_page(
    client: Client, fake_google: FakeGoogle, user_with_roles: UserFactory
) -> None:
    owner = user_with_roles(Role.ADMINISTRATOR)
    pages = []
    for claims in ({"email": owner.email}, {"email_verified": False}, {"aud": "TEST-other"}):
        visitor = Client()
        fake_google.claims = dict(claims)
        response = _return(visitor, fake_google)
        assert not _is_signed_in(visitor)
        page = _text(visitor.get(response["Location"]))
        pages.append(re.sub(r'name="csrfmiddlewaretoken" value="[^"]+"', "", page))
    # The Administrator's own Gmail address, with its account left alone.
    User.objects.filter(pk=owner.pk).update(email=EMAIL)
    fake_google.claims = {}
    visitor = Client()
    page = _text(visitor.get(_return(visitor, fake_google)["Location"]))
    pages.append(re.sub(r'name="csrfmiddlewaretoken" value="[^"]+"', "", page))

    assert len(set(pages)) == 1
    assert "This Google account cannot be used here." in pages[0]
    assert owner.email not in pages[0] and EMAIL not in pages[0]
    assert not ExternalIdentity.objects.exists()


def test_google_failing_is_said_and_signs_nobody_in(
    client: Client, fake_google: FakeGoogle
) -> None:
    fake_google.token_answer = http_error(503)

    response = _return(client, fake_google)

    assert response["Location"] == f"{LOGIN}?google=unavailable"
    assert "Google did not answer." in _text(client.get(response["Location"]))
    assert not _is_signed_in(client)


@pytest.mark.usefixtures("fake_google")
@pytest.mark.parametrize("word", ["", "TEST", "<script>alert(1)</script>"])
def test_the_page_says_nothing_that_its_address_made_up(client: Client, word: str) -> None:
    text = _text(client.get(LOGIN, {"google": word}))

    assert "<script>alert" not in text and 'role="alert"' not in text


def test_an_active_second_factor_is_asked_for_and_nobody_is_signed_in(
    client: Client, fake_google: FakeGoogle
) -> None:
    _return(client, fake_google)
    enrolled_device(ExternalIdentity.objects.get().user)
    visitor = Client()

    assert _return(visitor, fake_google, "/policies/")["Location"] == "/login/verify/"
    assert not _is_signed_in(visitor)
    assert visitor.get("/policies/").status_code != 200


# --- The account's pages -------------------------------------------------------------------


def test_the_account_is_not_offered_a_second_factor_and_others_still_are(
    client: Client, fake_google: FakeGoogle, user_with_roles: UserFactory
) -> None:
    _return(client, fake_google)
    assert SECOND_FACTOR not in _text(client.get(LOGIN))
    assert client.get(SECOND_FACTOR).status_code == 403
    assert client.get("/assistant/").status_code == 200

    other = signed_in(Client(), user_with_roles(Role.READER))
    assert SECOND_FACTOR in _text(other.get(LOGIN))
    assert other.get(SECOND_FACTOR).status_code == 200
