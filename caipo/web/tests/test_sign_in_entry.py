"""The sign-in page as one entry, its "Last used" mark, and the privacy and terms pages."""

import re
import urllib.parse
from pathlib import Path
from typing import Any

import pytest
from django.conf import LazySettings
from django.contrib.staticfiles import finders
from django.http import HttpResponse
from django.test import Client, override_settings

from caipo.accounts.models import User
from caipo.accounts.tests.fixtures import enrolled_device
from caipo.accounts.tests.google_fake import CODE, FakeGoogle
from caipo.accounts.tests.google_fake import EMAIL as GOOGLE_EMAIL
from caipo.web import authentication
from caipo.web.authentication import LAST_METHOD_COOKIE

pytestmark = [pytest.mark.services, pytest.mark.django_db]

LOGIN = "/login/"
LOGOUT = "/logout/"
REGISTER = "/register/"
START = "/login/google/"
CALLBACK = "/login/google/callback/"
PRIVACY = "/privacy/"
TERMS = "/terms/"
EMAIL = "test.entry@caipo.test"
PASSWORD = "TEST-passphrase-for-fixtures-only"
BADGE = "Last used"
HALF_A_YEAR = 180 * 24 * 60 * 60

INSTANCE = {
    "DEMONSTRATION_INSTANCE": True,
    "REGISTRATION_OPEN": False,
    "SHARED_ACCOUNT_EMAIL": "test.shared@caipo.test",
    "SHARED_ACCOUNT_PASSWORD": "TEST-shared-password",
}


def _text(response: Any) -> str:
    return str(response.content.decode())


def _only(pattern: str, text: str) -> str:
    (found,) = re.findall(pattern, text, re.S)
    return str(found)


def _email_panel(page: str) -> str:
    return _only(r'<details class="entry__email"[^>]*>.*?</details>', page)


def _email_button(page: str) -> str:
    return _only(r"<summary[^>]*>.*?</summary>", _email_panel(page))


def _google_button(page: str) -> str:
    return _only(r'<button type="submit" class="entry__button[^"]*">.*?</button>', page)


def _google_return(client: Client, fake: FakeGoogle) -> Any:
    response = client.post(START)
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(response["Location"]).query)
    fake.claims = {**fake.claims, "nonce": query["nonce"][0]}
    return client.get(CALLBACK, {"state": query["state"][0], "code": CODE})


# --- One entry ---------------------------------------------------------------------------


def test_the_page_has_two_ways_in_and_no_switch_between_pages(
    client: Client, fake_google: FakeGoogle
) -> None:
    page = _text(client.get(LOGIN))

    assert "Continue with Google" in _google_button(page)
    assert "Continue with email" in _email_button(page)
    # The form is behind its button: inside the panel, which starts closed.
    assert re.search(r'<details class="entry__email">', page)
    assert 'type="password"' in _email_panel(page)
    assert page.count('type="password"') == 1
    # Registration is a small link inside the email panel, not a second tab.
    assert f'href="{REGISTER}"' in _email_panel(page)
    assert "No account? Create one" not in page
    assert "Already have an account" not in page
    # No eyebrow or welcome: the one heading is for screen readers.
    assert '<h1 class="visually-hidden">Sign in</h1>' in page
    assert "Research workspace" not in page
    assert "Evidence you can trace" not in page


def test_without_google_the_email_button_is_the_one_way_in(client: Client) -> None:
    page = _text(client.get(LOGIN))

    assert "Continue with Google" not in page
    assert "Continue with email" in _email_button(page)


@pytest.mark.parametrize(
    "address", [f"{LOGIN}?activated=1", f"{LOGIN}?reset=1"], ids=["activated", "reset"]
)
def test_the_email_form_is_open_where_the_page_asks_for_it(client: Client, address: str) -> None:
    assert re.search(r'<details class="entry__email" open>', _text(client.get(address)))


def test_the_email_form_stays_open_after_a_refusal(client: Client) -> None:
    User.objects.create_user(EMAIL, PASSWORD)

    page = _text(client.post(LOGIN, {"email": EMAIL, "password": "TEST-wrong"}))

    assert re.search(r'<details class="entry__email" open>', page)
    assert "The email address or password is not correct." in page


def test_a_refusal_from_google_opens_the_email_form(
    client: Client, fake_google: FakeGoogle
) -> None:
    page = _text(client.get(f"{LOGIN}?google=refused"))

    assert re.search(r'<details class="entry__email" open>', page)


def test_the_shared_account_is_still_published_on_the_instance(client: Client) -> None:
    with override_settings(**INSTANCE):
        page = _text(client.get(LOGIN))

    assert "test.shared@caipo.test" in page and "TEST-shared-password" in page
    assert f'href="{REGISTER}"' not in page


def test_the_guide_does_not_cover_the_buttons(client: Client) -> None:
    page = _text(client.get(LOGIN))

    assert 'class="guide' not in page


def test_the_registration_page_has_no_switch_either(client: Client) -> None:
    page = _text(client.get(REGISTER))

    assert '<h1 class="visually-hidden">Create an account</h1>' in page
    assert "Already have an account" not in page
    assert "Research workspace" not in page
    # ADR-0021: the page says what is kept.
    assert "CAIPO keeps your email address" in page


# --- The photograph ----------------------------------------------------------------------


@pytest.mark.parametrize("address", [LOGIN, REGISTER, "/password-reset/"])
def test_the_photograph_is_served_here_and_credited(client: Client, address: str) -> None:
    page = _text(client.get(address))

    sources = re.findall(r'<img src="([^"]+)" srcset="([^"]+)"', page)
    assert len(sources) == 1
    for url in [sources[0][0], *[part.split()[0] for part in sources[0][1].split(",")]]:
        assert url.startswith("/static/web/images/central-asia-")
    assert 'alt=""' in page
    assert "Central Asia from NASA's Aqua satellite, 27 September 2020" in page
    assert not re.search(r'(src|srcset|action)="(https?:)?//', page)


def test_the_photographs_exist_and_their_source_is_recorded() -> None:
    for width in (960, 1920):
        assert finders.find(f"web/images/central-asia-{width}.webp")
    readme = finders.find("web/images/README.md")
    assert readme
    record = Path(str(readme)).read_text(encoding="utf-8")
    assert "Public domain" in record
    assert "7f6910431b877cb311079e0293b232d9471ccbed" in record


# --- Last used ---------------------------------------------------------------------------


def test_a_password_sign_in_marks_email_as_last_used(client: Client) -> None:
    User.objects.create_user(EMAIL, PASSWORD)

    response = client.post(LOGIN, {"email": EMAIL, "password": PASSWORD})

    cookie = response.cookies[LAST_METHOD_COOKIE]
    assert cookie.value == "email"
    assert cookie["max-age"] == HALF_A_YEAR
    assert cookie["httponly"] and cookie["samesite"] == "Lax"
    assert cookie["path"] == "/"


def test_the_mark_is_secure_wherever_the_session_cookie_is(
    client: Client, settings: LazySettings
) -> None:
    User.objects.create_user(EMAIL, PASSWORD)
    for secure in (True, False):
        settings.SESSION_COOKIE_SECURE = secure
        response = client.post(LOGIN, {"email": EMAIL, "password": PASSWORD})

        assert bool(response.cookies[LAST_METHOD_COOKIE]["secure"]) is secure


def test_a_password_accepted_before_its_second_factor_marks_email(client: Client) -> None:
    enrolled_device(User.objects.create_user(EMAIL, PASSWORD))

    response = client.post(LOGIN, {"email": EMAIL, "password": PASSWORD})

    assert response["Location"] == "/login/verify/"
    assert response.cookies[LAST_METHOD_COOKIE].value == "email"


@pytest.mark.parametrize("password", ["TEST-wrong", ""])
def test_a_refused_or_incomplete_sign_in_marks_nothing(client: Client, password: str) -> None:
    User.objects.create_user(EMAIL, PASSWORD)

    response = client.post(LOGIN, {"email": EMAIL, "password": password})

    assert LAST_METHOD_COOKIE not in response.cookies


def test_a_sign_in_with_google_marks_google(client: Client, fake_google: FakeGoogle) -> None:
    response = _google_return(client, fake_google)

    assert "_auth_user_id" in client.session
    assert response.cookies[LAST_METHOD_COOKIE].value == "google"
    assert response.cookies[LAST_METHOD_COOKIE]["max-age"] == HALF_A_YEAR


def test_a_refusal_by_google_marks_nothing(client: Client, fake_google: FakeGoogle) -> None:
    # An account with a password has that one way in (ADR-0027 point 2).
    User.objects.create_user(GOOGLE_EMAIL, PASSWORD)

    response = _google_return(client, fake_google)

    assert response["Location"] == f"{LOGIN}?google=refused"
    assert LAST_METHOD_COOKIE not in response.cookies


def test_signing_out_keeps_the_mark(client: Client) -> None:
    User.objects.create_user(EMAIL, PASSWORD)
    client.post(LOGIN, {"email": EMAIL, "password": PASSWORD})

    response = client.post(LOGOUT)

    assert LAST_METHOD_COOKIE not in response.cookies
    assert client.cookies[LAST_METHOD_COOKIE].value == "email"


def test_the_badge_is_on_the_button_last_used(client: Client, fake_google: FakeGoogle) -> None:
    assert BADGE not in _text(client.get(LOGIN))

    client.cookies[LAST_METHOD_COOKIE] = "email"
    page = _text(client.get(LOGIN))
    assert BADGE in _email_button(page) and BADGE not in _google_button(page)
    assert page.count(BADGE) == 1

    client.cookies[LAST_METHOD_COOKIE] = "google"
    page = _text(client.get(LOGIN))
    assert BADGE in _google_button(page) and BADGE not in _email_button(page)
    assert page.count(BADGE) == 1


def test_a_mark_of_google_shows_nothing_while_google_is_off(client: Client) -> None:
    client.cookies[LAST_METHOD_COOKIE] = "google"

    assert BADGE not in _text(client.get(LOGIN))


@pytest.mark.parametrize("value", ["Email", "password", "google ", "<b>email</b>", ""])
def test_any_other_value_of_the_cookie_is_ignored(
    client: Client, fake_google: FakeGoogle, value: str
) -> None:
    client.cookies[LAST_METHOD_COOKIE] = value

    page = _text(client.get(LOGIN))

    assert BADGE not in page
    assert "<b>" not in page


def test_only_the_two_methods_can_be_marked() -> None:
    with pytest.raises(ValueError, match="Unknown sign-in method"):
        authentication.remember_method(HttpResponse(), "password")


# --- Privacy and terms -------------------------------------------------------------------


@pytest.mark.parametrize("address", [LOGIN, REGISTER, "/password-reset/", "/"])
def test_privacy_and_terms_are_linked_at_the_bottom(client: Client, address: str) -> None:
    page = _text(client.get(address))

    assert f'href="{PRIVACY}"' in page and f'href="{TERMS}"' in page


@pytest.mark.parametrize("address", [PRIVACY, TERMS])
def test_both_pages_are_public_and_say_how_they_were_written(client: Client, address: str) -> None:
    response = client.get(address)
    page = _text(response)

    assert response.status_code == 200
    assert "An AI assistant drafted this page" in page
    assert "It is not legal advice." in page
    assert client.post(address).status_code == 405


def test_the_privacy_page_names_every_cookie_this_site_sets(
    client: Client, fake_google: FakeGoogle
) -> None:
    page = _text(client.get(PRIVACY))

    for name in ("sessionid", "csrftoken", "caipo_google", LAST_METHOD_COOKIE):
        assert f"<code>{name}</code>" in page
    assert "after 12 hours" in page and "kept for 180 days" in page
    assert "CAIPO keeps your email address and Google's identifier" in page


def test_the_privacy_page_says_only_what_applies_where_it_is_shown(client: Client) -> None:
    page = _text(client.get(PRIVACY))
    assert "caipo_google" not in page
    assert "Render" not in page and "30 June 2027" not in page
    assert "No period has been set yet for how long questions and answers are kept" in page

    with override_settings(**INSTANCE):
        page = _text(client.get(PRIVACY))
    assert "Render" in page and "Neon" in page
    assert "kept until the site is taken down, by 30 June 2027 at the latest" in page
    assert "Registration is closed here." in page
    assert "Registering asks for an email address" not in page


def test_the_terms_page_names_the_licences(client: Client) -> None:
    page = _text(client.get(TERMS))

    assert "MIT License" in page
    assert "CC BY 4.0" in page
    assert "No licence has been decided yet for CAIPO's own research data." in page


def _luminance(channels: tuple[float, float, float]) -> float:
    def linear(value: float) -> float:
        value /= 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (linear(value) for value in channels)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def test_the_photographs_credit_is_legible_over_any_part_of_the_photograph() -> None:
    # The credit is small text over a photograph: its own backing must give it
    # 4.5:1 (WCAG 1.4.3) even where the photograph is white.
    stylesheet = Path(str(finders.find("web/caipo.css"))).read_text(encoding="utf-8")
    rule = re.search(r"\.entry-photo__credit \{(.*?)\}", stylesheet, re.S)
    assert rule
    backing = re.search(r"background: rgb\(0 0 0 / ([0-9.]+)\);", rule.group(1))
    text = re.search(r"color: (#fff|rgb\(255 255 255\));", rule.group(1))
    assert backing and text

    over_white = 255 * (1 - float(backing.group(1)))
    contrast = 1.05 / (_luminance((over_white, over_white, over_white)) + 0.05)
    assert contrast >= 4.5
