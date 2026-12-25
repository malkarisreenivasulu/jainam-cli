"""Exercise the beginner workflow and private token-entry boundary offline."""
import csv
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace

import pytest
from jainam_cli.cli import parser

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'jainam-cli'
IS_XTS = SLUG.startswith('symphony')


@pytest.fixture(autouse=True)
def isolate_broker_environment(monkeypatch):
    for key in list(os.environ):
        if key.startswith(('JAINAM_', 'XTS_')):
            monkeypatch.delenv(key)


@pytest.fixture
def helper():
    return runpy.run_path(str(ROOT / 'scripts/session.py'))


def run_cli(*args):
    return subprocess.run([sys.executable, '-m', 'jainam_cli', *args],
                          cwd=ROOT, capture_output=True, text=True, check=False)


def test_first_run_version_and_help():
    assert run_cli('--version').stdout.strip() == '0.1.0'
    result = run_cli('--help')
    assert result.returncode == 0
    assert f'usage: {SLUG}' in result.stdout
    assert 'Run without a subcommand' in result.stdout


def test_documented_holdings_checkpoint():
    result = run_cli('--demo', '--json', 'holdings')
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload['source'] == 'demo'
    assert payload['freshness'] == 'synthetic'
    assert payload['data'][0]['symbol'] == 'DEMO-EQUITY'


def test_documented_export_checkpoint():
    result = run_cli('--demo', '--format', 'csv', 'positions')
    assert result.returncode == 0
    rows = list(csv.DictReader(io.StringIO(result.stdout)))
    assert rows[0]['_source'] == 'demo'
    assert rows[0]['symbol'] == 'DEMO-EQUITY'


def test_documented_preview_checkpoint():
    result = run_cli('--json', 'order-preview', '--instrument', 'DEMO-EQUITY',
                     '--quantity', '10', '--price', '105.25')
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload['gross_value'] == '1052.50'
    assert payload['submitted'] is False


def test_documented_demo_helper_needs_no_terminal_or_tokens():
    result = subprocess.run([sys.executable, 'scripts/session.py', '--', '--demo', '--json', 'holdings'],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0
    assert json.loads(result.stdout)['source'] == 'demo'


def test_helper_keeps_token_out_of_normal_input(helper, monkeypatch, capsys):
    normal_prompts, secret_prompts = [], []
    monkeypatch.setattr(helper['sys'], 'stdin', SimpleNamespace(isatty=lambda: True))
    def ordinary(label):
        normal_prompts.append(label)
        return 'https://broker.example/apimarketdata/' if IS_XTS else 'example-user'
    def hidden(label):
        secret_prompts.append(label)
        return 'private-session-for-test'
    monkeypatch.setattr('builtins.input', ordinary)
    monkeypatch.setattr(helper['getpass'], 'getpass', hidden)
    if IS_XTS:
        helper['configure']('marketdata')
        assert os.environ['XTS_MARKETDATA_URL'] == 'https://broker.example/apimarketdata'
        assert 'XTS_INTERACTIVE_TOKEN' not in os.environ
    else:
        helper['configure']()
        assert os.environ['JAINAM_USER_ID'] == 'example-user'
    assert len(normal_prompts) == len(secret_prompts) == 1
    output = capsys.readouterr()
    assert 'private-session-for-test' not in output.out + output.err


def test_helper_passes_cli_arguments_unchanged(helper, monkeypatch):
    seen = []
    globals_ = helper['main'].__globals__
    monkeypatch.setitem(globals_, 'configure', lambda *args: None)
    monkeypatch.setitem(globals_, 'cli_main', lambda args: seen.append(args) or 7)
    assert helper['main'](['--', '--json', 'profile']) == 7
    assert seen == [['--json', 'profile']]


def test_helper_without_terminal_stops_before_cli(helper, monkeypatch, capsys):
    monkeypatch.setattr(helper['sys'], 'stdin', SimpleNamespace(isatty=lambda: False))
    def must_not_run(_args):
        pytest.fail('CLI reached without session entry')
    monkeypatch.setitem(helper['main'].__globals__, 'cli_main', must_not_run)
    assert helper['main'](['--', '--json', 'profile']) == 2
    assert 'interactive terminal' in capsys.readouterr().err


@pytest.mark.parametrize('interrupt', [EOFError, KeyboardInterrupt])
def test_cancelled_session_entry_never_reaches_cli(helper, monkeypatch, capsys, interrupt):
    def cancelled(*args):
        raise interrupt()
    monkeypatch.setitem(helper['main'].__globals__, 'configure', cancelled)
    monkeypatch.setitem(helper['main'].__globals__, 'cli_main', lambda args: pytest.fail('CLI reached'))
    assert helper['main'](['--', 'profile']) == 130
    assert 'no broker request was made' in capsys.readouterr().err


@pytest.mark.parametrize('url', ['http://broker.example', 'https://person:password@broker.example',
                                 'https://broker.example?token=private', 'https://broker.example/#x',
                                 'https://[broken', 'https://broker.example:bad'])
def test_bad_helper_url_has_no_secret_in_error(helper, monkeypatch, url):
    monkeypatch.setenv('TEST_SERVICE_URL', url)
    with pytest.raises(helper['SessionInputError']) as error:
        helper['ask']('TEST_SERVICE_URL', 'URL: ', url=True)
    assert url not in str(error.value)
    assert 'password' not in str(error.value)


def test_empty_token_is_rejected(helper, monkeypatch):
    monkeypatch.setattr(helper['sys'], 'stdin', SimpleNamespace(isatty=lambda: True))
    monkeypatch.setattr(helper['getpass'], 'getpass', lambda label: '  ')
    with pytest.raises(helper['SessionInputError'], match='cannot be empty'):
        helper['ask']('EMPTY_TEST_TOKEN', 'Token: ', secret=True)


def test_preconfigured_helper_doctor_exposes_only_presence():
    env = os.environ.copy()
    if IS_XTS:
        env.update({'XTS_INTERACTIVE_URL': 'https://broker.example/interactive',
                    'XTS_MARKETDATA_URL': 'https://broker.example/apimarketdata',
                    'XTS_INTERACTIVE_TOKEN': 'hidden-test-interactive',
                    'XTS_MARKETDATA_TOKEN': 'hidden-test-marketdata'})
    else:
        env.update({'JAINAM_USER_ID': 'example-user', 'JAINAM_USER_SESSION': 'hidden-test-session'})
    result = subprocess.run([sys.executable, 'scripts/session.py', '--', '--json', 'doctor'],
                            cwd=ROOT, env=env, capture_output=True, text=True)
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload['configuration_ready'] is True
    assert payload['network_checked'] is False
    assert 'hidden-test-' not in result.stdout + result.stderr


def test_generated_help_matches_documented_command(monkeypatch):
    monkeypatch.setenv('COLUMNS', '88')
    guide = (ROOT / 'docs/COMMANDS.md').read_text(encoding='utf-8')
    assert parser().format_help() in guide
    assert 'usage: generate_reference.py' not in guide
    for command in ['doctor', 'search', 'candles', 'order-preview']:
        assert f'usage: {SLUG} {command}' in guide
