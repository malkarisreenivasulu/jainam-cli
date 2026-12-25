# Contributing

Use an isolated virtual environment and install with `python -m pip install -e '.[dev]'`. Run `python -m pytest -q` and `python -m build`. Regenerate reference help with `python scripts/generate_reference.py` and demo screenshots with `python scripts/capture_screens.py` when the interface changes.

Tests must use synthetic fixtures or mocked HTTP transports. Never require a real broker session or place an order in CI. Preserve JSON schema_version 1, exit codes, explicit source/freshness semantics and the read-only endpoint boundary. Add failure-path tests for new broker operations and keep the screen guide honest.

The companion project currently contains similar scaffolding. Port relevant common bug fixes deliberately; do not introduce an undeclared cross-repository dependency. No credentials, existing KuberaOS data files, cron scripts or account identifiers belong in this repository.

When help or onboarding changes, regenerate `docs/COMMANDS.md` and run the onboarding tests. They exercise documented offline commands, helper prompt behavior and the generated command-name contract. Keep session renewal requirements explicit; never imply that app keys alone provide an account session.
