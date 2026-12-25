# Validation record

## Local software checks

On 25 December 2026 using Python 3.12 on macOS:

- `81` automated tests passed with `python -m pytest -q`.
- Both source-archive and wheel packaging were validated for the initial release.
- The installed wheel ran demo holdings independently of the source checkout.
- Six offline teaching screens were captured from the actual Textual application.
- The initial GitHub Actions run passed on Linux, macOS and Windows.

Tests cover request contracts, session and HTTP failures, network timeouts, malformed responses, credential redaction, decimal previews, export formats, keyboard navigation, large broker-table rendering and account-value masking for screenshots.

## Broker connection checks

- The configured ProTrade session was rejected by the broker.
- The saved authorization-code exchange returned Invalid auth code.
- Browser sign-in did not produce a new account session. Successful profile, portfolio and book reads remain unverified.
- No successful account screenshot is published as broker-verified data.

The applications were also launched in separate Terminal windows on the development Mac. Broker tokens and raw account responses stay outside the repositories. No order placement, modification, cancellation or scheduler operation was performed.

Retrieval time is not exchange time. A successful Marketdata request does not validate an Interactive session, and no check establishes exchange freshness. See Actions for the current commit's cross-platform checks.

## First-run documentation review

The onboarding review added checks for version/help, the documented holdings/CSV/preview checkpoints, offline helper use without credentials, hidden token entry, service scoping, rejected/empty URL input, cancellation before a broker request, and the generated help contract. All examples in the first-run guide that do not need a real session were exercised locally. Connected examples remain conditional on the broker checks recorded above; no new account-access claim is made by this documentation review.
