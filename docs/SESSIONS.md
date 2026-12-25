# Broker sessions: obtain, enter and renew

[First-run guide](START_HERE.md) · [Configuration](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md)

## First, distinguish setup from sign-in

Installing the package makes its commands available. Activating `.venv` selects Python. Creating a broker API application gives you app credentials. None of these steps, by itself, gives this CLI a currently valid account session.

**This release imports sessions; it does not generate or renew them.** `scripts/session.py` is a private entry helper for a session you already obtained. It does not ask for your broker password, open a login browser, exchange an authorization code or create a callback server. If you only have app keys, complete your broker's approved session flow before using the helper.

## 1. Obtain ProTrade app access

Open [Jainam Developers](https://protrade.jainam.in/developers), create/approve your application using the broker's instructions, and register the callback URL your session manager uses. Keep its appCode and apiSecret private. These are application credentials, not the `userSession` consumed by this CLI.

Use Jainam's [ProTrade Open API v2 documentation](https://protrade.jainam.in/open-apidocs/v2/) for the current SSO procedure. Some documentation links currently open the general trading site; if the expected API page is unavailable, request the current v2 instructions from Jainam support rather than treating a webpage as a REST endpoint.

## 2. Complete the broker SSO flow

```mermaid
flowchart LR
    A[Authorize your registered app in the broker browser] --> B[Callback: authCode and userId]
    B --> C[Approved SDK/session manager exchange]
    D[Your app apiSecret] --> C
    C --> E[Final userSession]
    E --> F[Private CLI token-entry helper]
```

The broker redirects the authorized user to the registered callback with `authCode` and `userId`. Your approved SDK/session manager exchanges that code through `/omt/auth/sso/vendor/getUserDetails`, using the documented checksum derived from user ID, authorization code and API secret. The result supplies the final `userSession`.

The [Jainam Python SDK](https://github.com/malkarisreenivasulu/jainam-api-python) is a separate project documenting this exchange. It is not installed automatically by this CLI. This guide does not promise that a saved authorization code can be reused or that an SDK can complete an unavailable password/OTP step for you.

**What you need before continuing:** the exact ProTrade user ID and its current final `userSession`. An XTS token, app secret, callback URL or authCode is not a replacement for that session.

## 3. Enter the final session privately

Run from the installed repository:

```bash
python scripts/session.py -- --json profile
```

1. At **Jainam ProTrade user ID**, enter the account associated with the session.
2. At **Current ProTrade userSession (hidden)**, enter the final session without adding quotes. Nothing appears while you type.
3. Press Enter and wait for the result.

**Success:** JSON contains `source: broker`; profile information is under `data`. Avoid sharing that account response.

To stay in the workspace for several reads:

```bash
python scripts/session.py
```

Choose Profile, then Funds or Portfolio as required. Contract search is separate and needs the local master explained in [configuration](CONFIGURATION.md).

## When a session is rejected

1. **Stop the failing account requests.** A successful installation or local `doctor` check does not establish broker access.
2. **Check API and account identity.** Use the matching product, service URL and final token. Do not swap tokens between API families or accounts.
3. **Renew through the approved broker sign-in flow.** If the browser rejects your password, use the broker's normal recovery/support route. Do not repeatedly submit a known-rejected password. If an OTP or other factor is requested, complete it on the broker page.
4. **Obtain the final session again.** If an authCode/accessToken is rejected, a fresh broker authorization may be required. An old value in a local file or Redis does not establish current validity.
5. **Re-enter the new final token through the helper.** It reuses existing environment variables, so replace any stale value in your own session manager before retrying.
6. **Verify one read first.** Use profile for account access or search for XTS Marketdata. Then proceed to further reads.

The CLI cannot unlock an account, reset a password, issue an OTP, override broker entitlements or prove a token's expiry from its mere presence. No failed broker request is replaced with demo data.

## After the helper exits

Tokens entered at the helper prompt exist only in that process. They do not appear in the parent terminal and are not saved for tomorrow. Run the helper again for another command, or provision environment variables through your own approved session manager. Activating `.venv` again does not restore a token.

Do not place passwords, session values, authorization codes or callback URLs in issues, screenshots, shell-history commands or public repositories. A personal session store or one machine's local launcher is not a dependency of these public projects.
