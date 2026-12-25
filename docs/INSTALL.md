# Install Jainam CLI

[Start here](START_HERE.md) · [Documentation index](README.md)

## 1. Check the tools you need

Open Terminal on macOS/Linux or PowerShell on Windows. Paste commands without the surrounding Markdown fences; do not type a `$` or `>` prompt.

macOS/Linux:

```bash
python3 --version
git --version
```

Windows PowerShell:

```powershell
py -3 --version
git --version
```

**Check:** Python must report **3.11 or newer**. If a command is missing, install [Python](https://www.python.org/downloads/) or [Git](https://git-scm.com/downloads), reopen your terminal, and check again. GitHub CLI and a GitHub account are not required to download this public repository.

Use a Unicode-capable terminal. A window about **120 columns × 38 rows** is recommended; enlarge it if tabs or buttons are clipped. The shell commands also work without the full-screen interface.

## 2. Download and install

Run these commands from the folder where you want to keep the project. If you already cloned this repository, open that existing folder and begin at the virtual-environment step.

### macOS / Linux

```bash
git clone https://github.com/malkarisreenivasulu/jainam-cli.git
cd jainam-cli
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
jainam-cli --version
```

**Check:** the final command prints `0.1.0`. The `(.venv)` prefix in your prompt means this terminal is using the project environment.

### Windows PowerShell

```powershell
git clone https://github.com/malkarisreenivasulu/jainam-cli.git
cd jainam-cli
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install .
jainam-cli --version
```

**Check:** the final command prints `0.1.0`.

If activation is blocked, use the environment's Python directly; no system-wide policy change is needed:

```powershell
.venv\Scripts\python.exe -m pip install .
.venv\Scripts\python.exe -m jainam_cli --version
.venv\Scripts\python.exe -m jainam_cli --demo
```

Use `.venv\Scripts\python.exe` wherever a later guide says `python` if you continue without activation.

## 3. Confirm that the installation works

```bash
jainam-cli --demo --json holdings
```

**Check:** stdout contains JSON with `"source": "demo"`, `"freshness": "synthetic"` and the symbol `DEMO-EQUITY`. This confirms software installation; it does not test a broker session.

Next, follow [your first ten minutes](START_HERE.md). Broker credentials are not required for that walkthrough.

## 4. Return another day

Open your cloned project folder in a terminal, then reactivate its environment:

| Platform | Command from the project folder |
| --- | --- |
| macOS / Linux | `source .venv/bin/activate` |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |

Then run `jainam-cli --version`. If the command is not found, try `python -m jainam_cli --version` in the same environment. Virtual-environment activation and privately entered session tokens are different things: activating the environment does not log in to your broker.

## 5. Update or uninstall

To update a Git checkout, review the changes you intend to install, then run:

```bash
git pull --ff-only
python -m pip install .
jainam-cli --version
```

If Git reports local changes or a conflict, resolve that before updating; do not discard your work to follow this guide. Pin a reviewed commit or tag when repeatability matters. There is no binary installer, self-updater or PyPI release in this project yet.

To uninstall from the active environment:

```bash
python -m pip uninstall jainam-cli
```

Your clone and any files you exported remain on disk. The CLI does not create a persistent broker-session cache.

## Developer installation

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
python -m build
```

This is optional for users. See [contributing](../CONTRIBUTING.md) and [validation](VALIDATION.md) for test scope and platform checks.
