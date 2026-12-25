# Your first ten minutes with Jainam CLI

[Install](INSTALL.md) · [Connect a broker](CONFIGURATION.md) · [Get help](TROUBLESHOOTING.md)

Follow this page in order. Each step tells you what to run, what to expect and where to go if the result is different. Keep the same activated terminal open until you finish.

## 1. Confirm you have the correct project

This project is for Jainam ProTrade Open API v2. An XTS token belongs in the separate Symphony XTS CLI, not here.

If you have not installed it, complete [steps 1–3 of installation](INSTALL.md) first.

```bash
jainam-cli --version
jainam-cli --help
```

**Expected:** version `0.1.0` and a list of commands whose usage starts with `jainam-cli`. If the command is missing, reactivate `.venv` or use `python -m jainam_cli --help`.

## 2. Get your first successful result

```bash
jainam-cli --demo --json holdings
```

**Expected:** a JSON object containing:

```json
{"source": "demo", "freshness": "synthetic", "data": [{"symbol": "DEMO-EQUITY", "quantity": 10, "average_price": 100, "last_price": 105}]}
```

The actual response also contains schema version, project, operation, request, retrieval time and warnings. The values above are synthetic teaching data. No broker is contacted.

## 3. Open the workspace

```bash
jainam-cli --demo
```

**Expected:** the title identifies Jainam CLI; the status band says **DEMO / SYNTHETIC DATA**. An initially empty result panel is normal. Nothing is fetched until you choose an action.

1. In **Overview**, choose **Profile**. You should see `Demo Trader`.
2. Choose **Funds**. This replaces the profile result with synthetic balances.
3. Press **2** for **Markets**. Type `DEMO`, then use **Tab** to focus **Search** and press **Enter**.
4. Once the search field has lost focus, press **3**, then activate **Holdings**. You should see `DEMO-EQUITY`.
5. Press **4** and activate **Order book**. The sample order is cancelled. **Trade book** is an empty list; that is a valid result.
6. Press **5**, then **Check local configuration**. Missing credentials are expected in this offline exercise.
7. Press **6** for the in-app guide.
8. Press **q** to return to your shell. If you are still typing in an input field, press **Tab** to leave it first.

**If something differs:** see the matching [screen explanation](SCREENS.md) or [troubleshooting entry](TROUBLESHOOTING.md). Tables show snapshots; buttons refresh them manually.

## 4. Save a small export

Back at the shell:

```bash
jainam-cli --demo --format csv positions > demo-positions.csv
```

**Expected:** `demo-positions.csv` appears in your terminal's current directory. It contains a header, source metadata and the synthetic position. Open it in a text editor or spreadsheet. This overwrites a file of the same name; choose another name if you want to keep an earlier export.

JSON is the format to use for complete nested broker responses. Human-facing tables can limit rows/columns; a caption identifies the limit. CSV keeps nested objects as JSON strings inside cells.

## 5. Understand the local ticket estimate

```bash
jainam-cli order-preview --instrument DEMO-EQUITY --quantity 10 --price 105.25
```

**Expected:** `submitted: False` and gross value `1052.50`. Add `--json` before `order-preview` if you want JSON booleans instead of a human-readable table. This command makes no broker request and does not create an order or paper fill.

## 6. Decide what you want to connect

| I have… | Next step |
| --- | --- |
| No broker credentials yet | You can continue the offline walkthrough and exports |
| App key / API secret only | Read [how sessions are obtained](SESSIONS.md); these are not CLI session tokens |
| An existing ProTrade session | Follow the session helper below |
| A rejected or expired session | Follow [session recovery](SESSIONS.md#when-a-session-is-rejected) before retrying |

## 7. Enter an existing session privately

Run from the cloned project folder with `.venv` activated:

```bash
python scripts/session.py -- --json profile
```

Enter your ProTrade user ID, then its current userSession at the hidden prompt. No characters appear while entering the token; that is intentional.

**Expected on success:** JSON with `source: broker`. The profile response is nested under data. Account details may be personal; do not share the raw response.

**If rejected:** stop and renew through the broker-approved session flow. The helper imports an existing session; it does not create, refresh or cache one. Editing `.env.example` does not configure the CLI.

## 8. Open a connected workspace

```bash
python scripts/session.py
```

This asks for the existing ProTrade user ID/session unless already set in the environment. It opens the read-only workspace.

Choose an action to fetch a result. The header says **BROKER · READ ONLY**, not demo. Empty books are possible; a successful read does not establish current exchange freshness.

## 9. Know what will happen next time

The session helper keeps credentials in its own process only. After it exits, they are not added to your parent terminal. Run the helper again for another command, or supply environment variables through your own approved session manager. The helper never stores your password and never generates a session automatically.

`doctor` reports variable presence. `source: broker` reports the source of a successful response. `freshness: unverified` means exchange timestamps have not been validated. These are three different checks.

## 10. Continue by task

- [Configure a single service or account](CONFIGURATION.md)
- [Obtain/renew sessions and distinguish token types](SESSIONS.md)
- [Find a command and its exact flags](COMMANDS.md)
- [Understand each screen and key](SCREENS.md)
- [Resolve a specific error](TROUBLESHOOTING.md)
- [See exactly what was verified](VALIDATION.md)
