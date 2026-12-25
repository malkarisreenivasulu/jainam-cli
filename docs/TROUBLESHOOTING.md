# Troubleshooting by symptom

[Start here](START_HERE.md) · [Configuration](CONFIGURATION.md) · [Session recovery](SESSIONS.md#when-a-session-is-rejected)

## Installation and command lookup

| What you see | What it means | Next action |
| --- | --- | --- |
| `command not found` | This shell cannot find the installed entry point | Open the project folder, activate `.venv`, run `python -m jainam_cli --version` |
| Python version rejected | The selected Python is older than 3.11 | Install/select Python 3.11+ and create the environment with it |
| `No module named ...` | You are using a different Python or did not install the package | In the activated environment run `python -m pip install .` from the repository |
| PowerShell blocks activation | Script policy prevents the activation script | Use `.venv\Scripts\python.exe -m jainam_cli --demo` directly |
| Git says the clone folder already exists | You already have a checkout or another folder of that name | Open the existing checkout; do not overwrite it |

## Workspace behavior

| What you see | What it means | Next action |
| --- | --- | --- |
| Empty result panel at startup | No action has been selected yet | Choose Profile in demo mode; in broker mode use an action for a configured service |
| No characters appear at the token prompt | Hidden token entry is working | Enter the token without quotes and press Enter |
| A number or q is typed into search | The search input has focus | Press Tab to leave the input, then use workspace/quit keys |
| Demo search is empty | Fixtures do not contain that real symbol | Search DEMO in the offline tour |
| Empty trade book | The response contains no trade rows | This can be valid; do not treat an empty successful list as a network failure |
| Tabs/buttons are clipped | The terminal is too small | Enlarge it to about 120 × 38; use shell commands when a full workspace is impractical |
| Workspace needs a terminal | It was piped or run without an interactive terminal | Use a data command such as --demo --json holdings for scripts |
| Table shows only some rows/fields | Human-facing output is bounded | Read the caption; use --json for complete broker payloads |

## Configuration and rejected sessions

| What you see | What it means | Next action |
| --- | --- | --- |
| Missing credentials after editing .env | The CLI does not load that file automatically | Use `python scripts/session.py` or your own environment/session manager |
| Missing credentials after a helper command succeeded | Prompted values belonged only to the completed helper process | Use the helper again; it does not export into the parent shell |
| doctor is ready but profile is rejected | Variable presence passed; broker access did not | Follow session recovery; do not repeat a rejected password or old code |
| XTS search works but profile fails | Marketdata and Interactive are independent | Supply a valid Interactive token and its matching URL for profile |
| XTS doctor is not ready but a scoped command works | Full doctor expects both services | Configure both or keep using the working single service explicitly |
| Invalid accessToken during external XTS login | That deployment requires its documented authorization flow | Complete the broker's OAuth/session exchange; do not use the callback token as the final session token |
| Invalid auth code during external ProTrade exchange | The saved callback authorization did not establish a new session | Obtain fresh authorization through the broker and use its final userSession |
| HTTP 401/403 | Broker rejected access or permissions | Renew/check the correct service session and entitlement through the broker |
| Session entry needs an interactive terminal | The helper needs missing values but stdin is piped | Use a terminal or provision required environment values before scripting |

For the exact sequence, see [sessions](SESSIONS.md). `doctor` cannot validate an authorization code or renew an account session.

## Network and data

| What you see | What it means | Next action |
| --- | --- | --- |
| Timeout or connection failure | Network, DNS, TLS or broker service problem | Verify the broker-issued hostname/prefix and network; the CLI does not retry automatically |
| Redirect or HTML instead of JSON | Possibly a webpage URL, login redirect or changed endpoint | Confirm the REST service URL and session; redirects are not followed |
| TLS certificate error | TLS trust/hostname validation failed | Use the broker's correct HTTPS endpoint and normal trust/support process |
| HTTP 429 | Rate limit reached | Wait for the broker's window before a manual retry |
| Jainam search asks for a file | No local contract master path is configured | Follow the JSON-array and path setup in configuration |
| Quote/depth unavailable in Jainam CLI | ProTrade feed adapter is not implemented | Use its supported history/account commands; use XTS CLI only with a separate valid XTS session |
| CSV contains a nested JSON cell | Broker data is an envelope rather than a flat array | Use JSON and select the correct broker result array before further conversion |
| Recent received_at with old prices | Retrieval time is not exchange time | Inspect exchange timestamps; freshness remains unverified |

The timeout is 15 seconds. Managed proxies are not read from environment settings. A successful Marketdata request is not evidence that account access, every endpoint or exchange freshness works.

## Local Redis-loader warning

A private launcher may emit `does not support HELLO (RESP3)` when its Redis service uses RESP2. Configure that loader with `protocol=2` and restart it. This warning is separate from a broker session rejection. The standalone projects have no Redis dependency and do not modify your Redis sessions or settings.

## Collect a useful bug report

Include version, OS, Python version, command with secrets removed, expected behavior and sanitized error text. Prefer a reproduction using `--demo`.

```bash
jainam-cli --version
python --version
jainam-cli --demo --json holdings
```

Runtime errors go to stderr; exit codes are [listed in the command reference](COMMANDS.md#exit-codes). Do not attach raw account exports, real session values, `.env` files or unsanitized screenshots. Known-key redaction is not complete anonymization.
