import csv
import io
import json
import pytest
import httpx
from jainam_cli.adapter import Adapter
from jainam_cli.core import CLIError, Service, preview, redact
from jainam_cli.cli import main, render
from jainam_cli.tui import Workspace

@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    import os
    for key in list(os.environ):
        if key.startswith(('JAINAM_', 'XTS_')):
            monkeypatch.delenv(key)

@pytest.fixture
def configured(monkeypatch):
    for key in Adapter().required_env():
        monkeypatch.setenv(key, 'https://broker.example/' + ('apimarketdata' if 'MARKETDATA' in key else 'interactive') if key.endswith('_URL') else 'test-secret-value')
    return Adapter()

@pytest.mark.parametrize('op', ['profile', 'funds', 'holdings', 'positions', 'orders', 'trades', 'search', 'quote', 'depth', 'candles'])
def test_demo_never_calls_transport(op):
    def fail(request):
        pytest.fail('Demo touched network')
    result = Service(Adapter(), True, httpx.MockTransport(fail)).run(op, query='DEMO')
    assert result['source'] == 'demo'
    assert result['freshness'] == 'synthetic'
    assert result['schema_version'] == 1

@pytest.mark.parametrize('op,suffix', [('profile','profile/'), ('funds','limits/'), ('holdings','holdings/cnc'), ('positions','positions'), ('orders','orders/book'), ('trades','orders/trades')])
def test_account_routes(configured, op, suffix):
    seen = []
    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={'status': 'Ok', 'result': []})
    result = Service(configured, transport=httpx.MockTransport(handler)).run(op)
    assert result['source'] == 'broker'
    assert seen[0].method == 'GET'
    if Adapter.snapshots:
        expected = {'profile': '/user/profile', 'funds': '/user/balance', 'holdings': '/portfolio/holdings',
                    'positions': '/portfolio/positions', 'orders': '/orders', 'trades': '/orders/trades'}
        assert seen[0].url.path.endswith(expected[op])
        assert seen[0].headers['Authorization'] == 'test-secret-value'
    else:
        assert seen[0].url.path.endswith(suffix)
        assert seen[0].headers['Authorization'] == 'Bearer test-secret-value'
        assert seen[0].headers['token'] == 'test-secret-value'

@pytest.mark.parametrize('status,code', [(401,3), (403,3), (429,4), (500,4), (302,4)])
def test_http_failures_hide_body(configured,status,code):
    with pytest.raises(CLIError) as error:
        Service(configured, transport=httpx.MockTransport(lambda r: httpx.Response(status, text='test-secret-value'))).run('profile')
    assert error.value.code == code
    assert 'test-secret-value' not in str(error.value)

@pytest.mark.parametrize('data', [{'type': 'error'}, {'status': 'Not_Ok'}, {'stat':'Not Ok'}, {'success':False}, 'unexpected'])
def test_bad_api_responses(configured, data):
    with pytest.raises(CLIError):
        Service(configured, transport=httpx.MockTransport(lambda r: httpx.Response(200,json=data))).run('profile')

@pytest.mark.parametrize('exc', [httpx.ConnectError('secret'), httpx.ReadTimeout('secret')])
def test_network_errors_do_not_leak(configured, exc):
    def fail(request):
        raise exc
    with pytest.raises(CLIError) as error:
        Service(configured,transport=httpx.MockTransport(fail)).run('profile')
    assert error.value.code == 4
    assert 'secret' not in str(error.value)

def test_non_json(configured):
    with pytest.raises(CLIError, match='invalid JSON'):
        Service(configured,transport=httpx.MockTransport(lambda r: httpx.Response(200,text='<html>'))).run('profile')

def test_unconfigured():
    with pytest.raises(CLIError):
        Service(Adapter()).run('profile')

@pytest.mark.parametrize('base', ['http://broker.example', 'https://user:pass@broker.example', 'https://broker.example/#fragment'])
def test_invalid_base_never_sends(configured, monkeypatch, base):
    key = 'XTS_INTERACTIVE_URL' if Adapter.snapshots else 'JAINAM_BASE_URL'
    monkeypatch.setenv(key, base)
    def fail(request):
        pytest.fail('Invalid URL sent')
    with pytest.raises(CLIError):
        Service(configured, transport=httpx.MockTransport(fail)).run('profile')

def test_redaction(configured):
    payload = {'result': {'token': 'another-secret', 'PAN':'private', 'nested':[{'message':'echo test-secret-value'}]}}
    result = Service(configured,transport=httpx.MockTransport(lambda r: httpx.Response(200,json=payload))).run('profile')
    assert 'test-secret-value' not in json.dumps(result)
    assert 'another-secret' not in json.dumps(result)
    assert 'private' not in json.dumps(result)

@pytest.mark.parametrize('quantity,price,lot', [('0','1',1), ('-1','1',1), ('1.5','1',1), ('NaN','1',1), ('1','Infinity',1), ('1','0',1), ('3','1',2), ('1','1',0)])
def test_preview_invalid(quantity,price,lot):
    with pytest.raises(CLIError):
        preview('DEMO',quantity,price,lot_size=lot)

def test_preview_decimal():
    result = preview('DEMO',3,'0.10')
    assert result['gross_value'] == '0.30'
    assert result['submitted'] is False

def test_cli_json(capsys):
    assert main(['--demo','--json','holdings']) == 0
    output = capsys.readouterr()
    assert output.err == ''
    assert json.loads(output.out)['source'] == 'demo'

def test_cli_failure_stderr(capsys):
    assert main(['--json','profile']) == 3
    out = capsys.readouterr()
    assert out.out == ''
    assert json.loads(out.err)['exit_code'] == 3

def test_csv_formula_and_metadata(capsys):
    render({'source':'demo','data':[{'symbol':'=CMD()', 'quantity':10}]},'csv')
    rows=list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    assert rows[0]['symbol'] == "'=CMD()"
    assert rows[0]['_source'] == 'demo'

def test_doctor_does_not_claim_session():
    result=Service(Adapter()).doctor()
    assert not result['configuration_ready']
    assert not result['network_checked']
    assert result['session_validity']=='not_checked'

@pytest.mark.parametrize('command',['place','cancel','modify','squareoff'])
def test_no_live_commands(command):
    with pytest.raises(SystemExit) as exc:
        main([command])
    assert exc.value.code == 2

@pytest.mark.asyncio
async def test_terminal_workspaces_and_demo_fetch():
    app=Workspace(Service(Adapter(),demo=True))
    async with app.run_test(size=(120,38)) as pilot:
        await pilot.click('#profile')
        await app.workers.wait_for_complete()
        from textual.widgets import RichLog, TabbedContent
        assert len(app.query_one('#overview-output',RichLog).lines)>0
        for key,pane in [('2','markets'),('3','portfolio'),('4','orders'),('5','diagnostics'),('6','guide')]:
            await pilot.press(key)
            await pilot.pause()
            assert app.query_one(TabbedContent).active==pane
            assert app.query_one('#'+pane).display
        await pilot.press('3')
        await pilot.click('#holdings')
        await app.workers.wait_for_complete()
        assert len(app.query_one('#portfolio-output',RichLog).lines)>0

@pytest.mark.asyncio
async def test_search_input_keeps_number_keys():
    from textual.widgets import Input, TabbedContent
    app = Workspace(Service(Adapter(), demo=True))
    async with app.run_test(size=(120, 38)) as pilot:
        await pilot.press('2')
        await pilot.pause()
        app.query_one('#query', Input).focus()
        await pilot.press('3')
        assert app.query_one('#query', Input).value == '3'
        assert app.query_one(TabbedContent).active == 'markets'


def test_broker_table_unwraps_records_without_changing_json():
    from jainam_cli.cli import table_for
    payload = {'type': 'success', 'result': [{'Name': 'EXAMPLE', 'ExchangeInstrumentID': 123}]}
    table = table_for(payload)
    assert [column.header for column in table.columns] == ['Name', 'ExchangeInstrumentID']
    assert table.row_count == 1
    assert payload['result'][0]['Name'] == 'EXAMPLE'

def test_broker_table_bounds_large_instrument_results():
    from jainam_cli.cli import table_for
    rows = [{'Name': 'EXAMPLE', **{f'field_{i}': i for i in range(20)}} for _ in range(60)]
    table = table_for({'result': rows})
    assert table.row_count == 50
    assert len(table.columns) == 8
    assert '50/60' in table.caption
    assert len(rows) == 60


def test_public_screenshot_hides_nested_account_values():
    import runpy
    from pathlib import Path
    script = Path(__file__).resolve().parents[1] / 'scripts/capture_broker_screens.py'
    hide = runpy.run_path(str(script))['hide_account_values']
    raw = {'result': [{'clientID': 'private-id', 'balance': 123.45, 'active': True}]}
    safe = hide(raw)
    assert safe == {'result': [{'clientID': '[private]', 'balance': '[private]', 'active': '[private]'}]}
    assert raw['result'][0]['balance'] == 123.45
