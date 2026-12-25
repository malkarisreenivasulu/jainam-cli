# Installation

## Requirements

- Python 3.11+ with `venv` and `pip`; Git when installing from GitHub.
- A terminal supporting Unicode. 120 columns × 38 rows is recommended for the workspace; 100 × 30 is a practical minimum.
- Network access is needed to install dependencies and for broker requests. Demo commands require no broker or network after installation.

## macOS and Linux

```bash
gh repo clone malkarisreenivasulu/jainam-cli
cd jainam-cli
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
jainam-cli --version
jainam-cli --demo doctor
jainam-cli --demo
```

`gh repo clone` works with private repositories when GitHub CLI is authenticated. For a public repository, ordinary `git clone https://github.com/malkarisreenivasulu/jainam-cli.git` also works. No PyPI release or prebuilt binary is published by this source checkout.

## Windows PowerShell

```powershell
gh repo clone malkarisreenivasulu/jainam-cli
cd jainam-cli
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install .
jainam-cli --demo --json holdings
jainam-cli --demo
```

If PowerShell blocks activation, invoke `.venv\Scripts\python.exe -m jainam_cli --demo` directly. No machine-wide policy change is needed.

## Developers

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
python -m build
```

The GitHub Actions workflow exercises Python on Linux, macOS and Windows. A configured workflow is not evidence that all remote jobs have passed; inspect the repository Actions tab.

## Upgrade and uninstall

After reviewing an upstream change, run `git pull --ff-only` followed by `python -m pip install .`. Pin a reviewed Git commit or release tag for repeatable environments. This release has no network installer or self-updater.

```bash
python -m pip uninstall jainam-cli
```

The application does not persist broker sessions, account data or terminal logs. Your environment variables and manually redirected export files remain your responsibility.
