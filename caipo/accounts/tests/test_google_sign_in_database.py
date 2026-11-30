"""Sign-in with Google in the database: its constraints, returns made at the same time,
and migration 0017 applied and reversed (ADR-0027)."""

import threading
from collections.abc import Callable, Iterator

import pytest
from django.conf import LazySettings
from django.db import IntegrityError, connection, connections, transaction
from django.db.migrations.executor import MigrationExecutor

from caipo.accounts import services
from caipo.accounts.models import (
    AuthenticationEvent,
    AuthenticationEventType,
    ExternalIdentity,
    RoleEvent,
    User,
)
from caipo.accounts.services import GoogleSignInOutcome, GoogleSignInResult
from caipo.accounts.tests.fixtures import supporting_account
from caipo.accounts.tests.google_fake import (
    CODE,
    NONCE,
    RETURN_ADDRESS,
    SUBJECT,
    VERIFIER,
    FakeGoogle,
)

pytestmark = [pytest.mark.services, pytest.mark.django_db(transaction=True)]

BEFORE = ("accounts", "0016_segments")
AFTER = ("accounts", "0017_external_identity")
SOURCE = "203.0.113.10"
WAIT_SECONDS = 30


def _sign_in() -> GoogleSignInResult:
    return services.sign_in_with_google(
        code=CODE, verifier=VERIFIER, nonce=NONCE, redirect_uri=RETURN_ADDRESS, source=SOURCE
    )


def _at_the_same_time(count: int, operation: Callable[[], object]) -> list[object]:
    """Run the operation several times together, each on its own connection."""
    barrier = threading.Barrier(count)
    results: list[object] = [None] * count

    def run(index: int) -> None:
        try:
            barrier.wait(timeout=WAIT_SECONDS)
            results[index] = operation()
        except Exception as error:  # recorded and asserted on by the test, not hidden
            results[index] = error
        finally:
            connections.close_all()

    threads = [threading.Thread(target=run, args=(index,)) for index in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=WAIT_SECONDS)
        assert not thread.is_alive(), "an operation did not finish"
    return results


# --- Constraints -------------------------------------------------------------------------


def _user(name: str) -> User:
    return supporting_account(f"test.{name}@caipo.test")


@pytest.mark.parametrize(
    ("provider", "subject", "constraint"),
    [
        ("TEST", "TEST", "accounts_externalidentity_provider_known"),
        ("google", "", "accounts_externalidentity_subject_given"),
    ],
)
def test_the_database_rejects_an_unknown_provider_and_an_empty_subject(
    provider: str, subject: str, constraint: str
) -> None:
    user = _user("one")
    with pytest.raises(IntegrityError, match=constraint), transaction.atomic():
        ExternalIdentity.objects.create(user=user, provider=provider, subject=subject)


def test_the_database_ties_one_person_at_google_to_one_account_and_back() -> None:
    first, second = _user("one"), _user("two")
    ExternalIdentity.objects.create(user=first, provider="google", subject=SUBJECT)

    for user, subject, constraint in (
        (second, SUBJECT, "accounts_externalidentity_one_account"),
        (first, "TEST-another", "accounts_externalidentity_one_per_provider"),
    ):
        with pytest.raises(IntegrityError, match=constraint), transaction.atomic():
            ExternalIdentity.objects.create(user=user, provider="google", subject=subject)
    # An identifier of Google's is case-sensitive.
    ExternalIdentity.objects.create(user=second, provider="google", subject="TEST-Case")
    assert not ExternalIdentity.objects.filter(subject="test-case").exists()


# --- At the same time ----------------------------------------------------------------------


@pytest.mark.usefixtures("fake_google")
def test_returns_of_one_new_person_at_once_make_one_account() -> None:
    results = _at_the_same_time(4, _sign_in)

    user = User.objects.get()
    assert [
        (result.outcome, result.user) if isinstance(result, GoogleSignInResult) else result
        for result in results
    ] == [(GoogleSignInOutcome.SIGNED_IN, user)] * 4
    assert ExternalIdentity.objects.count() == RoleEvent.objects.count() == 1


def test_people_registering_at_once_do_not_pass_the_limit_together(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    settings.ACCOUNT_REGISTRATION_SOURCE_LIMIT = 2
    numbers = iter(range(1, 100))
    lock = threading.Lock()

    def answer() -> object:
        with lock:
            number = next(numbers)
        return {
            "id_token": fake_google.token(sub=f"5{number}", email=f"test.many{number}@gmail.com")
        }

    fake_google.token_answer = answer

    results = _at_the_same_time(5, _sign_in)

    outcomes = [
        result.outcome if isinstance(result, GoogleSignInResult) else result for result in results
    ]
    assert outcomes.count(GoogleSignInOutcome.SIGNED_IN) == 2
    assert outcomes.count(GoogleSignInOutcome.THROTTLED) == 3
    assert User.objects.count() == ExternalIdentity.objects.count() == 2


def test_refusals_at_once_store_no_more_than_the_limit(
    fake_google: FakeGoogle, settings: LazySettings
) -> None:
    settings.LOGIN_THROTTLE_SOURCE_FAILURES = 2
    fake_google.claims = {"email_verified": False}

    results = _at_the_same_time(5, _sign_in)

    assert all(
        isinstance(result, GoogleSignInResult) and result.user is None for result in results
    ), results
    assert (
        AuthenticationEvent.objects.filter(
            event_type=AuthenticationEventType.EXTERNAL_LOGIN_FAILURE
        ).count()
        == 2
    )


# --- The migration -------------------------------------------------------------------------


def _migrate(target: tuple[str, str]) -> None:
    MigrationExecutor(connection).migrate([target])


def _has_table() -> bool:
    return "accounts_externalidentity" in connection.introspection.table_names()


@pytest.fixture
def latest_afterwards() -> Iterator[None]:
    """Always return the schema to the latest migration, whatever the test did."""
    try:
        yield
    finally:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())


@pytest.mark.usefixtures("latest_afterwards")
def test_the_migration_can_be_reversed_and_applied_again_and_keeps_every_account() -> None:
    user = _user("kept")

    _migrate(BEFORE)
    assert not _has_table()

    _migrate(AFTER)
    assert _has_table()
    assert User.objects.get(pk=user.pk).email == user.email


@pytest.mark.usefixtures("latest_afterwards", "fake_google")
def test_reversing_it_fails_once_someone_signed_in_with_google_and_loses_nothing() -> None:
    assert _sign_in().outcome == GoogleSignInOutcome.SIGNED_IN

    with pytest.raises(IntegrityError, match="event_type_known"):
        _migrate(BEFORE)

    assert AFTER in MigrationExecutor(connection).loader.applied_migrations
    assert ExternalIdentity.objects.get().subject == SUBJECT
