# Kite CLI research and product plan

Reviewed 25 December 2026 using the supplied article, repository, install guide and pasted demonstration transcript. This is a capability comparison, not a speed, reliability or usability benchmark.

## What the reference demonstrates

The supplied demo presents two complementary ways to work: a full-screen keyboard workspace and independent commands for shell pipelines. It groups market monitoring, portfolio and orders into task workspaces and explains installation, authentication, JSON extraction and order confirmation. Those are useful design principles. Six screens alone do not establish equivalence: their actual content matters.

Sources:

- [Zerodha introduction](https://zerodha.com/z-connect/featured/introducing-kite-cli)
- [Official Kite CLI repository](https://github.com/zerodha/kite-cli)
- [Official installation guide](https://github.com/zerodha/kite-cli/blob/main/docs/INSTALL.md)
- [Official generated command reference](https://github.com/zerodha/kite-cli/blob/main/docs/CLI_REFERENCE.md)
- User-provided demo transcript, reviewed locally; no transcript or soundtrack is redistributed.

## Capability matrix

| Area | Kite reference | This release |
| --- | --- | --- |
| Terminal + shell workflows | Full-screen workspace and independent commands | Both implemented |
| Six workspaces | Overview, Trading, Portfolio, Option Chain, Orders, IPO/Bids | Overview, Markets, Portfolio, Orders, Diagnostics, Guide; contents differ |
| Installation | Prebuilt binaries, checksum-verified installers | Python source install; no binary distribution |
| Broker sign-in | Integrated broker sign-in | Existing broker session via environment; no integrated login |
| Market prices and depth | Streaming quotes and market depth | Not implemented; ProTrade requires a feed adapter |
| Charts and indicators | Candlesticks, overlays and technical indicators | History request only; raw broker payload |
| Option chains | Interactive chain and underlying charts | Not implemented |
| Portfolio and order books | Account and portfolio monitoring | Read-only snapshots |
| Execution | Place, modify, cancel, preview and confirmation | Local arithmetic preview only; no execution transport |
| GTT, alerts, baskets | Available in reference | Not implemented |
| IPOs, bids and mutual funds | Available in reference | Not implemented; broker parity unverified |
| Themes and layout editing | Multiple themes, resizable panes | One theme, fixed pane layout |
| Export | JSON and shell pipelines | JSON and CSV; source and freshness metadata |
| Diagnostics | Configuration/session checks | Local presence only; validity not claimed |
| Offline teaching experience | Not assessed | Synthetic fixtures and actual screenshot walkthroughs |

## Improvements targeted here

Make data provenance visible, keep demo mode unmistakable, provide portable source installs, explain each actual screen, preserve useful machine-readable error codes, and make broker differences explicit. These are implemented design choices, not evidence that this release is generally better than Kite.

## Delivery and future milestones

**Delivered:** two independent installable projects, separate adapters, six real screens, demo mode, read-only books, history/search, JSON/CSV, local preview, error handling, regression tests, screenshots, install/configuration/reference/demo documentation and a cross-platform CI workflow.

**Next: connected read-only validation.** Test with an authorized session and current entitlements. Capture sanitized response contracts and confirm broker-specific history formats. No production endpoint was contacted with account credentials during development.

**Then: market workspace.** Add broker-specific WebSocket session/subscription adapters, reconnect and stale-feed handling, current contract-master refresh, normalized candles, charts and option-chain discovery with supported Greeks clearly identified.

**Then: manual execution, only after scope approval.** Define account, segments, instruments, exposure and loss limits, session hours and shutdown rules. Implement preview/confirm, idempotency, own-order reconciliation and failure-path tests in a separate layer. No strategy, cron or live launch is authorized by this roadmap.

**Later: distribution and polish.** Signed/checksummed platform packages, accessibility review, terminal resizing tests, performance measurements, themes and versioned documentation.

## API source distinction

Jainam ProTrade Open API v2 and Jainam Symphony XTS are different products. This repository implements ProTrade; its companion repository implements XTS, including Jainam-hosted XTS when configured. Never reuse session tokens or assume identifiers are interchangeable.
