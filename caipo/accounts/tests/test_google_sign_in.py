"""Who a sign-in with Google signs in, and what it never does (ADR-0027)."""

import logging
from datetime import timedelta
from typing import Any

import pytest
from django.conf import LazySettings
from django.core import mail as django_mail
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from caipo.accounts import google, selectors, services
from caipo.accounts.models import (
    AccountEvent,
    AccountStatus,
    AuthenticationEvent,
    ExternalIdentity,
    PasswordReset,
    RoleEvent,
    User,
)
from caipo.accounts.selectors import Permission, Role
from caipo.accounts.services import (
    GoogleSignInOutcome,
    GoogleSignInResult,
    PasswordResetOutcome,
    RoleChangeError,
    SignInOutcome,
)
from caipo.accounts.tests.fixtures import (
    Clock,
    UserFactory,
    approving_administrator,
    enrolled_device,
    logged,
    signed_in,
)
from caipo.accounts.tests.google_fake import (
    CLIENT_SECRET,
    CODE,
    EMAIL,
    NONCE,
    RETURN_ADDRESS,
    SUBJECT,
    VERIFIER,
    FakeGoogle,
    http_error,
)

pytestmark = [pytest.mark.services, pytest.mark.django_db]

SOURCE = "203.0.113.10"
OTHER_SOURCE = "203.0.113.20"
PASSWORD = "TEST-passphrase-chosen-by-the-owner"
OTHER_SUBJECT = "200000000000000000002"

SIGNED_IN = GoogleSignInOutcome.SIGNED_IN
REFUSED = GoogleSignInOutcome.REFUSED
THROTTLED = GoogleSignInOutcome.THROTTLED
UNAVAILABLE = GoogleSignInOutcome.UNAVAILABLE


def _sign_in(source: str = SOURCE) -> GoogleSignInResult:
    return services.sign_in_with_google(
        code=CODE,
        verifier=VERIFIER,
        nonce=NONCE,
        redirect_uri=RETURN_ADDRESS,
        source=source,
    )


def _registered() -> User:
    result = _sign_in()
    assert result.outcome == SIGNED_IN and result.user is not None
    return result.user


def _events() -> list[tuple[str, int | None]]:
    return list(AuthenticationEvent.objects.order_by("id").values_list("event_type", "user_id"))


def _account(status: AccountStatus, *roles: Role) -> User:
    now = timezone.now()
    waiting = status == AccountStatus.PENDING_VERIFICATION
    user = User(
        email=EMAIL,
        status=status,
        activated_at=None if waiting else now,
        email_verified_at=None if waiting else now,
    )
    user.set_password(PASSWORD)
    user.save()
    for role in roles:
        services.grant_role(
            actor=approving_administrator(), user=user, role=role, reason="TEST role"
        )
    return user


def _state() -> tuple[list[dict[str, Any]], ...]:
    return tuple(
        list(model._default_manager.order_by("pk").values())
        for model in (User, RoleEvent, ExternalIdentity, AccountEvent)
    )


# --- Registering -------------------------------------------------------------------------


@pytest.mark.usefixtures("fake_google")
def test_a_new_person_gets_a_readers_account_and_is_signed_in() -> None:
    user = _registered()

    user.refresh_from_db()
    assert (user.email, user.status) == (EMAIL, AccountStatus.ACTIVE)
    assert user.email_verified_at is not None and user.activated_at is not None
    assert not user.has_usable_password()
    assert selectors.roles_of(user) == {Role.READER}
    identity = ExternalIdentity.objects.get()
    assert (identity.user_id, identity.provider, identity.subject) == (user.pk, "google", SUBJECT)
    (grant,) = RoleEvent.objects.filter(user=user)
    assert grant.actor is None and "ADR-0027" in grant.reason
    (event,) = AccountEvent.objects.all()
    assert (event.event_type, event.user_id) == ("account_registered_externally", user.pk)
    assert _events() == [("external_login_success", user.pk)]
    # It can do what a Reader can, and nothing that writes.
    held = selectors.permissions_of(signed_in(user))
    assert Permission.ASSISTANT_ASK in held and Permission.ROLES_MANAGE not in held
    assert django_mail.outbox == []


def test_the_address_is_stored_lower_cased(fake_google: FakeGoogle) -> None:
    fake_google.claims = {"email": "Test.Person@GMAIL.com"}

    assert _registered().email == EMAIL


@pytest.mark.parametrize(
    "claims",
    [
        {"email_verified": False},
        {"email": "person@school.example"},
        {"email": None},
        {"email": "@gmail.com"},
        {"email": f"{'a' * 250}@gmail.com"},
    ],
    ids=["unverified", "not-authoritative", "none", "invalid", "too-long"],
)
def test_an_address_that_cannot_be_used_makes_no_account(
    fake_google: FakeGoogle, claims: dict[str, Any]
) -> None:
    fake_google.claims = claims

    assert _sign_in().outcome == REFUSED

    assert not User.objects.exists() and not ExternalIdentity.objects.exists()
    assert _events() == [("external_login_failure", None)]


@pytest.mark.usefixtures("fake_google")
def test_where_registration_is_closed_only_an_account_that_exists_is_signed_in(
    settings: LazySettings,
) -> None:
    settings.REGISTRATION_OPEN = False
    assert _sign_in().outcome == REFUSED
    assert not User.objects.exists()

    settings.REGISTRATION_OPEN = True
    user = _registered()
    settings.REGISTRATION_OPEN = False
    assert _sign_in().user == user


# --- Nobody's account is taken over --------------------------------------------------------


@pytest.mark.parametrize("status", list(AccountStatus))
@pytest.mark.parametrize("roles", [(), (Role.READER,), (Role.ADMINISTRATOR, Role.RESEARCHER)])
@pytest.mark.usefixtures("fake_google")
def test_an_account_that_has_the_address_is_neither_signed_in_to_nor_changed(
    status: AccountStatus, roles: tuple[Role, ...]
) -> None:
    owner = _account(status, *roles)
    before = _state()

    result = _sign_in()

    assert (result.outcome, result.user, result.challenge) == (REFUSED, None, None)
    assert _state() == before
    # The refusal does not name the account, so it counts against nobody.
    assert _events()[-1] == ("external_login_failure", None)
    owner.refresh_from_db()
    assert owner.check_password(PASSWORD)


def test_the_case_of_the_address_changes_nothing(fake_google: FakeGoogle) -> None:
    _account(AccountStatus.ACTIVE, Role.ADMINISTRATOR)
    before = _state()
    fake_google.claims = {"email": EMAIL.upper()}

    assert _sign_in().outcome == REFUSED
    assert _state() == before


@pytest.mark.usefixtures("fake_google")
def test_the_published_shared_address_is_refused_though_it_has_no_account(
    settings: LazySettings,
) -> None:
    settings.SHARED_ACCOUNT_EMAIL = EMAIL

    assert _sign_in().outcome == REFUSED
    assert not User.objects.exists()


def test_the_person_is_recognised_by_the_identifier_whatever_their_address_is_now(
    fake_google: FakeGoogle,
) -> None:
    user = _registered()

    for email in ("test.renamed@gmail.com", "someone@school.example", None):
        fake_google.claims = {"email": email, "email_verified": False}
        assert _sign_in().user == user
    user.refresh_from_db()
    assert user.email == EMAIL


def test_another_person_who_now_has_the_address_is_refused(fake_google: FakeGoogle) -> None:
    _registered()
    before = _state()
    fake_google.claims = {"sub": OTHER_SUBJECT}

    assert _sign_in().outcome == REFUSED
    assert _state() == before


def test_an_account_whose_address_another_now_uses_at_google_is_not_signed_in_to(
    fake_google: FakeGoogle,
) -> None:
    first = _registered()
    fake_google.claims = {"sub": OTHER_SUBJECT, "email": "test.another@gmail.com"}
    second = _registered()
    # The first person took the second's address at Google.
    fake_google.claims = {"email": "test.another@gmail.com"}

    assert _sign_in().user == first != second


@pytest.mark.usefixtures("fake_google")
def test_a_disabled_account_is_refused() -> None:
    user = _registered()
    services.disable_user(actor=approving_administrator(), user=user)

    result = _sign_in()

    assert (result.outcome, result.user) == (REFUSED, None)
    assert _events()[-1] == ("external_login_failure", None)


@pytest.mark.usefixtures("fake_google")
def test_an_active_second_factor_is_still_asked_for() -> None:
    user = _registered()
    enrolled_device(user)

    result = _sign_in()

    assert (result.outcome, result.user) == (GoogleSignInOutcome.SECOND_FACTOR_REQUIRED, None)
    assert result.challenge and result.challenge not in repr(result)
    assert _events()[-1] == ("mfa_challenge_issued", user.pk)


# --- A Reader, with one way in -------------------------------------------------------------


@pytest.mark.parametrize("role", [Role.RESEARCHER, Role.REVIEWER, Role.ADMINISTRATOR])
@pytest.mark.usefixtures("fake_google")
def test_the_account_can_be_given_no_role_but_reader(role: Role) -> None:
    user = _registered()
    administrator = approving_administrator()

    with pytest.raises(RoleChangeError):
        services.grant_role(actor=administrator, user=user, role=role, reason="TEST")

    assert selectors.roles_of(user) == {Role.READER}
    detail = selectors.account_for_administration(administrator, user.pk)
    assert detail is not None and detail.grantable == ()


@pytest.mark.usefixtures("fake_google")
def test_the_reader_role_can_be_taken_away_and_given_back() -> None:
    user = _registered()
    administrator = approving_administrator()

    services.revoke_role(actor=administrator, user=user, role=Role.READER, reason="TEST")
    assert selectors.roles_of(user) == frozenset()
    assert _sign_in().user == user
    services.grant_role(actor=administrator, user=user, role=Role.READER, reason="TEST")
    assert selectors.roles_of(user) == {Role.READER}


@pytest.mark.usefixtures("fake_google")
def test_a_role_that_got_there_another_way_is_never_used_on_googles_word() -> None:
    user = _registered()
    RoleEvent.objects.create(
        user=user,
        role=Role.RESEARCHER,
        event_type="granted",
        actor=approving_administrator().user,
        reason="TEST written past the service",
    )

    assert _sign_in().outcome == REFUSED


@pytest.mark.usefixtures("fake_google")
@pytest.mark.parametrize("password", ["", "!", PASSWORD])
def test_no_password_signs_in_to_the_account(password: str) -> None:
    user = _registered()

    for attempt in (password, user.password):
        result = services.sign_in(email=EMAIL, password=attempt, source=SOURCE)
        assert (result.outcome, result.user) == (SignInOutcome.REFUSED, None)


@pytest.mark.usefixtures("fake_google")
def test_its_password_cannot_be_reset_by_message_or_by_a_token() -> None:
    user = _registered()

    services.request_password_reset(
        email=EMAIL, source=SOURCE, reset_url=lambda token: f"https://caipo.test/#{token}"
    )

    assert django_mail.outbox == [] and not PasswordReset.objects.exists()
    # The request is recorded as any other is.
    assert _events()[-1] == ("password_reset_requested", user.pk)
    # Nor with a token that got there another way.
    token = services._issue_password_reset(user)
    result = services.reset_password(token=token, password=PASSWORD, source=SOURCE)
    assert result.outcome == PasswordResetOutcome.REFUSED
    user.refresh_from_db()
    assert not user.has_usable_password()


@pytest.mark.usefixtures("fake_google")
def test_it_cannot_enrol_a_second_factor() -> None:
    user = _registered()

    with pytest.raises(PermissionDenied):
        services.start_mfa_enrollment(actor=signed_in(user), password=PASSWORD, source=SOURCE)


@pytest.mark.usefixtures("fake_google")
def test_registering_its_address_again_sends_nothing_and_changes_nothing() -> None:
    user = _registered()

    services.register_account(
        email=EMAIL, source=OTHER_SOURCE, activation_url=lambda token: f"https://x.test/#{token}"
    )

    assert django_mail.outbox == []
    user.refresh_from_db()
    assert user.status == AccountStatus.ACTIVE and not user.has_usable_password()


def test_an_ordinary_account_keeps_every_way_it_had(user_with_roles: UserFactory) -> None:
    user = user_with_roles(Role.READER)

    services.grant_role(
        actor=approving_administrator(), user=user, role=Role.RESEARCHER, reason="TEST"
    )
    services.request_password_reset(
        email=user.email, source=SOURCE, reset_url=lambda token: f"https://caipo.test/#{token}"
    )

    assert selectors.roles_of(user) == {Role.READER, Role.RESEARCHER}
    assert len(django_mail.outbox) == 1


# --- Limits ------------------------------------------------------------------------------


def test_refusals_with_google_and_with_a_password_share_the_limit_of_a_source(
    fake_google: FakeGoogle, settings: LazySettings, clock: Clock
) -> None:
    limit = settings.LOGIN_THROTTLE_SOURCE_FAILURES
    fake_google.token_answer = lambda: http_error(400, {"error": "invalid_grant"})
    for number in range(limit):
        if number % 2:
            assert _sign_in().outcome == REFUSED
        else:
            services.sign_in(
                email=f"test.nobody{number}@caipo.test", password="TEST", source=SOURCE
            )
    calls, events = len(fake_google.requests), AuthenticationEvent.objects.count()

    # Neither Google nor the database is reached again from this source.
    assert _sign_in().outcome == THROTTLED
    password = services.sign_in(email="test.x@caipo.test", password="TEST", source=SOURCE)
    assert password.outcome == SignInOutcome.THROTTLED
    assert (len(fake_google.requests), AuthenticationEvent.objects.count()) == (calls, events)

    # Another source is not held back, and the limit lifts by itself.
    fake_google.token_answer = None
    assert _sign_in(OTHER_SOURCE).outcome == SIGNED_IN
    clock(settings.LOGIN_THROTTLE_WINDOW + timedelta(seconds=1))
    assert _sign_in().outcome == SIGNED_IN


def test_refusals_with_google_never_count_against_an_account(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    _account(AccountStatus.ACTIVE)
    for _attempt in range(settings.LOGIN_THROTTLE_ACCOUNT_FAILURES + 1):
        assert _sign_in(OTHER_SOURCE).outcome == REFUSED

    result = services.sign_in(email=EMAIL, password=PASSWORD, source=SOURCE)
    assert result.outcome == SignInOutcome.SIGNED_IN


def test_googles_failures_are_not_refusals_and_have_a_limit_of_their_own(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    limit = settings.GOOGLE_UNAVAILABLE_SOURCE_LIMIT
    _account(AccountStatus.ACTIVE)
    fake_google.token_answer = http_error(503)
    for _attempt in range(limit):
        assert _sign_in().outcome == UNAVAILABLE
    calls = len(fake_google.requests)

    assert _sign_in().outcome == THROTTLED
    assert len(fake_google.requests) == calls
    assert _events() == [("external_login_unavailable", None)] * limit
    # Signing in with a password goes on.
    result = services.sign_in(email=EMAIL, password=PASSWORD, source=SOURCE)
    assert result.outcome == SignInOutcome.SIGNED_IN


def test_accounts_made_with_google_and_by_address_share_the_registration_limit(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    limit = settings.ACCOUNT_REGISTRATION_SOURCE_LIMIT
    for number in range(limit):
        if number % 2:
            fake_google.claims = {"sub": f"3{number}", "email": f"test.new{number}@gmail.com"}
            assert _sign_in().outcome == SIGNED_IN
        else:
            services.register_account(
                email=f"test.new{number}@caipo.test",
                source=SOURCE,
                activation_url=lambda token: f"https://caipo.test/#{token}",
            )
    assert User.objects.count() == limit

    fake_google.claims = {"sub": "400", "email": "test.late@gmail.com"}
    assert _sign_in().outcome == THROTTLED
    services.register_account(
        email="test.late@caipo.test",
        source=SOURCE,
        activation_url=lambda token: f"https://caipo.test/#{token}",
    )
    assert User.objects.count() == limit

    # Someone who already has an account still signs in.
    fake_google.claims = {"sub": "31", "email": "test.new1@gmail.com"}
    assert _sign_in().outcome == SIGNED_IN
    fake_google.claims = {"sub": "400", "email": "test.late@gmail.com"}
    assert _sign_in(OTHER_SOURCE).outcome == SIGNED_IN


# --- Off, and what is logged -----------------------------------------------------------------


def test_while_it_is_off_nothing_is_reached(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    settings.GOOGLE_SIGN_IN_OPEN = False

    with pytest.raises(PermissionDenied):
        _sign_in()

    assert fake_google.requests == [] and _events() == []


def test_no_transaction_is_open_while_google_answers(
    fake_google: FakeGoogle, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The test itself runs in a transaction, so what is counted is how many
    # savepoints are open within it.
    from django.db import connection

    depth = len(connection.savepoint_ids)
    seen: list[int] = []
    answer = fake_google.open

    def look(request: Any, timeout: float) -> Any:
        seen.append(len(connection.savepoint_ids))
        return answer(request, timeout)

    monkeypatch.setattr(google, "_open", look)

    assert _sign_in().outcome == SIGNED_IN
    assert seen == [depth, depth]


def test_nothing_of_the_person_the_code_or_the_secret_is_logged_or_stored(
    fake_google: FakeGoogle, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    token = fake_google.token()
    fake_google.token_answer = {"id_token": token, "access_token": "TEST-access-token"}
    user = _registered()
    assert _sign_in().outcome == SIGNED_IN
    fake_google.token_answer = {"id_token": fake_google.token(nonce="TEST-wrong-nonce")}
    assert _sign_in().outcome == REFUSED
    fake_google.token_answer = http_error(503, {"error": f"TEST {CODE}"})
    assert _sign_in().outcome == UNAVAILABLE

    records = logged(r for r in caplog.records if r.name.startswith("caipo"))
    assert "google_signed_in" in records and "google_unavailable" in records
    stored = repr(list(AuthenticationEvent.objects.values()))
    stored += repr(list(AccountEvent.objects.values())) + repr(list(RoleEvent.objects.values()))
    for secret in (CODE, VERIFIER, NONCE, CLIENT_SECRET, token, "TEST-access-token", EMAIL):
        assert secret not in records
        assert secret not in stored
    assert SUBJECT not in records and SUBJECT not in stored
    assert SUBJECT not in str(ExternalIdentity.objects.get(user=user))


# --- Where a sign-in begins --------------------------------------------------------------


def test_the_address_to_begin_at_is_googles_and_never_holds_the_verifier(
    fake_google: FakeGoogle,
) -> None:
    address = services.google_authorization_url(
        redirect_uri=RETURN_ADDRESS, state="TEST-state", nonce=NONCE, verifier=VERIFIER
    )

    assert address.startswith(google.load().authorization_endpoint + "?")
    assert "state=TEST-state" in address and VERIFIER not in address
    assert fake_google.requests == []


def test_there_is_no_address_to_begin_at_while_it_is_off(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    settings.GOOGLE_SIGN_IN_OPEN = False

    with pytest.raises(PermissionDenied):
        services.google_authorization_url(
            redirect_uri=RETURN_ADDRESS, state="TEST-state", nonce=NONCE, verifier=VERIFIER
        )
