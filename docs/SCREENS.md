# Screen-by-screen walkthrough

[First-run walkthrough](START_HERE.md) · [Connect a session](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md)

The six-screen walkthrough below uses synthetic fixtures. Broker-backed captures are documented separately under connection validation. Run `jainam-cli --demo` to reproduce the experience.

## Keyboard and layout

The header identifies the project and mode. The status band remains visible on every screen: **DEMO / SYNTHETIC DATA** or **READ ONLY / SNAPSHOTS / FRESHNESS UNVERIFIED**. Tabs group related tasks. The footer lists shortcuts.

| Key | Action |
| --- | --- |
| 1–6 | Select Overview, Markets, Portfolio, Orders, Diagnostics or Guide |
| Tab / Shift+Tab | Move between tabs, inputs and buttons |
| Enter / Space | Activate the focused button |
| q | Exit the workspace |
| Mouse click | Select a tab or button; focus an input |

While typing in an input, number keys and q enter text. Press Tab to leave the input before using workspace/quit shortcuts, or click a workspace tab. Resize your terminal if labels are clipped. This version has fixed panels, not draggable or maximizable panes.

## 1 · Overview

![Overview showing synthetic profile output](screenshots/overview.svg)

**Purpose:** verify account context before exploring data. **Profile** fetches the profile snapshot; **Funds** fetches available account balances. No API request runs until you choose an action. The lower panel shows the most recent result for this screen; it does not aggregate or stream continuously. Demo balances are invented.

## 2 · Markets

![Markets search](screenshots/markets.svg)

**Purpose:** resolve instruments before using market-data commands. Type a search term and activate **Search**. The project searches your local contract JSON. Matching text is not proof of a valid contract; verify expiry, exchange, lot size and identifier with the current broker master. In demo mode search `DEMO` to see the synthetic teaching instrument.

Quote/depth/history operations are shell commands in this release. This screen has no candlestick chart, option chain or streaming price board.

## 3 · Portfolio

![Portfolio showing synthetic holdings](screenshots/portfolio.svg)

**Purpose:** inspect **Holdings** or **Positions**. These are independent broker snapshots, not reconciled performance analytics. Preserve the broker’s definitions of average price, settled quantity and P&L. Do not add day and net positions together without understanding the source fields. Last price may be stale.

## 4 · Orders

![Order book](screenshots/orders.svg)

**Purpose:** read the **Order book** and **Trade book**. The CLI does not place, modify or cancel anything. A record in the order book is not necessarily a fill; use broker order status and trade records to reconcile manually. The synthetic demo order is cancelled, and the demo trade book is empty intentionally.

For a local arithmetic ticket estimate, use `order-preview` from the shell. It has no submit button or broker request.

## 5 · Diagnostics

![Configuration diagnostics](screenshots/diagnostics.svg)

**Purpose:** check variable presence with **Check local configuration**. The screen displays names and booleans, never variable values. `network_checked: false` and `session_validity: not_checked` are intentional. Missing environment values in demo mode are expected.

## 6 · Guide

![In-app guide](screenshots/guide.svg)

**Purpose:** keep the key workflow, export patterns and limitations available without leaving the terminal. The complete task guides live in this repository. Use shell `--help` for the authoritative argument syntax.

## Reading results

- `source: demo` means synthetic teaching data, including the supplied fixture dates.
- `source: broker` means a response was retrieved, not that exchange timestamps were verified.
- `received_at` is a UTC retrieval timestamp generated locally.
- `freshness: unverified` means the CLI has not established market-data age.
- An error replaces the displayed result for that screen; it is never silently replaced with demo data.

## Rebuild screenshots

```bash
python -m pip install -e '.[dev]'
python scripts/capture_screens.py
```

The script starts only demo mode and writes SVG images to `docs/screenshots/`. No account access is needed.

## Capture broker-backed screens

With your own session variables configured, run `python scripts/capture_broker_screens.py`. XTS searches the broker; Jainam searches the explicitly configured local contract master. `--account` also queries account screens and masks scalar account values. Review every capture before publishing. A failed request remains an error screen; the script never substitutes demo data.
