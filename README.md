# Jainam CLI

**A keyboard-first workspace and scriptable CLI for Jainam ProTrade Open API v2.**

Read account snapshots, inspect your portfolio and order books, export broker data, and explore a complete offline demo. Built by Sreenivasulu Malkari. Independent community software; not an official broker product.

**Version 0.1.0 · initial read-only release.** This is a working foundation inspired by Kite CLI, not feature parity or a claim of superiority. Streaming, charts, option chains and live execution remain unimplemented. [See the feature comparison](docs/RESEARCH.md).

![Actual terminal workspace running synthetic demo data](docs/screenshots/overview.svg)

## Try it in two minutes

Python 3.11 or newer is required. From this repository:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
jainam-cli --demo
```

On Windows, use `py -3 -m venv .venv` and `.venv\Scripts\Activate.ps1` in place of the first two commands. [Full installation guide](docs/INSTALL.md).

```bash
jainam-cli --demo --json holdings
jainam-cli --demo --format csv positions
jainam-cli --demo search DEMO
jainam-cli order-preview --instrument DEMO-EQUITY --quantity 10 --price 105.25
```

Use number keys **1–6** to switch workspaces, **Tab** to move focus, **Enter** to activate and **q** to quit. When editing a search field, number keys enter text; click a workspace tab or leave the field before using shortcuts.

## What works

- Six terminal workspaces: Overview, Markets, Portfolio, Orders, Diagnostics and Guide.
- Profile, funds, CNC holdings, positions, order book and trade book queries.
- Local contract-master search and historical candles through Jainam ProTrade.
- JSON envelopes with source, request context, retrieval timestamp and explicit freshness status.
- CSV export with source metadata and spreadsheet formula escaping; readable terminal tables.
- Offline diagnostics, synthetic demo fixtures and local decimal-accurate LIMIT ticket estimates.
- HTTP timeouts, broker error detection, redirect rejection, credential redaction and no automatic retries.

## Connect your broker

The CLI consumes an existing broker-approved session; it does not collect your password, create a session, read KuberaOS secrets or start cron jobs. Set the variables described in [configuration](docs/CONFIGURATION.md), then:

```bash
jainam-cli doctor
jainam-cli --json profile
```

`doctor` checks local configuration presence only. A successful profile request checks that account endpoint at that moment. Neither proves market-data entitlement or exchange data freshness. JSON retains broker payload shapes inside `data`; demo fixtures are simplified teaching examples.

## Documentation

| I want to… | Read |
| --- | --- |
| Install on macOS, Linux or Windows | [Installation](docs/INSTALL.md) |
| Connect the correct API and session | [Configuration](docs/CONFIGURATION.md) |
| Understand every screen and key | [Screen walkthrough](docs/SCREENS.md) |
| Find commands, flags and exit codes | [Command reference](docs/COMMANDS.md) |
| Follow a narrated demonstration | [Demo script](docs/DEMO.md) |
| Understand the Kite comparison and remaining work | [Research and roadmap](docs/RESEARCH.md) |
| Check endpoint mappings and data contracts | [API and architecture](docs/ARCHITECTURE.md) |
| Resolve setup, API or terminal failures | [Troubleshooting](docs/TROUBLESHOOTING.md) |
| Contribute or run tests | [Contributing](CONTRIBUTING.md) |

Companion project: [symphony-xts-cli](https://github.com/malkarisreenivasulu/symphony-xts-cli). Both repositories install independently and have no dependency on KuberaOS or each other.

## Boundaries

This release has no order placement, modification, cancellation or square-off transport. `order-preview` is an estimate, not a broker request, paper fill, margin check or risk approval. SELL may open a short position. No user session or order was activated during development. Read [security guidance](SECURITY.md) before sharing account output.

MIT licensed. The project is independently implemented; no Kite source or screenshots are bundled.
