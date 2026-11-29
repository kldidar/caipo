"""What CAIPO asks of Google for a sign-in, and how it checks the answer (ADR-0027).

This is the only module that calls Google, and it calls two addresses: one
exchanges a one-time code for an ID token, the other publishes the keys that
sign those tokens. Both are in `google.toml`. Redirects and proxies are not
followed, and each call has a limit on its time and its size.

It decides nothing about accounts. It returns who Google says the person is,
and only after every check of the token has passed. Nothing is stored. No
code, token, address, or identifier is logged or put into an error: the text
of every error raised here is one of a few fixed reasons, the name of an
exception's type, or an HTTP status.
"""

import base64
import hashlib
import http.client
import json
import threading
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import IO, Any

import jwt
from django.conf import settings
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables

PATH = Path(__file__).with_name("google.toml")

# Nothing more is asked for: no name, no picture, and no access to anything
# of the person's at Google.
SCOPE = "openid email"
ALGORITHM = "RS256"
MAX_SUBJECT_LENGTH = 255

_CHUNK = 16_384


class GoogleUnavailableError(Exception):
    """Google gave no usable answer. It says nothing about the person signing in."""


class GoogleRefusedError(Exception):
    """The code or the ID token was not accepted."""


@dataclass(frozen=True)
class GoogleSettings:
    authorization_endpoint: str
    token_endpoint: str
    keys_endpoint: str
    issuers: tuple[str, ...]
    timeout_seconds: float
    max_response_bytes: int
    keys_lifetime_seconds: float
    keys_refetch_seconds: float
    clock_leeway_seconds: int


@dataclass(frozen=True)
class GoogleIdentity:
    """Who Google says the person is, from an ID token that passed every check.

    `subject` is the identifier to recognise them by; it never changes. The
    address can change, and `email_is_authoritative` says whether Google's
    word is enough that it is theirs now: a verified address of Gmail or of
    Google Workspace. For any other, the address may have changed hands.
    """

    subject: str = field(repr=False)
    email: str = field(repr=False)
    email_is_authoritative: bool


@cache
def load(path: Path = PATH) -> GoogleSettings:
    """Read the settings. Raises ValueError if one is outside what the code does."""
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    loaded = GoogleSettings(
        authorization_endpoint=str(data["authorization_endpoint"]),
        token_endpoint=str(data["token_endpoint"]),
        keys_endpoint=str(data["keys_endpoint"]),
        issuers=tuple(str(issuer) for issuer in data["issuers"]),
        timeout_seconds=float(data["timeout_seconds"]),
        max_response_bytes=int(data["max_response_bytes"]),
        keys_lifetime_seconds=float(data["keys_lifetime_seconds"]),
        keys_refetch_seconds=float(data["keys_refetch_seconds"]),
        clock_leeway_seconds=int(data["clock_leeway_seconds"]),
    )
    for address in (loaded.authorization_endpoint, loaded.token_endpoint, loaded.keys_endpoint):
        if not address.startswith("https://"):
            raise ValueError("Google is reached over https only.")
    if not loaded.issuers or not all(loaded.issuers):
        raise ValueError("The issuers of Google's tokens are required.")
    limits = (
        loaded.timeout_seconds,
        loaded.max_response_bytes,
        loaded.keys_lifetime_seconds,
        loaded.keys_refetch_seconds,
    )
    if min(limits) <= 0 or not 0 <= loaded.clock_leeway_seconds <= 60:
        raise ValueError("Every limit is positive, and clocks differ by a minute at most.")
    return loaded


@sensitive_variables()
def authorization_url(*, redirect_uri: str, state: str, nonce: str, verifier: str) -> str:
    """Return the address of Google to send the browser to.

    It carries the PKCE challenge, never the verifier it is made from.
    """
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest())
    query = urllib.parse.urlencode(
        {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "response_type": "code",
            "scope": SCOPE,
            "redirect_uri": redirect_uri,
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge.rstrip(b"=").decode("ascii"),
            "code_challenge_method": "S256",
            # Whoever shares a browser chooses which Google account is used.
            "prompt": "select_account",
        }
    )
    return f"{load().authorization_endpoint}?{query}"


@sensitive_variables()
def exchange(*, code: str, verifier: str, nonce: str, redirect_uri: str) -> GoogleIdentity:
    """Exchange a one-time code for an ID token, check it in full, and say who it names.

    Side effects: one call to Google for the token, and one for its published
    keys if they are not held or the token names a key that is not among
    them. Must not be called inside a database transaction, which would stay
    open while Google answers.

    Raises GoogleRefusedError if Google does not accept the code or the token
    fails any check, and GoogleUnavailableError if Google gives no usable
    answer.
    """
    form = {
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": verifier,
        "redirect_uri": redirect_uri,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
    }
    try:
        answer = _call(load().token_endpoint, urllib.parse.urlencode(form).encode("ascii"))
    except urllib.error.HTTPError as error:
        # Only this one error is about the code. Any other, such as a client
        # that Google does not know, is about this site's own configuration.
        if error.code == 400 and _error_code(error) == "invalid_grant":
            raise GoogleRefusedError("code_refused") from None
        raise GoogleUnavailableError(f"HTTP {error.code}") from None
    token = answer.get("id_token")
    if not isinstance(token, str):
        raise GoogleUnavailableError("no_token")
    return _identity(_claims(token, nonce))


@sensitive_variables()
def _claims(token: str, nonce: str) -> dict[str, Any]:
    """Return the claims of an ID token that passes every check (ADR-0027 point 10)."""
    configuration = load()
    try:
        header = jwt.get_unverified_header(token)
        key_id = header.get("kid")
        # Checked before a key is looked for, and again by the library.
        if header.get("alg") != ALGORITHM or not isinstance(key_id, str):
            raise GoogleRefusedError("token_header")
        claims: dict[str, Any] = jwt.decode(
            token,
            key=_keys.get(key_id),
            algorithms=[ALGORITHM],
            audience=settings.GOOGLE_CLIENT_ID,
            issuer=list(configuration.issuers),
            leeway=configuration.clock_leeway_seconds,
            options={
                "require": ["iss", "aud", "sub", "exp", "iat", "nonce"],
                # One audience, and exactly this site: never one of several.
                "strict_aud": True,
            },
        )
    except jwt.PyJWTError as error:
        raise GoogleRefusedError(type(error).__name__) from None
    if "azp" in claims and claims["azp"] != settings.GOOGLE_CLIENT_ID:
        raise GoogleRefusedError("token_azp")
    claimed = claims["nonce"]
    if not isinstance(claimed, str) or not constant_time_compare(claimed, nonce):
        raise GoogleRefusedError("token_nonce")
    return claims


@sensitive_variables()
def _identity(claims: dict[str, Any]) -> GoogleIdentity:
    subject = claims["sub"]
    if (
        not isinstance(subject, str)
        or not 0 < len(subject) <= MAX_SUBJECT_LENGTH
        or not subject.isascii()
        or not subject.isprintable()
    ):
        raise GoogleRefusedError("token_subject")
    email = claims.get("email")
    if not isinstance(email, str):
        email = ""
    # Google's documentation shows it both as a boolean and as text.
    verified = claims.get("email_verified")
    is_verified = verified is True or verified == "true"
    hosted_domain = claims.get("hd")
    is_hosted = isinstance(hosted_domain, str) and bool(hosted_domain.strip())
    is_gmail = email.lower().endswith("@gmail.com")
    return GoogleIdentity(
        subject=subject,
        email=email,
        email_is_authoritative=is_verified and (is_gmail or is_hosted),
    )


# --- Google's published keys ---------------------------------------------------------


class _Keys:
    """Google's published signing keys, kept in this process for a limited time.

    A token that names a key not held here can make them be asked for again,
    but only once in a set interval, so that made-up tokens cannot turn every
    sign-in into a call.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._by_id: dict[str, jwt.PyJWK] = {}
        self._fetched_at: float | None = None
        self._asked_at: float | None = None

    def get(self, key_id: str) -> jwt.PyJWK:
        """Return the key with this identifier.

        Raises GoogleRefusedError if Google publishes no such key, and
        GoogleUnavailableError if its keys cannot be had now.
        """
        configuration = load()
        with self._lock:
            now = time.monotonic()
            fresh = (
                self._fetched_at is not None
                and now - self._fetched_at < configuration.keys_lifetime_seconds
            )
            if fresh and key_id in self._by_id:
                return self._by_id[key_id]
            if (
                self._asked_at is not None
                and now - self._asked_at < configuration.keys_refetch_seconds
            ):
                if fresh:
                    raise GoogleRefusedError("unknown_key")
                raise GoogleUnavailableError("no_keys")
            self._asked_at = now
            self._by_id = _published_keys()
            self._fetched_at = time.monotonic()
            if key_id not in self._by_id:
                raise GoogleRefusedError("unknown_key")
            return self._by_id[key_id]


_keys = _Keys()


def _published_keys() -> dict[str, jwt.PyJWK]:
    try:
        answer = _call(load().keys_endpoint)
    except urllib.error.HTTPError as error:
        raise GoogleUnavailableError(f"HTTP {error.code}") from None
    published = answer.get("keys")
    keys: dict[str, jwt.PyJWK] = {}
    for item in published if isinstance(published, list) else []:
        # Only an RSA key for signatures: never a secret that could be taken
        # for one.
        if (
            isinstance(item, dict)
            and isinstance(item.get("kid"), str)
            and item.get("kty") == "RSA"
            and item.get("use", "sig") == "sig"
            and item.get("alg", ALGORITHM) == ALGORITHM
        ):
            try:
                keys[item["kid"]] = jwt.PyJWK.from_dict(item, algorithm=ALGORITHM)
            except jwt.PyJWTError:
                # Not a usable key. A token that names it is refused as unknown.
                continue
    if not keys:
        raise GoogleUnavailableError("no_keys")
    return keys


# --- The calls -----------------------------------------------------------------------


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    """Refuses every redirect: the answer then is an HTTPError with its status."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: http.client.HTTPMessage,
        newurl: str,
    ) -> None:
        return None


def _open(request: urllib.request.Request, timeout: float) -> Any:
    """Make one call. The tests replace this, so that none reaches a network."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirects())
    # S310: both addresses are fixed in google.toml, and load() accepts only https.
    return opener.open(request, timeout=timeout)


@sensitive_variables()
def _call(address: str, body: bytes | None = None) -> dict[str, Any]:
    """Make one call and return its JSON object.

    Raises urllib.error.HTTPError for an answer with an error status or a
    redirect, for the caller to judge, and GoogleUnavailableError for
    anything else that is not a JSON object within the limits.
    """
    configuration = load()
    request = urllib.request.Request(  # noqa: S310 - load() accepts only https addresses
        address,
        data=body,
        headers={"Accept": "application/json", "User-Agent": "caipo"},
        method="GET" if body is None else "POST",
    )
    deadline = time.monotonic() + configuration.timeout_seconds
    try:
        with _open(request, configuration.timeout_seconds) as response:
            answer = json.loads(_read(response, deadline))
    except urllib.error.HTTPError:
        raise
    except (OSError, http.client.HTTPException) as error:
        # URLError and TimeoutError are kinds of OSError.
        raise GoogleUnavailableError(type(error).__name__) from None
    except ValueError, RecursionError:
        raise GoogleUnavailableError("not_json") from None
    if not isinstance(answer, dict):
        raise GoogleUnavailableError("not_an_object")
    return answer


def _read(response: Any, deadline: float) -> bytes:
    """Read an answer in pieces. The socket's own timeout is for each piece
    alone, so a slow answer is stopped by the deadline."""
    limit = load().max_response_bytes
    content = bytearray()
    while chunk := response.read1(_CHUNK):
        content += chunk
        if len(content) > limit:
            raise GoogleUnavailableError("too_long")
        if time.monotonic() > deadline:
            raise GoogleUnavailableError("too_slow")
    return bytes(content)


def _error_code(error: urllib.error.HTTPError) -> str:
    """Return the code in the body of an error, or nothing. Only the code is read."""
    try:
        body = json.loads(error.read(load().max_response_bytes))
    except OSError, http.client.HTTPException, ValueError, RecursionError:
        # Without a readable code it is not known to be about the one-time code.
        return ""
    code = body.get("error") if isinstance(body, dict) else None
    return code if isinstance(code, str) else ""
