# ADR-0027: Registration and sign-in with Google, for Readers

- Status: Accepted
- Date: 2026-11-30; accepted by the project owner on 2026-11-30
- Changes parts of: ADR-0007, 0012, 0013, 0016 and 0021 (see "What it changes")

## Context

On 2026-11-29 and 2026-11-30 the project owner asked for registration and sign-in with Google and Apple. [ADR-0007](0007-authentication.md) had considered an external identity provider and not chosen one, because it was an extra dependency for a small user base. The owner was shown the costs and chose, on 2026-11-30:
- **Google only.** Apple lists "Sign in with Apple" only for members of its paid programme (99 USD a year), and the project's budget is zero.
- **On the owner's computer first.** It stays off on the public instance, so [ADR-0024](0024-public-demonstration-instance.md) does not change.

What the official pages say (read on 2026-11-30; see Sources):
- **Identity.** Google says to identify a person by the `sub` claim and never by the email address, which can change.
- **Email.** Google is authoritative for an address only if it ends in `@gmail.com`, or if `email_verified` is true and `hd` is present (Google Workspace). For any other address, `email_verified` can be true although the address has changed hands since.
- **Checking the token.** Google strongly recommends a library over code of one's own.
- **Addresses.** Outside the local machine, the address Google sends people back to must use HTTPS. On the local machine, `http` is allowed for testing.

What CAIPO does today (read in the code):
- A password reset works for every active account ([ADR-0016](0016-password-reset.md) point 4).
- Enrolling a second factor needs the account's password ([ADR-0014](0014-totp-mfa-and-authentication-assurance.md) point 20).
- Sign-in takes credentials only by POST ([ADR-0013](0013-authentication-core-and-first-administrator-bootstrap.md) point 3).

## Decision

### Who may use it

1. **Readers only.** An account made with Google gets the Reader role, as a registration does ([ADR-0021](0021-registration-for-the-reader-role.md) point 3). It can be given no other role. The role service refuses any other role to an account that has a Google identity, and refuses to add a Google identity to an account that holds one. Both checks run under the lock that serializes account changes. Researchers, Reviewers and Administrators keep signing in with email address and password, and with a second factor where one is required.
2. **An account has one way in.** An account made with Google has an unusable password. Password sign-in fails for it as for a wrong password, and no password can be set: a reset request gives the same public answer as always and sends nothing. It cannot enrol a second factor, which needs a password, and the pages do not offer it.
3. **An existing account is never linked, changed or taken over.** If the address belongs to any account, whatever its status, and that account does not have this Google identity, the sign-in is refused and nothing is created or changed. This version links no account, even for its signed-in owner. The shared demonstration account is refused like any other.
4. **Only addresses for which Google is authoritative.** A new account needs `email_verified` to be true, and either an address ending in `@gmail.com` or a non-empty `hd` claim. Otherwise the sign-in is refused, and the person can register with their email address.

### How a person is recognised

5. **By Google's `sub`, never by email.** A new model, `ExternalIdentity`, holds the account, the provider (`google`), the subject and the time. The database keeps the pair of provider and subject unique, and the pair of account and provider. A later sign-in looks up the subject alone. If the address changes at Google, the one held here does not change.
6. **What is stored.** Only the subject and, for a new account, its email address. No token from Google is stored or logged, and neither are a name, a picture or a language. The scopes are exactly `openid email`, and no refresh token is requested.

### The flow

7. **The authorization code flow on the server,** with PKCE (S256), a random `state` and a random `nonce`. CAIPO's pages load no script from Google.
8. **It starts with a POST that carries a CSRF token.** Until Google's answer has been checked, nothing is written to the database except the record of a refusal (point 15). The `state`, the `nonce`, the PKCE verifier and the local destination are kept in a signed cookie. It lasts ten minutes, is `HttpOnly`, `SameSite=Lax` and limited to the flow's path, and is `Secure` outside development. Every return from Google removes it.
9. **The return is a GET, with a one-time code in its address.** This is the one exception to ADR-0013 point 3. The code is useless without the client secret and the PKCE verifier. The view compares `state` in constant time before any call to Google, and always ends in a redirect to an address without the code. The application never logs the query string, and the pages keep the `same-origin` referrer policy. The address Google returns to is built from `PUBLIC_BASE_URL`, never from the request's `Host`. The destination is followed only if it is a path on this site.
10. **The token is checked in full before anything is decided:**
    - the signature, with RS256 as the only algorithm accepted, against a key from Google's published keys;
    - `iss` is `https://accounts.google.com` or `accounts.google.com`;
    - `aud` is exactly the client identifier, and so is `azp` if it is present;
    - `exp` and `iat`, with at most 60 seconds of difference between clocks;
    - `nonce`, compared in constant time;
    - `sub` is present and at most 255 ASCII characters.

    Anything unexpected is refused.
11. **PyJWT checks the signature and the standard claims.** It is a new dependency, for verification only. Its own client for fetching keys is not used. `cryptography`, which it needs for RS256, is already a dependency. Its licence and maintenance are checked again in the pull request that adds it. If they are not acceptable, the work stops and the owner is asked.
12. **The calls to Google.** One module of `accounts` makes them, and only to two fixed `https` addresses: the token endpoint and the published keys. They are in a versioned file, not read from the environment or from Google's answers. Redirects are not followed. Each call has a timeout and a limit on the size of the answer. Keys are kept in memory for a limited time. An unknown key identifier causes at most one new fetch in a set interval. No call is made inside a database transaction. This is the ADR that CLAUDE.md requires for an outbound call. Tests use a fake and never reach a network.
13. **The result is an ordinary sign-in.** One service applies the throttle, decides and records. The session key is replaced, and the session lasts as long as any other. An account that is not active is refused. If such an account ever had an active second factor, its code would still be required.

### Limits, records and messages

14. **Throttling.**
    - Before any call to Google, a return is refused if its source has reached the limit of ADR-0013 (20 refusals in 15 minutes). Refusals with Google and with a password count together.
    - New accounts count towards the registration limit of ADR-0021 point 9. That limit and the creation of an account are decided under the same lock, so two returns for the same person create one account at most.
    - A failure on Google's side (no answer, or a server error) is logged, and is not counted as a refusal. Calls that fail this way have a limit of their own for each source.
15. **Records.** New append-only event types record a sign-in and a refusal with Google, and an account made with Google. A refusal names no account. The Reader grant has no actor, as for a registration, and the database still allows at most one such grant for each account. The throttle's keys stay keyed hashes. Logs hold no address, subject, code or token.
16. **One message for every refusal:** this Google account cannot be used here, and someone who has an account can sign in with their email address and password. It does not say whether the address has an account. Someone who controls the Google account could still learn it for their own address. That is accepted.
17. **What people are told.** Beside the button: Google learns that they are signing in to CAIPO, and CAIPO stores their email address and Google's identifier for their account.

### Where it is on

18. **Off by default, and off on the public instance.** The switch is in the settings, not in the environment. Production and the instance settings set it to false, and a test enforces that. While it is off, the pages show no button and its addresses answer 404. In development it is on only if both `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set.
19. **The owner holds the secret.** The owner creates the client in Google Cloud and puts its two values in their own `.env`. The agent never reads that file or sees the secret. `.env.example` names the variables without values. For development, the return address registered with Google is `http://127.0.0.1:8000/login/google/callback/`.

### Not decided here

20. **The public instance.** Turning it on there needs a new ADR that amends ADR-0024. ADR-0024 allows no visitor's personal data and no registration there. Before that ADR, these are needed:
    - a privacy notice;
    - a retention period, and a working way to delete an account and its Google identity;
    - a limit that keeps new accounts from using up the assistants' shared quota;
    - a check of Google's conditions for a public application, including its verification rules, which were not settled here;
    - a decision on the shared account.
21. **Apple.** It needs the owner's agreement to the fee and an ADR of its own. There is no Apple button until then.
22. **Linking Google to an existing account, and any role above Reader.** Each needs a new decision.

## What it changes

| ADR | Change |
|---|---|
| 0007 | An external identity provider is allowed within this ADR. Rule 7's authentication by password gains this one other way in. |
| 0012 | Adds a refusal: no role but Reader for an account with a Google identity. |
| 0013 | Point 1 (email address and password, no external authentication library) and point 3 (POST only) gain the exceptions above. The rest stands, including its limits, which now also count refusals with Google. |
| 0014 | Does not change. An account with a Google identity cannot enrol, because it has no password. |
| 0016 | Point 4: an account with a Google identity cannot have its password reset. Its public answer does not change. |
| 0021 | Its registration with an email address does not change. Beside it, Google's statement about the address takes the place of the verification message, and the account is active at once. Reader grants with no actor (point 5) and the registration limit (point 9) also cover these accounts. |

The pull request that records the acceptance marks these points in the ADRs and does not edit their decisions. SECURITY.md, ARCHITECTURE.md and DATA_MODEL.md are updated with the code.

## How it will be enforced

- **In the database:** the unique pairs of point 5, a check on the provider's name, checks on the new event types, and the existing single registration grant. The migration is reversible as long as no row depends on it.
- **In the services:** points 1 to 4, and 13 to 15.
- **By negative tests, each for its own reason:**
  - a missing, wrong, expired, altered or reused cookie or `state`;
  - a wrong `nonce`, issuer, audience, `azp`, signature or key, the `none` and HS256 algorithms, and an expired or not-yet-valid token;
  - a missing `sub`; an unverified address; an address that is neither Gmail nor Workspace;
  - an address that belongs to an active, disabled or waiting account, an Administrator, or the shared account, with nothing changed in each case;
  - the same person at the same time, twice; a disabled account; a changed address;
  - a role above Reader; a password sign-in, a password reset and a second factor for such an account;
  - each limit; an answer that is too large, slow, redirected or malformed;
  - a destination on another site, a forged `Host`, and a start without a CSRF token;
  - 404 for its addresses when it is off, and off in the instance settings;
  - no code, token, address or subject in the logs.
- **By a security review** of the whole change before the pull request is marked ready, and by one sign-in the owner makes on their own computer.

## Alternatives considered

- **Recognising people by email address, or linking automatically by it.** Whoever controls a Google account with that address could enter the existing account. If that were the Administrator's, it would bypass its password.
- **Accepting every address with `email_verified`.** Google says that such an address can have changed hands. Its former owner could hold an account in the new owner's name.
- **Linking for a signed-in owner who gives their password again.** Safe if done carefully, but it gives an account two ways in. That changes password reset, second factors and recovery. It can be a later decision.
- **Google's button and script on the page.** Every visitor of the sign-in page would contact Google, also those who do not use it. No page loads anything from another site today.
- **`django-allauth` or a similar package.** It is well known, but brings its own models, pages, linking and sessions beside CAIPO's services, throttles and append-only records. Much of it would have to be switched off and kept off.
- **No signature check, because the token comes directly from Google over HTTPS.** Google's page describes that as trustworthy. The full check costs little, and does not rest on that connection alone.
- **Token checks written here, without PyJWT.** One dependency fewer, but Google advises against it, and a mistake there would be a way around sign-in.
- **Google and Apple together.** Apple has a yearly fee, against the zero budget.
- **Waiting until after 2027-01-14.** This was Claude Code's earlier recommendation. The owner chose to begin on their own computer, where it does not affect the public instance.

## Consequences

- A Reader can register and sign in without a new password and without waiting for a message.
- Signing in this way depends on Google. If Google is down, or closes someone's account, that person cannot enter their CAIPO account. It is a Reader's account and holds no privileges, but **nothing recovers it in this version**.
- **The owner's own Administrator account cannot use Google,** even with the same address. To try it, the owner needs a Google account whose address has no CAIPO account.
- People whose Google account uses another kind of address must register with their email address.
- The web process makes its first outbound calls that are not to an AI provider.
- There is one new dependency, one new secret in development, and more sign-in code to keep secure.
- CAIPO stores Google's identifier beside an address. It is personal data. Retention and deletion stay open, so it stays off the public instance (point 20).

## Revisit when

- the owner wants it on the public instance or the research platform, or wants Apple;
- someone needs to link an existing account, or to recover one made with Google;
- Google changes its rules for `sub`, for authoritative addresses, or for checking tokens;
- PyJWT is no longer maintained.

## Sources

- Google, [OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect): `sub`, `nonce`, `state`, and tokens received directly from Google.
- Google, [Verify the Google ID token on your server side](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token): authoritative addresses, and the advice to use a library.
- Google, [Using OAuth 2.0 for Web Server Applications](https://developers.google.com/identity/protocols/oauth2/web-server): redirect addresses. Some of its rules were read in an extracted summary and are checked again before the code is written.
- Apple, [Supported capabilities (iOS)](https://developer.apple.com/help/account/reference/supported-capabilities-ios/): the table marks "Sign in with Apple" only for the Apple Developer Program. Apple, [Become a member](https://developer.apple.com/programs/enroll/): the yearly fee, as given in a search result.
