# Jainam CLI

**A keyboard-first workspace and scriptable CLI for Jainam ProTrade Open API v2.**

Read account snapshots, inspect your portfolio and order books, export broker data, and explore a complete offline demo. Built by Sreenivasulu Malkari. Independent community software; not an official broker product.

**Your broker. Your terminal. Your workflow.**

Move between an interactive workspace and scriptable commands, inspect account snapshots, and turn broker responses into structured data for your own tools. **Version 0.1.0** focuses on read-only account access, transparent data provenance and offline exploration. [Explore the product roadmap](docs/RESEARCH.md).

![Actual terminal workspace running synthetic demo data](docs/screenshots/overview.svg)

## Start here

**Follow the [step-by-step first-run guide](docs/START_HERE.md)** for prerequisites, expected results, all six screens, exports and connecting your own session.

For a fresh macOS/Linux setup with Python 3.11+ and Git installed:

```bash
git clone https://github.com/malkarisreenivasulu/jainam-cli.git
cd jainam-cli
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
jainam-cli --demo
```

Already cloned it? Start at the virtual-environment step in your existing folder. [Windows installation and recovery](docs/INSTALL.md) have their own instructions. No GitHub account is required for the public clone.

The offline tour needs no broker credentials. Choose **Profile** to display the first result. Press **1–6** to change workspaces, **Tab** to move focus, **Enter** to activate and **q** to quit. Leave a text input with **Tab** before using workspace keys or **q**.

```bash
jainam-cli --demo --json holdings
jainam-cli --demo --format csv positions
```

## What works

- Six terminal workspaces: Overview, Markets, Portfolio, Orders, Diagnostics and Guide.
- Profile, funds, CNC holdings, positions, order book and trade book queries.
- Local contract-master search and historical candles through Jainam ProTrade.
- JSON envelopes with source, request context, retrieval timestamp and explicit freshness status.
- CSV export with source metadata and spreadsheet formula escaping; readable terminal tables.
- Offline diagnostics, synthetic demo fixtures and local decimal-accurate LIMIT ticket estimates.
- HTTP timeouts, broker error detection, redirect rejection, credential redaction and no automatic retries.

## Connect your broker

Have a current broker-approved session? From this repository, use the private token-entry helper:

```bash
python scripts/session.py -- --json profile
```

The helper hides token entry and keeps it in one process. It does not load `.env`, generate sessions or save credentials. If you have only app keys or a rejected session, follow [session setup and renewal](docs/SESSIONS.md) first. The [configuration guide](docs/CONFIGURATION.md) explains each prompt, service and verification step.

`doctor` checks variable presence; a successful broker read checks access at that moment. Neither establishes exchange freshness. [See the actual validation record](docs/VALIDATION.md).

## Documentation

| I want to… | Read |
| --- | --- |
| Complete the guided first run | [Start here](docs/START_HERE.md) |
| Obtain or renew the correct session | [Sessions](docs/SESSIONS.md) |
| Install on macOS, Linux or Windows | [Installation](docs/INSTALL.md) |
| Connect the correct API and session | [Configuration](docs/CONFIGURATION.md) |
| Understand every screen and key | [Screen walkthrough](docs/SCREENS.md) |
| Find commands, flags and exit codes | [Command reference](docs/COMMANDS.md) |
| Follow a narrated demonstration | [Demo script](docs/DEMO.md) |
| Explore capabilities and planned features | [Product roadmap](docs/RESEARCH.md) |
| Check endpoint mappings and data contracts | [API and architecture](docs/ARCHITECTURE.md) |
| Resolve setup, API or terminal failures | [Troubleshooting](docs/TROUBLESHOOTING.md) |
| Contribute or run tests | [Contributing](CONTRIBUTING.md) |

Companion project: [symphony-xts-cli](https://github.com/malkarisreenivasulu/symphony-xts-cli). Both repositories install independently and have no dependency on KuberaOS or each other.

## Boundaries

This release has no order placement, modification, cancellation or square-off transport. `order-preview` is an estimate, not a broker request, paper fill, margin check or risk approval. SELL may open a short position. No orders were placed during development. Broker connection checks and their limits are recorded in the validation guide. Read [security guidance](SECURITY.md) before sharing account output.

MIT licensed. Built for developers and traders who want direct, scriptable access to their broker data.
