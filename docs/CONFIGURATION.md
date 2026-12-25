# Broker configuration

## Choose the right API

This project speaks Jainam ProTrade Open API v2. It does not send a ProTrade userSession to Jainam XTS. For XTS use the separate symphony-xts-cli project and its XTS token configuration. Holdings currently reads the CNC endpoint; MTF/MIS selection is not exposed.

## Required and optional variables

`.env.example` documents names with empty credentials. The CLI reads environment variables only and **does not automatically load `.env` files**. This avoids accidentally importing existing KuberaOS or cron credentials. Do not paste real values into commands that are saved in shell history.

```dotenv
# Broker sessions are provisioned outside this CLI. Never commit a real session.
JAINAM_USER_ID=
JAINAM_USER_SESSION=
# Optional override; default is the official ProTrade host.
JAINAM_BASE_URL=https://protrade.jainam.in
# Optional: path to a downloaded broker contract master, as a JSON array of objects.
JAINAM_CONTRACTS_FILE=
```

To enter an existing session without echoing it, run this small launcher from an installed environment:

```python
import getpass
import os
from jainam_cli.cli import main

os.environ["JAINAM_USER_ID"] = input("User ID: ").strip()
os.environ["JAINAM_USER_SESSION"] = getpass.getpass("Existing user session: ")
raise SystemExit(main([]))
```

The values exist only in that process and its children. For scripted shell usage, provision environment variables through your own local session manager. Never share a real session in an issue or screenshot.

## Session provisioning

Register your application at https://protrade.jainam.in/developers and configure its callback. Authorize the app using the documented browser flow; the callback supplies authCode and userId. Complete the broker-documented exchange for userSession using your existing SDK/session manager, then provide JAINAM_USER_ID and JAINAM_USER_SESSION here. This CLI does not run the exchange, handle callback servers or persist tokens. Both plain and Bearer-prefixed sessions are accepted.

## Verify in order

1. Run `jainam-cli --demo doctor` to verify installation without a broker.
2. Set the environment variables for your own approved account.
3. Run `jainam-cli doctor`. It checks presence, not validity, expiry, URL reachability or permissions.
4. Run `jainam-cli --json profile` to test a single read-only account endpoint.
5. Use holdings and positions. Supply a local contract file for search and the verified exchange/token pair for history.

Only commands that need a specific service require its variables; for example, XTS account reads can work without a marketdata token even if the full doctor check is incomplete.

## Local contract search

Download the JSON contract master through your existing broker tooling. Set JAINAM_CONTRACTS_FILE to a JSON array of objects; nested API envelopes must first be converted to the documented array. Search matches text across object values, case-insensitively, returning at most 50 results. The file limit is 25 MB. The CLI never assumes a symbol identifies a unique tradable contract. Local masters may be stale and must be refreshed by you.

## Transport behavior

HTTPS certificate verification remains enabled. URLs with embedded credentials or fragments are rejected. Redirects are not followed. Requests have a 15-second timeout and are not automatically retried. Environment proxy settings are ignored to avoid unintentionally routing broker tokens through a proxy; enterprise proxy support is not implemented. No network request runs on TUI startup, doctor, capabilities, demo or order-preview.
