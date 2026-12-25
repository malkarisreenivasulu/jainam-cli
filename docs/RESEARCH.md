# Jainam CLI product roadmap

## Built around your terminal workflow

Jainam CLI brings account inspection, broker data and shell scripting into one keyboard-driven workspace. The product focuses on clear outputs, explicit data sources and tools that fit into a developer’s existing environment.

## Available in version 0.1.0

| Workflow | Available today |
| --- | --- |
| Interactive workspace | Six task-focused screens with keyboard navigation |
| Account overview | Profile and funds snapshots |
| Portfolio inspection | Holdings and positions |
| Order visibility | Read-only order and trade books |
| Instrument and market data | Local contract-master search and historical candle queries through Jainam ProTrade Open API v2. |
| Automation-friendly exports | JSON envelopes and CSV with source metadata |
| Offline exploration | Synthetic demo fixtures without broker connectivity |
| Configuration checks | Variable-presence diagnostics without revealing values |
| Local ticket estimates | Decimal-accurate LIMIT price and quantity arithmetic |
| Learning and onboarding | Screen walkthroughs, generated command help and a guided demonstration |

## Product principles

**Make provenance visible.** Every data response identifies its source and retrieval time. Broker freshness stays explicitly unverified until exchange timestamps can be validated.

**Work in the shell and the workspace.** Use the terminal interface for exploration and individual commands for scripts and exports. JSON is the stable scripting contract.

**Respect broker differences.** Service URLs, sessions, endpoint contracts and instrument identifiers belong to the configured API. Separate adapters keep those boundaries explicit.

**Make onboarding reproducible.** Offline examples, actual screen captures and documented error behavior let users learn before connecting an account.

## Planned development

### Connected data validation

Validate current broker response contracts using an authorized session. Confirm entitlements, session expiry behavior, history formats and exchange timestamps. Current transport tests use mocked responses; production connectivity has not been verified for this release.

### Market workspace

Add broker-specific WebSocket adapters, reconnect handling and stale-feed detection. Introduce current contract-master refresh, normalized candles, terminal charts and option-chain discovery. Indicators and calculated fields must identify their source and assumptions.

### Workspace customization

Extend watchlists, panel layouts, theme selection and keyboard workflows. Evaluate readability, resizing and accessibility across supported terminals with reproducible usability checks.

### Separately approved manual execution

Any future execution layer requires explicit account and instrument scope, exposure and loss limits, trading hours and shutdown behavior. Add request previews, deliberate confirmation, duplicate-request protection and order reconciliation with failure-path tests. No live order transport is available today.

### Distribution

Prepare versioned documentation and platform packages with release integrity checks. Publish measured performance and compatibility results as those checks become available.

## Current boundaries

The workspace uses snapshots rather than streaming data. Charts, technical indicators, option chains, live order submission, modification, cancellation, alerts, IPOs and mutual-fund APIs are not implemented. Local previews are estimates, not broker validation or execution approval.

These planned features describe product direction, not a release date or a promise of availability. See [API and architecture](ARCHITECTURE.md) for implemented endpoint mappings and [validation](VALIDATION.md) for test evidence.
