# Validation record

Local validation on 25 December 2026 using Python 3.12 on macOS:

- `59` automated tests passed with `python -m pytest -q`.
- Built both a source archive and a wheel with `python -m build`.
- Installed the wheel into a separate target directory and ran demo holdings independently of the checkout.
- Captured six actual Textual screens in offline demo mode.
- Verified relative Markdown links in the README and documentation.

Tests cover demo network isolation, account request paths and headers, HTTP/session/rate-limit failures, timeout and malformed-response handling, configured credential redaction, decimal previews and invalid quantities, JSON/CSV output, unavailable live commands, broker-specific data operations, keyboard navigation after button clicks and numeric search input.

No real broker login, account read, streaming connection or order operation was performed. Mocked request-contract coverage is not live integration verification. The GitHub Actions workflow adds Linux, macOS and Windows checks; inspect Actions for their current status.
