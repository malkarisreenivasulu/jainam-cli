import json
import httpx
import pytest
from jainam_cli.adapter import Adapter, JainamService
from jainam_cli.core import CLIError

@pytest.mark.parametrize('operation',['quote','depth'])
def test_snapshots_are_not_invented(operation):
    with pytest.raises(CLIError,match='not implemented'):
        JainamService(Adapter()).run(operation,exchange='NSE',instrument='2885')

def test_search_is_local(monkeypatch,tmp_path):
    path=tmp_path/'contracts.json'
    path.write_text(json.dumps([{'symbol':'A & B','id':1},{'symbol':'OTHER','id':2}]))
    monkeypatch.setenv('JAINAM_CONTRACTS_FILE',str(path))
    result=JainamService(Adapter()).run('search',query='a & b')
    assert len(result['data'])==1
    assert result['source']=='local_contract_file'
    assert result['freshness']=='unverified'

@pytest.mark.parametrize('data',[{},[1,2]])
def test_bad_contract_file(monkeypatch,tmp_path,data):
    path=tmp_path/'contracts.json'
    path.write_text(json.dumps(data))
    monkeypatch.setenv('JAINAM_CONTRACTS_FILE',str(path))
    with pytest.raises(CLIError):
        JainamService(Adapter()).run('search',query='x')

def test_history_request(monkeypatch):
    monkeypatch.setenv('JAINAM_USER_SESSION','sample-session')
    monkeypatch.setenv('JAINAM_USER_ID','sample-user')
    def handler(request):
        assert request.url.path=='/chart/history'
        assert request.method=='POST'
        assert json.loads(request.content)=={'token':'2885','exchange':'NSE','resolution':'1','from':'1000','to':'2000'}
        return httpx.Response(200,json={'status':'Ok','result':[]})
    JainamService(Adapter(),transport=httpx.MockTransport(handler)).run('candles',exchange='NSE',instrument='2885',start='1000',end='2000',interval='1')
