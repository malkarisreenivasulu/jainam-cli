# Security and account privacy

This release consumes existing broker sessions through environment variables. It does not collect passwords, create browser callbacks, persist sessions, run schedulers or submit orders. HTTPS certificate verification is enabled and redirects are rejected.

Known credential keys and configured token values are redacted in successful broker output. This is **not** comprehensive anonymization: account IDs, names, holdings, addresses and unexpected broker fields may still be personal. Review output manually before sharing. Export redirection creates local files under your shell permissions; keep those files private. Read-only access can reveal sensitive financial information.

Never commit tokens, real `.env` files or account exports. If a session leaks, revoke/renew it through your broker; this CLI has no revoke command. Report security defects without attaching real credentials. Avoid public issues containing customer/account details.

The project has no account execution endpoints. A future trading layer requires separately documented approval, limits and failure-path testing; adding a confirmation flag alone would not provide adequate execution safety.

The optional `scripts/session.py` helper reads existing session tokens with hidden entry, passes them only to its current process and does not write them to a file or export them into the parent shell. It does not collect passwords or perform broker sign-in. Avoid running it through a pipe when values are missing.
