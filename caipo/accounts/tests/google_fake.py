"""A stand-in for Google that reaches no network and signs real ID tokens (ADR-0027).

Registered for the whole suite by the conftest.py at the repository root. The
tokens are signed with RSA keys made for the run, so the checks under test
are the real ones.
"""

import email.message
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import cache
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from django.conf import LazySettings
from jwt.algorithms import RSAAlgorithm

from caipo.accounts import google

# Visibly synthetic.
CLIENT_ID = "TEST-client.example.invalid"
CLIENT_SECRET = "TEST-client-secret-not-real"
CODE = "TEST-one-time-code"
VERIFIER = "TEST-verifier-" + "v" * 40
NONCE = "TEST-nonce"
RETURN_ADDRESS = "http://testserver/login/google/callback/"
SUBJECT = "100000000000000000001"
EMAIL = "test.person@gmail.com"
KEY_ID = "TEST-key-1"


@cache
def private_key(key_id: str) -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def published_key(key_id: str, **changes: Any) -> dict[str, Any]:
    key: dict[str, Any] = json.loads(RSAAlgorithm.to_jwk(private_key(key_id).public_key()))
    return {**key, "kid": key_id, "use": "sig", "alg": "RS256", **changes}


def http_error(code: int, body: object = None) -> urllib.error.HTTPError:
    content = b"" if body is None else json.dumps(body).encode()
    return urllib.error.HTTPError(
        "https://example.invalid", code, "TEST", email.message.Message(), io.BytesIO(content)
    )


class FakeGoogle:
    """Answers the two calls. A test changes the claims, or a whole answer."""

    def __init__(self) -> None:
        self.requests: list[urllib.request.Request] = []
        self.timeouts: list[float] = []
        # Replaced claims; None removes one.
        self.claims: dict[str, Any] = {}
        self.keys: list[Any] = [published_key(KEY_ID)]
        # What the token or keys address gives instead: an exception, bytes,
        # something to read, an object for JSON, or a function that makes one of
        # them for each call.
        self.token_answer: Any = None
        self.keys_answer: Any = None

    def token(self, *, key_id: str = KEY_ID, signed_by: str | None = None, **claims: Any) -> str:
        now = int(time.time())
        content = {
            "iss": "https://accounts.google.com",
            "aud": CLIENT_ID,
            "azp": CLIENT_ID,
            "sub": SUBJECT,
            "email": EMAIL,
            "email_verified": True,
            "nonce": NONCE,
            "iat": now,
            "exp": now + 3600,
            **self.claims,
            **claims,
        }
        return jwt.encode(
            {name: value for name, value in content.items() if value is not None},
            private_key(signed_by or key_id),
            algorithm="RS256",
            headers={"kid": key_id},
        )

    def open(self, request: urllib.request.Request, timeout: float) -> Any:
        self.requests.append(request)
        self.timeouts.append(timeout)
        addresses = google.load()
        if request.full_url == addresses.token_endpoint:
            answer = self.token_answer
            if answer is None:
                answer = {"id_token": self.token(), "access_token": "TEST-access-token"}
        else:
            assert request.full_url == addresses.keys_endpoint
            answer = {"keys": self.keys} if self.keys_answer is None else self.keys_answer
        if callable(answer):
            answer = answer()
        if isinstance(answer, BaseException):
            raise answer
        if isinstance(answer, io.BytesIO):
            return answer
        return io.BytesIO(answer if isinstance(answer, bytes) else json.dumps(answer).encode())

    def calls(self, address: str) -> int:
        return sum(request.full_url == address for request in self.requests)

    def sent_form(self) -> dict[str, list[str]]:
        (request,) = [r for r in self.requests if r.full_url == google.load().token_endpoint]
        assert isinstance(request.data, bytes)
        return urllib.parse.parse_qs(request.data.decode())


@pytest.fixture
def fake_google(monkeypatch: pytest.MonkeyPatch, settings: LazySettings) -> FakeGoogle:
    """Turn sign-in with Google on, with a synthetic client, and stand in for Google."""
    settings.GOOGLE_SIGN_IN_OPEN = True
    settings.GOOGLE_CLIENT_ID = CLIENT_ID
    settings.GOOGLE_CLIENT_SECRET = CLIENT_SECRET
    fake = FakeGoogle()
    monkeypatch.setattr(google, "_open", fake.open)
    # No key of another test is held.
    monkeypatch.setattr(google, "_keys", google._Keys())
    return fake
