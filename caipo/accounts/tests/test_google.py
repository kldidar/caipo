"""The calls to Google, and the checks of its ID token (ADR-0027 points 7 and 10 to 12)."""

import base64
import hashlib
import hmac
import http.client
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives import serialization

from caipo.accounts import google
from caipo.accounts.google import GoogleIdentity, GoogleRefusedError, GoogleUnavailableError
from caipo.accounts.tests.google_fake import (
    CLIENT_ID,
    CLIENT_SECRET,
    CODE,
    EMAIL,
    KEY_ID,
    NONCE,
    RETURN_ADDRESS,
    SUBJECT,
    VERIFIER,
    FakeGoogle,
    http_error,
    private_key,
    published_key,
)

SECRETS = (CODE, VERIFIER, NONCE, CLIENT_SECRET, SUBJECT, EMAIL, "TEST-access-token")


def _exchange() -> GoogleIdentity:
    return google.exchange(code=CODE, verifier=VERIFIER, nonce=NONCE, redirect_uri=RETURN_ADDRESS)


def _reason(error: type[Exception]) -> str:
    with pytest.raises(error) as raised:
        _exchange()
    text = str(raised.value)
    assert raised.value.__cause__ is None
    for secret in SECRETS:
        assert secret not in text
    return text


# --- What is sent ------------------------------------------------------------------------


@pytest.mark.usefixtures("fake_google")
def test_the_browser_is_sent_with_the_challenge_and_never_the_verifier() -> None:
    address = google.authorization_url(
        redirect_uri=RETURN_ADDRESS, state="TEST-state", nonce=NONCE, verifier=VERIFIER
    )

    parts = urllib.parse.urlsplit(address)
    digest = hashlib.sha256(VERIFIER.encode()).digest()
    assert f"{parts.scheme}://{parts.netloc}{parts.path}" == google.load().authorization_endpoint
    assert urllib.parse.parse_qs(parts.query) == {
        "client_id": [CLIENT_ID],
        "response_type": ["code"],
        "scope": ["openid email"],
        "redirect_uri": [RETURN_ADDRESS],
        "state": ["TEST-state"],
        "nonce": [NONCE],
        "code_challenge": [base64.urlsafe_b64encode(digest).decode().rstrip("=")],
        "code_challenge_method": ["S256"],
        "prompt": ["select_account"],
    }
    assert VERIFIER not in address and CLIENT_SECRET not in address


def test_the_code_is_exchanged_by_post_with_the_verifier_and_the_secret(
    fake_google: FakeGoogle,
) -> None:
    identity = _exchange()

    assert (identity.subject, identity.email) == (SUBJECT, EMAIL)
    assert identity.email_is_authoritative
    assert fake_google.sent_form() == {
        "grant_type": ["authorization_code"],
        "code": [CODE],
        "code_verifier": [VERIFIER],
        "redirect_uri": [RETURN_ADDRESS],
        "client_id": [CLIENT_ID],
        "client_secret": [CLIENT_SECRET],
    }
    assert [(r.get_method(), r.full_url) for r in fake_google.requests] == [
        ("POST", google.load().token_endpoint),
        ("GET", google.load().keys_endpoint),
    ]
    assert fake_google.timeouts == [google.load().timeout_seconds] * 2
    # Nothing of the person is shown if the result is ever printed.
    assert SUBJECT not in repr(identity) and EMAIL not in repr(identity)


# --- The token ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("claims", "reason"),
    [
        ({"iss": "https://accounts.example.invalid"}, "InvalidIssuerError"),
        ({"iss": None}, "MissingRequiredClaimError"),
        ({"aud": "TEST-another-client"}, "InvalidAudienceError"),
        ({"aud": [CLIENT_ID, "TEST-another-client"]}, "InvalidAudienceError"),
        ({"aud": [CLIENT_ID]}, "InvalidAudienceError"),
        ({"aud": None}, "MissingRequiredClaimError"),
        ({"azp": "TEST-another-client"}, "token_azp"),
        ({"nonce": "TEST-another-nonce"}, "token_nonce"),
        ({"nonce": 7}, "token_nonce"),
        ({"nonce": None}, "MissingRequiredClaimError"),
        ({"exp": None}, "MissingRequiredClaimError"),
        ({"iat": None}, "MissingRequiredClaimError"),
        ({"sub": None}, "MissingRequiredClaimError"),
        ({"sub": ""}, "token_subject"),
        ({"sub": "1" * 256}, "token_subject"),
        ({"sub": "TEST-субъект"}, "token_subject"),
        ({"sub": "TEST\nsubject"}, "token_subject"),
    ],
)
def test_a_token_that_fails_one_check_is_refused_for_it(
    fake_google: FakeGoogle, claims: dict[str, Any], reason: str
) -> None:
    fake_google.claims = claims

    assert _reason(GoogleRefusedError) == reason


@pytest.mark.parametrize("issuer", ["https://accounts.google.com", "accounts.google.com"])
def test_both_names_of_the_issuer_are_accepted(fake_google: FakeGoogle, issuer: str) -> None:
    fake_google.claims = {"iss": issuer, "azp": None}

    assert _exchange().subject == SUBJECT


@pytest.mark.parametrize(
    ("claim", "seconds", "reason"),
    [("exp", -120, "ExpiredSignatureError"), ("iat", 120, "ImmatureSignatureError")],
)
def test_a_token_outside_its_time_is_refused_and_a_small_difference_is_not(
    fake_google: FakeGoogle, claim: str, seconds: int, reason: str
) -> None:
    now = int(time.time())
    fake_google.claims = {claim: now + seconds // 4}
    assert _exchange().subject == SUBJECT

    fake_google.claims = {claim: now + seconds}
    assert _reason(GoogleRefusedError) == reason


def test_a_token_signed_by_another_key_is_refused(fake_google: FakeGoogle) -> None:
    fake_google.token_answer = {"id_token": fake_google.token(signed_by="TEST-key-of-another")}

    assert _reason(GoogleRefusedError) == "InvalidSignatureError"


def test_an_altered_token_is_refused(fake_google: FakeGoogle) -> None:
    header, _claims, signature = fake_google.token().split(".")
    _header, others, _signature = fake_google.token(sub="TEST-another-person").split(".")
    fake_google.token_answer = {"id_token": f"{header}.{others}.{signature}"}

    assert _reason(GoogleRefusedError) == "InvalidSignatureError"


def test_a_token_without_a_signature_or_with_a_shared_secret_is_refused(
    fake_google: FakeGoogle,
) -> None:
    claims = jwt.decode(fake_google.token(), options={"verify_signature": False})
    # The published key as the secret: the confusion of the two algorithms.
    # Made by hand, because the library refuses to make it.
    parts = [
        base64.urlsafe_b64encode(json.dumps(part).encode()).rstrip(b"=")
        for part in ({"alg": "HS256", "typ": "JWT", "kid": KEY_ID}, claims)
    ]
    public = private_key(KEY_ID).public_key()
    shared = public.public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    mac = hmac.new(shared, b".".join(parts), hashlib.sha256).digest()
    confused = b".".join([*parts, base64.urlsafe_b64encode(mac).rstrip(b"=")]).decode()
    for token in (
        jwt.encode(claims, "", algorithm="none", headers={"kid": KEY_ID}),
        confused,
        jwt.encode(claims, private_key(KEY_ID), algorithm="RS512", headers={"kid": KEY_ID}),
        jwt.encode(claims, private_key(KEY_ID), algorithm="RS256"),
    ):
        fake_google.token_answer = {"id_token": token}
        assert _reason(GoogleRefusedError) == "token_header"
    # Each was refused before any key was asked for.
    assert fake_google.calls(google.load().keys_endpoint) == 0


@pytest.mark.parametrize("token", ["", "TEST", "a.b.c", "x" * 20_000])
def test_what_is_not_a_token_is_refused(fake_google: FakeGoogle, token: str) -> None:
    fake_google.token_answer = {"id_token": token}

    assert _reason(GoogleRefusedError) == "DecodeError"


@pytest.mark.parametrize(
    ("claims", "authoritative"),
    [
        ({"email": "Test.Person@GMAIL.com"}, True),
        ({"email_verified": "true"}, True),
        ({"email": "person@school.example", "hd": "school.example"}, True),
        ({"email": "person@school.example"}, False),
        ({"email": "person@school.example", "hd": ""}, False),
        ({"email": "person@school.example", "hd": " "}, False),
        ({"email": "person@school.example", "hd": True}, False),
        (
            {"email": "person@school.example", "hd": "school.example", "email_verified": False},
            False,
        ),
        ({"email_verified": False}, False),
        ({"email_verified": None}, False),
        ({"email_verified": 1}, False),
        ({"email_verified": "True"}, False),
        ({"email": "person@gmail.com.example"}, False),
        ({"email": "person@notgmail.com"}, False),
        ({"email": None}, False),
        ({"email": [EMAIL]}, False),
    ],
)
def test_google_is_authoritative_only_for_verified_gmail_and_workspace_addresses(
    fake_google: FakeGoogle, claims: dict[str, Any], authoritative: bool
) -> None:
    fake_google.claims = claims

    assert _exchange().email_is_authoritative is authoritative


# --- Google's keys -----------------------------------------------------------------------


def test_the_keys_are_kept_and_asked_for_again_when_they_are_old(
    fake_google: FakeGoogle, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = [1000.0]
    monkeypatch.setattr("caipo.accounts.google.time.monotonic", lambda: now[0])
    address = google.load().keys_endpoint

    _exchange()
    now[0] += google.load().keys_lifetime_seconds - 1
    _exchange()
    assert fake_google.calls(address) == 1

    now[0] += 2
    _exchange()
    assert fake_google.calls(address) == 2


def test_an_unknown_key_is_looked_for_once_in_an_interval(
    fake_google: FakeGoogle, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = [1000.0]
    monkeypatch.setattr("caipo.accounts.google.time.monotonic", lambda: now[0])
    address = google.load().keys_endpoint
    _exchange()
    now[0] += google.load().keys_refetch_seconds

    fake_google.token_answer = {"id_token": fake_google.token(key_id="TEST-key-2")}
    for _attempt in range(3):
        assert _reason(GoogleRefusedError) == "unknown_key"
    assert fake_google.calls(address) == 2

    # Google has begun to use a new key: it is found after the interval.
    fake_google.keys.append(published_key("TEST-key-2"))
    now[0] += google.load().keys_refetch_seconds
    assert _exchange().subject == SUBJECT
    assert fake_google.calls(address) == 3


@pytest.mark.parametrize(
    "keys",
    [
        [],
        ["TEST"],
        [{"kid": KEY_ID, "kty": "oct", "k": "VEVTVA", "alg": "HS256"}],
        [published_key(KEY_ID, use="enc")],
        [published_key(KEY_ID, alg="RS512")],
        [published_key(KEY_ID, kid=7)],
        [published_key(KEY_ID, n="")],
    ],
    ids=["none", "not-a-key", "a-secret", "to-encrypt", "another-algorithm", "no-name", "broken"],
)
def test_only_a_usable_rsa_key_for_signatures_is_taken(
    fake_google: FakeGoogle, keys: list[Any]
) -> None:
    fake_google.keys = keys

    assert _reason(GoogleUnavailableError) == "no_keys"


def test_without_keys_they_are_not_asked_for_again_at_once(fake_google: FakeGoogle) -> None:
    fake_google.keys_answer = http_error(503)

    assert _reason(GoogleUnavailableError) == "HTTP 503"
    assert _reason(GoogleUnavailableError) == "no_keys"
    assert fake_google.calls(google.load().keys_endpoint) == 1


# --- Answers of every kind ---------------------------------------------------------------


def test_a_code_that_google_refuses_is_refused(fake_google: FakeGoogle) -> None:
    fake_google.token_answer = http_error(400, {"error": "invalid_grant"})

    assert _reason(GoogleRefusedError) == "code_refused"


@pytest.mark.parametrize(
    ("answer", "reason"),
    [
        (http_error(400, {"error": "redirect_uri_mismatch"}), "HTTP 400"),
        (http_error(400, ["invalid_grant"]), "HTTP 400"),
        (http_error(400), "HTTP 400"),
        (http_error(401, {"error": "invalid_client"}), "HTTP 401"),
        (http_error(401, {"error": "invalid_grant"}), "HTTP 401"),
        (http_error(302), "HTTP 302"),
        (http_error(503), "HTTP 503"),
        (TimeoutError(), "TimeoutError"),
        (urllib.error.URLError(f"TEST {CODE}"), "URLError"),
        (ConnectionResetError("TEST"), "ConnectionResetError"),
        (http.client.IncompleteRead(b"TEST"), "IncompleteRead"),
        (b"not json", "not_json"),
        (b"\xff", "not_json"),
        (b"[" * 60_000, "not_json"),
        ([], "not_an_object"),
        ({}, "no_token"),
        ({"id_token": 7}, "no_token"),
        (b'{"id_token": "' + b"x" * 70_000 + b'"}', "too_long"),
    ],
)
def test_no_usable_answer_is_never_a_refusal(
    fake_google: FakeGoogle, answer: object, reason: str
) -> None:
    fake_google.token_answer = answer

    assert _reason(GoogleUnavailableError) == reason


def test_an_answer_that_trickles_in_is_stopped_by_the_deadline(
    fake_google: FakeGoogle, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = [1000.0]
    monkeypatch.setattr("caipo.accounts.google.time.monotonic", lambda: now[0])

    class Trickle(io.BytesIO):
        reads = 0

        def read1(self, size: int | None = -1, /) -> bytes:
            self.reads += 1
            now[0] += google.load().timeout_seconds / 4
            return b" "

    trickle = Trickle()
    fake_google.token_answer = trickle

    assert _reason(GoogleUnavailableError) == "too_slow"
    assert trickle.reads == 5


def test_the_real_caller_follows_no_redirect_and_uses_no_proxy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    built: list[Any] = []

    class Opener:
        def open(self, request: urllib.request.Request, timeout: float) -> object:
            return (request.full_url, timeout)

    def build_opener(*handlers: Any) -> Opener:
        built.extend(handlers)
        return Opener()

    monkeypatch.setenv("https_proxy", "http://proxy.example.invalid")
    monkeypatch.setattr(urllib.request, "build_opener", build_opener)
    request = urllib.request.Request("https://example.invalid/")  # noqa: S310 - nothing is opened

    assert google._open(request, 3.0) == ("https://example.invalid/", 3.0)

    proxies, redirects = built
    assert isinstance(proxies, urllib.request.ProxyHandler) and not vars(proxies)["proxies"]
    assert isinstance(redirects, urllib.request.HTTPRedirectHandler)
    moved = http.client.HTTPMessage()
    assert (
        redirects.redirect_request(
            request, io.BytesIO(), 302, "TEST", moved, "https://example.invalid/other"
        )
        is None
    )


# --- The settings ------------------------------------------------------------------------


def test_only_these_addresses_of_google_are_used() -> None:
    loaded = google.load()

    assert loaded.authorization_endpoint == "https://accounts.google.com/o/oauth2/v2/auth"
    assert loaded.token_endpoint == "https://oauth2.googleapis.com/token"
    assert loaded.keys_endpoint == "https://www.googleapis.com/oauth2/v3/certs"


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (('"https://oauth2', '"http://oauth2'), "https"),
        (('"https://www.googleapis', '"http://www.googleapis'), "https"),
        (('issuers = ["https://accounts.google.com", ', 'issuers = ["", '), "issuers"),
        (("timeout_seconds = 10", "timeout_seconds = 0"), "positive"),
        (("max_response_bytes = 65536", "max_response_bytes = 0"), "positive"),
        (("clock_leeway_seconds = 60", "clock_leeway_seconds = 600"), "minute"),
    ],
)
def test_settings_outside_what_the_code_does_are_refused(
    tmp_path: Path, change: tuple[str, str], message: str
) -> None:
    text = google.PATH.read_text(encoding="utf-8")
    assert text.count(change[0]) == 1
    path = tmp_path / "google.toml"
    path.write_text(text.replace(*change), encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        google.load(path)
