"""Read-only transport, deterministic demo data and local order previews."""
from __future__ import annotations
import json
import os
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit
import httpx

class CLIError(Exception):
    def __init__(self, message, code=3):
        super().__init__(message)
        self.code = code

PRIVATE = {"authorization", "token", "usersession", "accesstoken", "secretkey",
           "appkey", "apisecret", "password", "authcode", "checksum", "pan",
           "email", "emailid", "mobileno", "accountnumber", "bankaccountnumber"}

def redact(value, secrets=()):
    if isinstance(value, dict):
        return {k: "[redacted]" if k.lower().replace('_', '') in PRIVATE
                else redact(v, secrets) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v, secrets) for v in value]
    if isinstance(value, str):
        for secret in sorted((s for s in secrets if s), key=len, reverse=True):
            value = value.replace(secret, '[redacted]')
        # Avoid terminal control sequences in broker-provided text.
        return ''.join(c for c in value if c >= ' ' or c == '\n')
    return value

def positive(value):
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise CLIError('Expected a positive finite number.', 2) from None
    if not result.is_finite() or result <= 0:
        raise CLIError('Expected a positive finite number.', 2)
    return result

def preview(instrument, quantity, price, side='BUY', lot_size=1):
    qty, px = positive(quantity), positive(price)
    if qty != qty.to_integral_value() or lot_size < 1 or qty % lot_size:
        raise CLIError('Quantity must be an integer multiple of the verified lot size.', 2)
    if side not in {'BUY', 'SELL'} or not instrument.strip():
        raise CLIError('An instrument and BUY or SELL side are required.', 2)
    return {'mode': 'preview_only', 'submitted': False, 'instrument': instrument,
            'side': side, 'quantity': int(qty), 'limit_price': str(px),
            'gross_value': str(qty * px), 'lot_size': lot_size,
            'warnings': ['Local estimate only; fees, margin, tick size, contract validity and liquidity are not verified.',
                         'SELL may create a short position; this preview does not approve the trade.']}

FIXTURES = {
    'profile': {'displayName': 'Demo Trader', 'accountStatus': 'DEMO'},
    'funds': {'available': 100000, 'utilized': 25000, 'currency': 'INR'},
    'holdings': [{'symbol': 'DEMO-EQUITY', 'quantity': 10, 'average_price': 100, 'last_price': 105}],
    'positions': [{'symbol': 'DEMO-EQUITY', 'quantity': 0, 'realized_pnl': 0}],
    'orders': [{'order_id': 'DEMO-001', 'symbol': 'DEMO-EQUITY', 'status': 'CANCELLED', 'quantity': 1}],
    'trades': [],
    'search': [{'symbol': 'DEMO-EQUITY', 'instrument_id': 900001, 'exchange': 'DEMO'}],
    'quote': [{'symbol': 'DEMO-EQUITY', 'last_price': 105, 'volume': 1000}],
    'depth': {'bids': [{'price': 104.95, 'quantity': 10}], 'asks': [{'price': 105.05, 'quantity': 12}]},
    'candles': [{'time': '2026-01-01T09:15:00+05:30', 'open': 100, 'high': 106, 'low': 99, 'close': 105, 'volume': 1000}],
}

class Service:
    """Only explicit adapter operations may reach the network; no arbitrary endpoint command."""
    def __init__(self, adapter, demo=False, transport=None):
        self.adapter, self.demo, self.transport = adapter, demo, transport

    def run(self, operation, **args):
        if operation not in FIXTURES:
            raise CLIError('Unsupported operation.', 2)
        if self.demo:
            data = FIXTURES[operation]
            if operation == 'search':
                data = [row for row in data if args.get('query', '').casefold() in row['symbol'].casefold()]
            return self.envelope(operation, data, 'demo', args)
        method, url, headers, params, payload = self.adapter.request(operation, args)
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise CLIError('Configure an HTTPS broker URL without embedded credentials or fragments.', 2)
        try:
            with httpx.Client(timeout=httpx.Timeout(15), follow_redirects=False,
                              transport=self.transport, trust_env=False) as client:
                response = client.request(method, url, headers=headers, params=params, json=payload)
        except httpx.TimeoutException:
            raise CLIError('Broker timed out. No automatic retry was made.', 4) from None
        except httpx.HTTPError:
            raise CLIError('Broker connection failed. Check DNS, TLS and the configured endpoint.', 4) from None
        if response.status_code in {401, 403}:
            raise CLIError('Broker rejected the session. Renew it using the broker-approved flow.', 3)
        if response.status_code == 429:
            raise CLIError('Broker rate limit reached. Wait before retrying.', 4)
        if not 200 <= response.status_code < 300:
            raise CLIError(f'Broker returned HTTP {response.status_code}; response body omitted.', 4)
        try:
            data = response.json()
        except ValueError:
            raise CLIError('Broker returned invalid JSON.', 4) from None
        if not isinstance(data, (dict, list)):
            raise CLIError('Broker returned an unexpected JSON shape.', 4)
        if isinstance(data, dict):
            statuses = [str(data.get(k, '')).lower() for k in ('type', 'status', 'stat')]
            if any(s in {'error', 'failed', 'failure', 'not_ok', 'not ok', 'false'} for s in statuses) or data.get('success') is False:
                raise CLIError('Broker reported an API error; response body omitted to protect credentials.', 3)
        return self.envelope(operation, redact(data, self.adapter.secrets()), 'broker', args)

    def envelope(self, operation, data, source, args):
        return {'schema_version': 1, 'project': self.adapter.name, 'operation': operation,
                'source': source, 'received_at': datetime.now(timezone.utc).isoformat(),
                'freshness': 'synthetic' if source == 'demo' else 'unverified',
                'request': redact(args, self.adapter.secrets()), 'data': data,
                'warnings': ['Synthetic data; not current market prices.'] if source == 'demo'
                            else ['Retrieval time is not the exchange timestamp. Check broker data freshness.']}

    def doctor(self):
        fields = self.adapter.required_env()
        present = {key: bool(os.environ.get(key, '').strip()) for key in fields}
        ready = all(present.values())
        return {'project': self.adapter.name, 'mode': 'demo' if self.demo else 'read_only',
                'configuration_ready': ready, 'environment': present,
                'network_checked': False, 'live_execution': 'unavailable',
                'session_validity': 'not_checked',
                'next_step': 'Use --demo for offline exploration.' if not ready else 'Run profile to verify the interactive session.'}
