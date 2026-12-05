# Development environment

How to set up and run CAIPO locally. The environment provides a pinned Python environment and two backing services, PostgreSQL and Redis. The application is a Django skeleton: settings, the User foundation, sign-in with TOTP multi-factor authentication, account administration, the registry of countries, languages, and institutions, health endpoints, and structured logging.

Last verified end to end on 2026-10-02. What was verified, and what was not, is recorded in [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §9.

## Development is not production

`docker-compose.yml` is for local development and CI only. It publishes database and broker ports on the loopback interface so that tools on the host can reach them, and it runs no application containers. The production deployment ([ADR-0008](adr/0008-deployment-strategy.md), Proposed) will be a separate configuration with network zones, TLS, backups, and no published data ports. Do not deploy this file. `manage.py runserver` is likewise a development server only.

## Prerequisites

| Tool | Version verified | Notes |
|---|---|---|
| Docker with the Compose plugin | Docker 29.8.1, Compose v5.5.1 | On WSL2, enable WSL integration for your distribution in Docker Desktop |
| `uv` | 0.12.21 | Manages Python and dependencies |
| Git | 2.53.0 | |

Python 3.14 is required (`.python-version`). If it is not installed, `uv` downloads it.

Nothing else needs to be installed on the host. There is no Makefile; commands are run with `uv` and `docker compose` directly.

## First-time setup

```sh
uv sync                      # create .venv and install the locked dependencies
cp .env.example .env         # then edit .env
```

In `.env`, set `POSTGRES_PASSWORD`, `REDIS_PASSWORD`, and `DJANGO_SECRET_KEY` to three different generated values:

```sh
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

Set `TOTP_ENCRYPTION_KEY` to a fourth, which has its own form, 32 random bytes as URL-safe Base64:

```sh
python3 -c "import base64, secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"
```

An `.env` created before the Django skeleton existed also needs the `DJANGO_SETTINGS_MODULE` line from `.env.example`, and one created before multi-factor authentication existed needs the `TOTP_ENCRYPTION_KEY` line. Without it every `manage.py` command stops with an error naming the variable. The test suite does not need it: it generates its own key.

`.env` is ignored by git. Every variable is documented in `.env.example`. Compose refuses to start while a required variable is empty.

## Services

| Service | Image | Published on | Data |
|---|---|---|---|
| `postgres` | PostgreSQL 18.6 | `127.0.0.1:15432` | Named volume `caipo_postgres_data` |
| `redis` | Redis 8.10.2 | `127.0.0.1:16379` | None. Redis holds only data that may be lost. |

The host ports are deliberately not the defaults (5432, 6379), so they do not collide with a PostgreSQL or Redis installed directly on the host. Change `POSTGRES_PORT` or `REDIS_PORT` in `.env` if needed.

```sh
docker compose up -d --wait   # start and wait until both are healthy
docker compose ps             # status and health
docker compose logs -f        # follow logs
docker compose stop           # stop, keep containers and data
docker compose down           # remove containers, keep the database volume
docker compose down -v        # remove containers AND delete the database (read the warning below)
```

### Deleting the database

**`docker compose down -v` deletes the database volume, and nothing brings it back.** Every account, second factor, registry record, and audit event in it is lost. It is never a fix for a failing test: the tests use their own database, `test_<POSTGRES_DB>`, and do not touch the development database. Before deleting a development database that holds anything you want to keep, back it up and check that the backup restores:

```sh
mkdir -p -m 700 ~/caipo-backups
docker compose exec -T postgres sh -c 'pg_dump --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --format=custom' \
  > ~/caipo-backups/caipo_dev_$(date -u +%Y%m%d_%H%M%S).dump
chmod 600 ~/caipo-backups/*.dump
```

The command runs inside the container, so the password is not typed or shown. To check a backup, restore it into a throwaway database (`createdb`, then `pg_restore --exit-on-error`, then `dropdb`, each run inside the container) and compare row counts. A backup holds account data and password hashes: keep it out of the repository, which ignores `*.dump`, and readable by you alone.

Where the steps below say to recreate the development database, they mean this command, after this backup.

### Checking health

`docker compose ps` shows `healthy` for both services. To check by hand:

```sh
docker compose exec postgres sh -c 'pg_isready --host=127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
docker compose exec redis redis-cli ping
```

To check connectivity from the host with the credentials in `.env`, run the tests (below).

### Things to know

- `POSTGRES_PASSWORD` is applied only when the database volume is first created. Changing it in `.env` later does not change it in the database. Change it inside PostgreSQL. Recreating the database also applies it, and deletes everything in it ("Deleting the database" above).
- The database is created with UTF-8 encoding and PostgreSQL's built-in `C.UTF-8` collation provider, set explicitly in the Compose file.
- Redis requires the password and has persistence turned off.

## Dependencies

Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`, which is committed.

```sh
uv sync                               # install exactly what the lockfile says
uv sync --locked                      # same, but fail if the lockfile is out of date (use in CI)
uv add <package>                      # add a runtime dependency and update the lockfile
uv add --group dev <package>          # add a development dependency
uv lock                               # re-resolve after editing pyproject.toml by hand
uv lock --upgrade-package <package>   # upgrade one package
uv lock --check                       # verify the lockfile matches pyproject.toml
```

Do not use `pip install`. Every new dependency needs the justification described in [CLAUDE.md](../CLAUDE.md).

The `redis` client is capped below 6.5. The cap was set because Celery's transport library required it (see the comment in `pyproject.toml`). [ADR-0004](adr/0004-asynchronous-jobs.md), accepted on 2026-11-05, uses no Celery, so the cap is reviewed when Phase 2 adds the job system. Nothing of the job system is installed before then.

## Running Django

Django commands read their configuration from the environment, so they are run with the `.env` file. The services must be running.

```sh
uv run --env-file .env python manage.py check            # system checks
uv run --env-file .env python manage.py showmigrations   # migration state
uv run --env-file .env python manage.py migrate          # apply migrations to the development database
uv run --env-file .env python manage.py runserver        # http://127.0.0.1:8000/
```

### Settings

| Module | Used by | Notes |
|---|---|---|
| `caipo.config.settings.base` | Imported by the others; the type checker | Reads nothing from the environment. Holds no secret key, no encryption key, and no database. |
| `caipo.config.settings.development` | `manage.py`, through `DJANGO_SETTINGS_MODULE` in `.env` | `DEBUG` on, loopback hosts only, cookies allowed over plain HTTP. Requires `TOTP_ENCRYPTION_KEY`. |
| `caipo.config.settings.testing` | `pytest`, always | Generates its own secret key and TOTP encryption key for each run |
| `caipo.config.settings.production` | The default when `DJANGO_SETTINGS_MODULE` is unset | A baseline, not a complete production configuration. Also requires `DJANGO_ALLOWED_HOSTS`, a comma-separated list without wildcards, refuses a `DJANGO_SECRET_KEY` shorter than 50 characters, and refuses a `TOTP_ENCRYPTION_KEY` that is not 32 bytes of URL-safe Base64. |

A required variable that is missing stops start-up with an error naming the variable. If a command reports that `DJANGO_ALLOWED_HOSTS` is not set during local work, `DJANGO_SETTINGS_MODULE` is missing from `.env` and the production settings were selected.

### Health endpoints

| Path | Meaning | Response |
|---|---|---|
| `/health/live/` | The process is serving requests. Touches nothing else. | `200` `{"status": "ok"}` |
| `/health/ready/` | The process can reach PostgreSQL. | `200` `{"status": "ok", "checks": {"database": "ok"}}`, or `503` with `"unavailable"` in both places |

```sh
curl -i http://127.0.0.1:8000/health/ready/
```

Both accept `GET` only and are reachable without signing in. Readiness does not check Redis yet, because the application does not use it yet.

### Logs

Logs are written to standard output as one JSON object per line, with `timestamp`, `level`, `logger`, `message`, and `correlation_id`. The start-up banner of `runserver` is printed by Django outside the logging system and is plain text.

## Signing in

```sh
uv run --env-file .env python manage.py migrate
uv run --env-file .env python manage.py create_first_administrator
uv run --env-file .env python manage.py runserver        # then http://127.0.0.1:8000/login/
```

`create_first_administrator` creates the first account. Every later account is created by an Administrator on the accounts page ("Creating accounts" below), or registered by its owner on the site with the Reader role ("Registering an account" below). It is interactive and works once; what it asks for, and why it has no options, is in [SECURITY.md](../SECURITY.md), "The first Administrator". Have an authenticator application at hand (any that implements TOTP: six digits, 30 seconds): after the email address, the password, and the confirmation, the command writes a key to the terminal, once, and asks for the code the application shows for it. The account is created only when a code is accepted. After three codes that are not, nothing has been created and the command can be run again. To start again locally after it has succeeded, recreate the development database, which deletes everything in it ("Deleting the database" above).

During an initial deployment it is run once, by the person installing the system, in a terminal on the server and under the settings of that environment, after `migrate` and before anyone needs to sign in. In a container that means an interactive session, for example `docker compose exec` with a terminal attached. It cannot be put in a start-up script, because it refuses to run without a terminal.

The pages are `/login/` and `/logout/`. A view never checks a password itself: `caipo.accounts.services.sign_in` decides, throttles, and records, and the view only establishes the session. After 5 refused attempts for one email address, or 20 from one source, within 15 minutes, the page answers 429; signing in successfully from another address does not lift that, waiting does. The limits are `LOGIN_THROTTLE_*` in `caipo/config/settings/base.py`. The decisions, and what is deferred to later increments, are in [ADR-0013](adr/0013-authentication-core-and-first-administrator-bootstrap.md).

The first Administrator signs in with its password and then a code from the authenticator that was set up by the command: the password alone signs nobody in, and there is no setting that changes it. See the next section.

A development database whose Administrator was created before the bootstrap set up the second factor (migration `accounts/0005_second_factor_approval`) has an Administrator whose second factor nobody approved, and nobody who could approve it. Recreate that database, after the backup described in "Deleting the database".

The sign-in tests use the real Argon2 hasher, which is why the suite takes about a minute.

## Two-step verification

Decided in [ADR-0014](adr/0014-totp-mfa-and-authentication-assurance.md); what it does and does not protect is in [SECURITY.md](../SECURITY.md), "Multi-factor authentication as implemented".

To enrol, sign in and open `/account/second-factor/`. Give the password again to get a key, add the key to an authenticator application (any that implements TOTP: six digits, 30 seconds), and enter the current code. The key is shown once; if it is lost before the code is entered, start again. There is no QR code.

A Reader or Researcher account does all of that by itself. A Reviewer or Administrator account cannot: its password must not be enough to give it a second factor. Such an account is shown its key together with a request number, and codes are not accepted until an Administrator has approved that request. The person gives the number to an Administrator themselves, not through the site. The Administrator, signed in with their own second factor, opens `/administration/second-factor-requests/`, ticks the confirmation for the request with that number, and approves it. The person then enters the current code. Asking for a key again makes a new request with a new number and no approval. The first Administrator is the exception: its second factor is set up by `create_first_administrator`.

From then on `/login/` asks for the password and then, at `/login/verify/`, for a code. A code works once, so signing in again within the same 30 seconds means waiting for the next code.

| Page | Method | What it does |
|---|---|---|
| `/login/verify/` | GET, POST | Asks for the code of a sign-in whose password was accepted. Nobody is signed in until the code is. |
| `/account/second-factor/` | GET | Shows whether two-step verification is off, awaiting approval, awaiting its first code, or on |
| `/account/second-factor/enrol/` | POST | Password again; issues a new key and shows it once, with a request number where approval is needed |
| `/account/second-factor/confirm/` | POST | A code from the new key; turns two-step verification on. Refused while the request awaits approval. |
| `/account/second-factor/replace/` | POST | Password and a current code; gives up the present key and issues a new one, which needs approval where enrolling did |
| `/account/second-factor/disable/` | POST | Password and a current code; turns it off |
| `/administration/second-factor-requests/` | GET | For an Administrator signed in with a second factor: the requests that await a decision |
| `/administration/second-factor-requests/<number>/approve/` | POST | Approves one request; needs the ticked confirmation. Refused to the Administrator who authorised the account's recovery. |
| `/administration/second-factor-requests/<number>/reject/` | POST | Rejects one request and discards its key |
| `/administration/recovery-requests/` | GET | For an Administrator signed in with a second factor: the recovery requests that await a decision |
| `/administration/recovery-requests/<number>/authorize/` | POST | Authorises one request, which revokes the account's lost device; needs the ticked confirmation |
| `/administration/recovery-requests/<number>/reject/` | POST | Rejects one request and removes it |
| `/account/second-factor/history/` | GET | For any signed-in account, on its password alone: the history of the recoveries of its own second factor. Read-only. |
| `/administration/recoveries/` | GET | For an Administrator signed in with a second factor: the history of the recoveries of every account. Read-only. |

After 5 refused codes for one account within 15 minutes the pages answer 429 until earlier refusals are 15 minutes old. Nothing lifts that sooner. The limits and lifetimes are `MFA_*` and `TOTP_*` in `caipo/config/settings/base.py`.

**The encryption key.** TOTP secrets are stored encrypted under `TOTP_ENCRYPTION_KEY`. Changing that key, or losing it, makes every enrolled second factor unusable: each enrolled account is refused at the code step. Locally, recreate the development database, which deletes everything in it ("Deleting the database" above), or delete the rows of `accounts_totpdevice`; back up first either way. Rotating the key without that loss is not built; it is designed with the deployment decision (ADR-0008).

**A lost device.** There are no recovery codes. A Reviewer or Administrator asks for recovery on the page that takes the code (`/login/verify/`) and is shown a request number. An Administrator who is signed in with a trusted second factor authorises or rejects that number at `/administration/recovery-requests/` within 30 minutes; authorising deletes the lost device and ends the account's sessions. The account then signs in with its password and enrols again, and a different Administrator approves at `/administration/second-factor-requests/`: the one who authorised is refused. An authorisation that is not made answers with one sentence and status 409 whatever the reason; the reason is in the log line `mfa_recovery.decision_unavailable`. Two things to know locally: no recovery is authorised within 24 hours of the account's password reset, and recovering an Administrator needs two other Administrators with trusted second factors, a Reviewer two Administrators. With fewer, an Administrator is recovered by the break-glass command below, and a Reviewer is not recovered until two Administrators exist. For a Reader or Researcher, the account's row in `accounts_totpdevice` has to be deleted in the database by its owner, or the development database recreated. The decisions are in [ADR-0017](adr/0017-account-recovery.md). Keep a second Administrator in any database that matters.

**Seeing a recovery.** After its device was revoked, the account is told so on the signed-in page (`/login/`), with the time, each time it is signed in, and reads the steps at `/account/second-factor/history/`: requests, rejections, the authorisation, the approval of the enrolment that follows, the completion, and anything the break-glass command did. An Administrator signed in with a trusted second factor reads the same steps for every account at `/administration/recoveries/`. Both pages show the latest step first, fifty to a page (`?page=2`), and change nothing. A decision names the Administrator who made it by email address; a step the command performed names nobody.

**Messages about a recovery.** Three fixed one-line messages, written to `data/outbox/` like every other message here. A request sends one to the account. An authorisation sends one to the account and one to every other active Administrator. The break-glass command sends the account one when it revokes, and every other active Administrator one for either of its actions. Only an account whose email address was verified is sent anything, so the first Administrator, whose address never was, is sent none. A message is sent after the change is committed; one that cannot be sent is logged as `mfa_recovery.notice_not_sent` and changes nothing.

**The break-glass command.** For an Administrator who lost the device when two other Administrators with trusted second factors do not exist, which includes the only Administrator:

```sh
uv run --env-file .env python manage.py recover_mfa_break_glass
```

It is interactive, takes no option, and refuses to run without a terminal on its input and its output, like `create_first_administrator`. It asks for the email address of the account, a request number, and a phrase, and the phrase chooses what it does. It is run twice for the only Administrator:

1. The owner asks for recovery at `/login/verify/` and is shown a request number. Within 30 minutes, run the command with that number and type `revoke lost second factor`. The device is deleted and the account's sessions end.
2. The owner signs in with the password, asks for a new enrolment at `/account/second-factor/`, and is shown a key and another request number. Run the command with that number and type `approve enrolment after recovery`.
3. The owner gives the first code of the new device at `/account/second-factor/`. Only that makes it active.

Where one other Administrator has a trusted second factor, the command does step 1 and that Administrator approves the enrolment at `/administration/second-factor-requests/`. The command sets no password and creates no second factor. It answers every refusal with one sentence; the reason is in the log line `mfa_recovery.break_glass_unavailable`. It also refuses for an account that is not an Administrator, and while the Administrators who could do it through the pages exist. The revocation, and only the revocation, is refused within 24 hours of the account's password reset; the approval has no such wait, as an Administrator's approval has none. What it checks and records is in [SECURITY.md](../SECURITY.md), "The break-glass command". Who ran it is not recorded by the application; how a deployment records that waits for ADR-0008.

## Creating accounts

Decided in [ADR-0015](adr/0015-account-lifecycle-and-email-verification.md); what it protects is in [SECURITY.md](../SECURITY.md), "Account lifecycle as implemented".

An Administrator, signed in with their second factor, opens `/administration/accounts/`, gives an email address, and chooses one role. The account is created awaiting verification and a message is sent to that address. The Administrator never sets a password.

**No email is sent in development.** Each message is written to a file in `data/outbox/`, which git ignores. Open the newest file there to find the link:

```sh
ls -t data/outbox/ | head -1
```

The link is `http://127.0.0.1:8000/activate/#<token>`. Opening it shows a form with the token filled in; the person chooses a password and is sent to `/login/`. The link works once and for 48 hours. "Send the message again" on the accounts page writes a new file and makes the earlier link stop working. Delete the files in `data/outbox/` when you are done: each holds a link that can still be used.

| Page | Method | What it does |
|---|---|---|
| `/administration/accounts/` | GET | For an Administrator signed in with a second factor: the form, the accounts that await verification, and every account with its status, roles, and second factor |
| `/administration/accounts/create/` | POST | Creates an account that awaits verification and sends its message |
| `/administration/accounts/<id>/send-verification/` | POST | Sends the message again, with a new link |
| `/administration/accounts/<id>/` | GET | One account: its status, roles, second factor, and role history, and the changes that can be made to it |
| `/administration/accounts/<id>/grant-role/` | POST | Grants one role, with a reason |
| `/administration/accounts/<id>/revoke-role/` | POST | Revokes one role, with a reason |
| `/administration/accounts/<id>/disable/` | POST | Disables the account, once the confirmation is ticked |
| `/administration/accounts/<id>/enable/` | POST | Enables a disabled account |
| `/activate/` | GET, POST | Public. Verifies the address and sets the password, given the token from the message. |

Roles are granted and revoked, and accounts disabled and enabled, on the account's page: open it from the list. Every change is recorded with the Administrator's account and, for a role, the reason. An Administrator is offered no change to their own account, and the last active Administrator can be neither disabled nor have the role revoked.

The limits and the lifetime are `ACCOUNT_ACTIVATION_*` in `caipo/config/settings/base.py`. The address used in links is `PUBLIC_BASE_URL`: fixed in development, and read from `CAIPO_PUBLIC_URL` in production, which accepts only `https://host[:port]` and refuses to start without it. In production no email service is configured yet (ADR-0008), so there a message is refused and the page says it could not be sent.

A new Reviewer or Administrator account, once activated, still has to turn on two-step verification with an Administrator's approval before the role gives it anything (see above).

## Registering an account

Decided in [ADR-0021](adr/0021-registration-for-the-reader-role.md); what it protects is in [SECURITY.md](../SECURITY.md), "Registration as implemented".

Somebody who is not signed in opens `/register/` (linked from the home page and the sign-in page) and gives an email address. The page answers the same way whatever the address. For an address that has no account, an account is created awaiting verification, with the Reader role, and the same message as for an account an Administrator creates is written to `data/outbox/`:

```sh
ls -t data/outbox/ | head -1
```

Opening the link (`http://127.0.0.1:8000/activate/#<token>`) and choosing a password activates the account, which can then read the workspace and add nothing. Registering again with the address of an account that awaits verification sends the message again with a new link, at most three times an hour; an active or disabled account is sent nothing. At most ten registrations an hour are taken from one source. The limits are `ACCOUNT_REGISTRATION_*` in `caipo/config/settings/base.py`.

| Page | Method | What it does |
|---|---|---|
| `/register/` | GET, POST | Public. Takes an email address and, for an address with no account, creates a Reader's account awaiting verification and sends its message. Always the same answer. |

Registering never gives another role. An Administrator grants one on the account's page, `/administration/accounts/<id>/`, with a reason.

## Signing in with Google

Optional, and only in development ([ADR-0027](adr/0027-sign-in-with-google-for-readers.md)). Without the two values below there is no button, and everything else works as before. Nothing here costs money, and no payment method is needed. If Google asks for one, stop. Google changes the names in its console from time to time.

1. Open <https://console.cloud.google.com/> with your own Google account. Create a project, for example `caipo-dev`, and make sure that it is the one selected.
2. Open **Google Auth Platform** (or **APIs & Services → OAuth consent screen**) and fill in the first setup: an app name, your email address, the audience **External**, and your contact address. Add no logo and no scopes: CAIPO asks only for `openid` and `email`. Leave the app in testing. If Google later refuses your test account, add it under **Audience → Test users**.
3. Under **Clients**, create a client of the type **Web application**. Leave **Authorised JavaScript origins** empty. Under **Authorised redirect URIs** add exactly this address, with `127.0.0.1` and the last `/`:

   ```
   http://127.0.0.1:8000/login/google/callback/
   ```

4. Copy the client ID and the client secret into **your own `.env`**, and nowhere else. Google may show the secret only once. Never send it to anyone, paste it into a chat, or commit it.

   ```
   GOOGLE_CLIENT_ID=...
   GOOGLE_CLIENT_SECRET=...
   ```

5. Apply the migrations and start the server again, because it reads `.env` only when it starts:

   ```
   uv run --env-file .env python manage.py migrate
   uv run --env-file .env python manage.py runserver
   ```

6. Open <http://127.0.0.1:8000/login/>. Use `127.0.0.1` and not `localhost`, because the cookie and Google's return belong to that address. Choose **Continue with Google**.

Use a Google account whose address **has no CAIPO account**. Your Administrator's address is refused by design, and nothing about that account changes: it still signs in with its password and its code. A new account is a Reader, can be given no other role, and cannot be recovered if its Google account is lost. Only Gmail and Google Workspace addresses can be used.

| What you see | What it usually means |
|---|---|
| There is no button | One of the two values is empty, or the server was not started again |
| Google says `redirect_uri_mismatch` | The address in step 3 is not exactly the same |
| "This Google account cannot be used here" | The address already has a CAIPO account, or is not Gmail or Workspace; or the sign-in took more than ten minutes or was begun at `localhost` |
| "Google did not answer" | There is no connection, or the client ID or secret is wrong. The server's log says which: `HTTP 401` is usually the client |

To turn it off, empty either value and start the server again. Accounts already made with Google stay, and cannot be signed in to while it is off. Sessions that are open go on until they end.

## The assistants

Optional, and only with a key of the model provider ([ADR-0025](adr/0025-demonstrator-assistants.md)). While `GROQ_API_KEY` is empty, the research assistant at `/assistant/` and the help panel say they are not configured, and everything else works as before. The tests never use it: they use the fake provider.

1. Create a key for Groq's API with your own account, on the free tier. Add no payment method: the project's budget is zero, and without one no call can be charged ([SECURITY.md](../SECURITY.md), "The assistants' foundation as implemented").
2. Put it in **your own `.env`**, and nowhere else, then start the server again:

   ```
   GROQ_API_KEY=...
   ```

Each question is sent to Groq under its terms for the free tier, with the evidence found for it, and stored here with the answer. The model, its settings, and the daily quotas are in the versioned `caipo/assistant/assistant.toml`, not in the environment. Ask about the stored values or the demonstration texts, for example *What share of the population of Uzbekistan used the Internet in 2024?*

## Contributed articles

Decided in [ADR-0022](adr/0022-contributed-articles.md).

A Reader, Researcher, or Reviewer opens **Articles → Write an article**, accepts CC BY 4.0, and sends it. It awaits review and is shown only to its author ("Your articles") until a Reviewer or an Administrator, signed in with a second factor, opens **Article review**, reads it, and publishes or declines it with a reason. A published article can be withdrawn with a reason. Nobody decides about their own article. At most five articles a day from one account (`ARTICLE_SUBMISSION_*` in `caipo/config/settings/base.py`).

| Page | Method | Who |
|---|---|---|
| `/articles/` | GET | Readers of the workspace: the published articles |
| `/articles/new/` | GET, POST | Accounts that may send an article |
| `/articles/mine/` | GET | The same: their own articles, with each decision and its reason |
| `/articles/<id>/` | GET | A published article for every reader; any article for its author |
| `/articles/review/` | GET | Reviewers and Administrators with a second factor: what awaits review, and what was decided |
| `/articles/review/<id>/` | GET, POST | The same: one article, and the decision about it |

## Resetting a forgotten password

Decided in [ADR-0016](adr/0016-password-reset.md).

Somebody who is not signed in opens `/password-reset/` (linked from the sign-in page) and gives an email address. The page answers the same way whether or not the address has an account. For an active account a message is written to `data/outbox/`, as for a new account:

```sh
ls -t data/outbox/ | head -1
```

The link is `http://127.0.0.1:8000/password-reset/confirm/#<token>`. Opening it shows a form with the token filled in; the person chooses a new password and is sent to `/login/`. Nobody is signed in by it. The link works once and for 1 hour, and asking again makes the earlier link stop working. An account that awaits verification or is disabled gets no message.

| Page | Method | What it does |
|---|---|---|
| `/password-reset/` | GET, POST | Public. Takes an email address and, for an active account, sends the message. Always the same answer, with status 200, also when throttled. |
| `/password-reset/confirm/` | GET, POST | Public. Sets the new password, given the token from the message. Status 429 once too many tokens from one source were refused. |

A reset changes the password only. The second factor, its approval, and the roles are as they were; sessions and a pending sign-in established under the old password stop working; the limits on sign-in attempts and on second-factor codes are not cleared. A lost device is not recovered by it (see "A lost device" above).

The limits and the lifetime are `PASSWORD_RESET_*` in `caipo/config/settings/base.py`: 5 requests an hour for one email address, 20 requests in 15 minutes from one source, and 10 refused tokens in 15 minutes from one source. In production no email service is configured yet (ADR-0008), so there a reset can be asked for and its message cannot be sent.

## The registry

Decided in [ADR-0018](adr/0018-registry-and-general-audit-record.md) and built in increments under [ADR-0019](adr/0019-phased-registry-implementation.md); what it protects is in [SECURITY.md](../SECURITY.md).

A fresh database has an empty registry: no migration or code creates a country, language, or institution. An Administrator signed in with a trusted second factor enters the countries and languages at `/registry/entry/`, and institutions are entered there by a Researcher, a Reviewer verified with a trusted second factor, or such an Administrator. Nothing is deleted. A country or language is deactivated, not removed; a name entered by mistake is marked as entered in error, which cannot be undone. Every change writes an audit event in the same transaction. An Administrator signed in with a trusted second factor reads the audit record at `/administration/audit/`. Each new name, and each entry or change of an institution's dates, asks where it was read: the address of the page, its title, and the day ([ADR-0023](adr/0023-registry-citations.md)). A name entered before that has "No source recorded" and a form that adds one.

| Page | Method | What it does |
|---|---|---|
| `/registry/` | GET | Lists countries, languages, and institutions with their names. `REGISTRY_READ`: every role, Reviewer and Administrator only with a trusted second factor. |
| `/registry/entry/` | GET | The forms. The country and language forms are shown only to an Administrator verified with a trusted second factor. An institution's kind, country, parent, successor, and dates are changed in the form of one institution at a time, opened with `?change=<id>` from the link under its name; a value that is not one identifier is answered with 400, and one that names no institution with 404. Every form posts with the same parameter, so a refused submission comes back with the same form open (a fix from the diagnostic of 2026-10-20, finding L4). |
| `/registry/entry/countries/create/`, `/registry/entry/languages/create/` | POST | Create a country or a language (`REGISTRY_REFERENCE_MANAGE`) |
| `/registry/entry/countries/<id>/rename/`, `…/deactivate/`, `…/reactivate/`, and the same under `languages/` | POST | Change the English name, deactivate, or reactivate (`REGISTRY_REFERENCE_MANAGE`) |
| `/registry/entry/institutions/create/` | POST | Create an institution with its first name (`REGISTRY_INSTITUTIONS_MANAGE`) |
| `/registry/entry/institutions/<id>/change/` | POST | Set the kind, country, parent, successor, and validity dates |
| `/registry/entry/institutions/<id>/names/add/` | POST | Add a name |
| `/registry/entry/institution-names/<id>/dates/` | POST | Set a name's validity dates |
| `/registry/entry/institution-names/<id>/mark-entered-in-error/` | POST | Mark a name as entered in error. Needs the ticked confirmation "I have checked that this name was entered by mistake. I understand that the mark cannot be undone."; without it the answer is 400 and nothing changes. Refused for an institution's only unmarked name |

`<id>` is the record's public identifier, a UUID. The services are in `caipo/registry/services.py` and the reads in `caipo/registry/selectors.py`.

## The demonstration environment

`seed_demo` fills a **development** database with the demonstration environment of [ADR-0020](adr/0020-demonstrator-track.md). It refuses to run unless `DEBUG` is on.

```sh
uv run --env-file .env python manage.py migrate
uv run --env-file .env python manage.py seed_demo            # prints a random password once
uv run --env-file .env python manage.py seed_demo --password "<choose one>"
```

It creates two accounts that can sign in without a second factor, `demo.researcher@caipo.test` (Researcher) and `demo.reader@caipo.test` (Reader), the countries and languages it needs, and, through the services and with their audit events, the records of `caipo/demo/catalogue.json`:

- **Demonstration data**: synthetic sources, documents, and policies of two synthetic countries, `XA` (DEMO Northland) and `XB` (DEMO Southland). Every title starts with DEMO. They show every feature, including quoted provision text, and say nothing about any real country.
- **Reference data**: real public documents of Uzbekistan and Turkmenistan, by metadata only, each with its address and access date and a provisional assignment with its reason. No text of them is held.
- **Indicators**: eight World Bank indicators for Turkmenistan and Uzbekistan, 2010 to 2024, read from the committed snapshot in `caipo/demo/data/worldbank/` (CC BY 4.0; every file's SHA-256 is checked against `MANIFEST.json` before it is read, and the application makes no network call), and four synthetic indicators of the two synthetic countries, including two in layer C.
- **Research records**: three analysis runs (two of reference values, one of demonstration values) and three search runs, among them the bounded searches for a formally adopted AI-focused instrument of each study country that were made for the reference records, with their outcomes.

Running it again changes nothing. To start over, delete the development database (see "Deleting the database").

## Authorization

Every page is declared through this layer: the sign-in pages (including the recovery request at `/login/verify/recover/`), sign-out, activation, password reset, and the health endpoints are public, and every other page declares a permission. It is the layer that views and services are written against.

**A view declares the access it requires**, outermost, with `public` or with `requires` and a permission. A view with no declaration answers 403.

```python
from caipo.accounts.selectors import Permission
from caipo.web.access import public, requires


@requires(Permission.WORKSPACE_READ)
def some_workspace_page(request): ...
```

**A service checks for itself**, whatever the view has checked. It is given the authentication context of whoever is acting, which is the account together with the assurance of its sign-in, and never a bare account:

```python
from caipo.accounts import selectors
from caipo.web import sessions

actor = sessions.authentication_context(request)  # in a view; None for an anonymous visitor

selectors.require_permission(actor, selectors.Permission.ROLES_MANAGE)  # raises PermissionDenied
if selectors.can(actor, selectors.Permission.WORKSPACE_READ):
    ...  # yes or no, never raises
```

A view passes `actor` on to the service it calls, as `services.grant_role(actor=actor, ...)` does. An account passed where a context is expected holds no permission. Code never asks whether an account has a second factor or which assurance it has: the policy decides which permissions need which.

Code asks for a permission, never for a role. Roles, permissions, and the table connecting them are in `caipo/accounts/authorization.py`; add a permission there only when a feature needs to tell two accounts apart. Roles change only through `caipo.accounts.services.grant_role` and `revoke_role`, each of which appends a RoleEvent, and accounts are created through `create_user`, disabled through `disable_user`, and enabled through `enable_user`. These refuse an actor changing their own roles and any change that would leave no Administrator.

Reviewer and Administrator roles confer their permissions only at the `MFA_VERIFIED` assurance. In tests, the `user_with_roles` fixture (in `caipo/accounts/tests/fixtures.py`) creates synthetic users with roles. The helpers beside it give the context to act in: `signed_in(user)` for a sign-in with the password alone, and `verified(user)`, which gives the account a real, encrypted, trusted second factor and returns the context the verification service returns for it. `enrolled_device(user, trusted=False)` gives the device an account enrols on its password alone, and `approving_administrator()` the context of an Administrator who can approve a request. `code_at()` computes the code an authenticator would show. For HTTP tests, `caipo/web/tests/helpers.py` puts a test client in either state. Nothing replaces the authorization decision in a test, and the application has no setting, variable, or input that switches the requirement off. Do not add one.

Role events cannot be updated or deleted, by the application or by SQL: a database trigger refuses both. A test that needs a different role history adds events; it does not edit them.

## Tests and checks

The services must be running for the tests.

```sh
uv run --env-file .env pytest     # test suite
uv run ruff check .               # lint
uv run ruff format --check .      # formatting
uv run mypy .                     # type checking
uv run lint-imports               # app layering (docs/ARCHITECTURE.md §2)
```

Tests run under the testing settings whatever `DJANGO_SETTINGS_MODULE` says, against PostgreSQL, in a database named `test_<POSTGRES_DB>` that the run creates and removes. The development database is not touched. Tests for an app live in that app's `tests/` package; tests of the project as a whole live in `tests/`.

## Continuous integration

GitHub Actions runs `.github/workflows/ci.yml` on every push to `main` and every pull request against `main`. What each job checks, and how the workflow is pinned and permissioned, is described in [CONTRIBUTING.md](../CONTRIBUTING.md#continuous-integration). CI checks code only; it deploys nothing.

### Reproducing CI locally

With the services running, these are the commands CI runs, job by job.

Code quality:

```sh
uv lock --check                   # lockfile matches pyproject.toml
uv sync --locked                  # install exactly the lockfile
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run lint-imports
```

Django checks and tests:

```sh
uv run --env-file .env python manage.py check
uv run --env-file .env python manage.py makemigrations --check --dry-run
uv run --env-file .env pytest
```

Dependency audit:

```sh
uv export --locked --no-emit-project --format requirements-txt --output-file /tmp/caipo-requirements.txt
uvx pip-audit==2.10.1 --require-hashes --disable-pip --requirement /tmp/caipo-requirements.txt
```

Secret scan:

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --volume "$PWD:/repo:ro" \
  ghcr.io/gitleaks/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f \
  git /repo --redact=100 --no-banner --verbose
```

Differences from CI to keep in mind:

- CI starts from a fresh checkout with no `.env`. It takes service names and ports from the workflow, generates the two service passwords for each run, and runs the two `manage.py` commands under the testing settings. Locally, `.env` selects the development settings for them.
- The secret scan covers commits only. Run it after committing and before pushing; it does not see uncommitted changes, and it does not read `.env`.
- The pinned versions of `uv`, `pip-audit`, and `gitleaks` are in the workflow file. If you change one there, change it here, and in `.github/workflows/dependency-audit.yml`, which runs the dependency audit every Monday.
