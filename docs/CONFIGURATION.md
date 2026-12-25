# Connect Jainam CLI

[Start here](START_HERE.md) · [Session types and renewal](SESSIONS.md) · [Troubleshooting](TROUBLESHOOTING.md)

## 1. Bring the right session

Use a Jainam ProTrade Open API v2 userSession belonging to your user ID. An XTS token is a different credential and will not configure ProTrade. Account holdings currently uses the CNC endpoint; product selection is not exposed.

If you have only app credentials, begin with [sessions](SESSIONS.md). This release consumes current sessions; the public CLI and helper do not log in, refresh, revoke or persist them.

## 2. Choose the simple session-entry helper

From the repository folder, activate `.venv`, then run:

```bash
python scripts/session.py -- --json profile
```

The helper prompts for missing values and hides the token while you type. Supply values exactly as issued by the broker; do not add Python quotes around them. Existing environment values are reused.

**Success:** JSON contains `source: broker`. **Failure:** the error goes to stderr, and the process returns a nonzero exit code. Stop at a rejected session and follow [recovery](SESSIONS.md#when-a-session-is-rejected).

To inspect the helper itself:

```bash
python scripts/session.py --help
```

### Run a different command in the same pattern

```bash
python scripts/session.py -- --json holdings
python scripts/session.py -- --format csv positions
```

The first `--` separates helper options from CLI arguments. CLI global flags (`--json`, `--format`, `--demo`) go before the CLI subcommand. Token prompts apply to this one process; the next shell command does not inherit them. Use the helper with each command, or open its workspace and stay in that process.

### Open the workspace

```bash
python scripts/session.py
```

Choose Profile first to verify access, then Funds, Holdings, Positions or the read-only books. Search needs the separate contract file described below.

### Windows without activation

Use `.venv\Scripts\python.exe scripts/session.py` with the same arguments. Tokens are hidden by the helper on Windows as well.

## 3. Environment variable reference

The application reads environment variables only. **Neither the CLI nor scripts/session.py automatically loads `.env` or `.env.example`.** The example file documents names; copying or editing it does not activate a session.

```dotenv
# Broker sessions are provisioned outside this CLI. Never commit a real session.
JAINAM_USER_ID=
JAINAM_USER_SESSION=
# Optional override; default is the official ProTrade host.
JAINAM_BASE_URL=https://protrade.jainam.in
# Optional: path to a downloaded broker contract master, as a JSON array of objects.
JAINAM_CONTRACTS_FILE=
```

Use your own session manager to provision secrets for unattended read-only commands. Do not paste tokens directly into commands saved in shell history.

The normal ProTrade base URL is built in. Set JAINAM_BASE_URL only for a different broker-confirmed HTTPS endpoint. Both a plain userSession and a Bearer-prefixed userSession are accepted.

## 4. Verify configuration versus access

```bash
jainam-cli doctor
```

This checks the **parent terminal's** variable presence without contacting the broker. If you entered tokens only through the helper, a later direct `doctor` can still report them missing; that is expected.

```bash
python scripts/session.py -- doctor
```

This checks presence within the helper process. Even a successful doctor result says `network_checked: false` and `session_validity: not_checked`. A read such as profile or search is the access check.

A correctly configured user ID and session can still be rejected by the broker. Presence is not expiry validation, entitlement validation or a successful login.

## 5. Local contract-master search

1. Obtain the current NSE/NFO/etc. contract master through your broker-approved tooling. The CLI does not download it automatically.
2. Save it locally as a UTF-8 **JSON array of objects**. If your broker tool returns an envelope, extract its record array first; do not invent instrument IDs or hand-edit a current master into an example.
3. Set the **non-secret file path** in your shell:

macOS/Linux:

```bash
export JAINAM_CONTRACTS_FILE="/absolute/path/to/contracts.json"
```

Windows PowerShell:

```powershell
$env:JAINAM_CONTRACTS_FILE = "C:\path\to\contracts.json"
```

Replace the sample path with the real path on your machine. Then run:

```bash
jainam-cli --json search RELIANCE
```

Search needs the local file but no account token. It searches text across object values, ignores case and returns at most 50 matches. The file limit is 25 MB. Contract freshness remains unverified. A new or empty search is not proof that a symbol is unavailable; inspect your master and exchange selection first.

## 6. Connection behavior

HTTPS certificate verification stays enabled. Redirects are rejected, and no automatic HTTP retries are made. The request timeout is 15 seconds. Environment proxy settings are ignored; a managed proxy network may need broker/network support rather than a session change.

No network request runs on standalone workspace startup, doctor, capabilities, demo or order-preview. Explicitly selecting a broker action makes a request. Private machine launchers can behave differently; they are not a dependency of these standalone projects.
