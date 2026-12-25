"""Jainam ProTrade Open API v2 adapter; not interchangeable with XTS."""
import json
import os
from pathlib import Path
from .core import CLIError, Service

class Adapter:
    name = 'Jainam CLI'
    description = 'Read-only Jainam ProTrade Open API v2 terminal workspace and scriptable CLI.'
    snapshots = False

    def required_env(self):
        return ['JAINAM_USER_ID', 'JAINAM_USER_SESSION']

    def secrets(self):
        return [os.getenv('JAINAM_USER_SESSION', '')]

    def request(self, operation, args):
        if operation in {'quote', 'depth'}:
            raise CLIError('Jainam quote/depth snapshots require a WebSocket adapter, which is not implemented. Use candles or the XTS CLI.', 2)
        if operation == 'search':
            raise CLIError('Use the local contract search service.', 2)
        token, user = os.getenv('JAINAM_USER_SESSION', '').strip(), os.getenv('JAINAM_USER_ID', '').strip()
        if not token or not user:
            raise CLIError('Set JAINAM_USER_ID and JAINAM_USER_SESSION, or use --demo.', 3)
        raw = token[7:] if token.lower().startswith('bearer ') else token
        headers = {'Authorization': 'Bearer ' + raw, 'token': raw, 'userId': user,
                   'X-Source': 'API', 'Accept': 'application/json'}
        base = os.getenv('JAINAM_BASE_URL', 'https://protrade.jainam.in').rstrip('/')
        paths = {'profile': '/omt/api-order-rest/v1/profile/', 'funds': '/omt/api-order-rest/v1/limits/',
                 'holdings': '/omt/api-order-rest/v1/holdings/cnc', 'positions': '/omt/api-order-rest/v1/positions',
                 'orders': '/omt/api-order-rest/v1/orders/book', 'trades': '/omt/api-order-rest/v1/orders/trades',
                 'candles': '/chart/history'}
        payload = None
        if operation == 'candles':
            try:
                start, end = int(args['start']), int(args['end'])
            except ValueError:
                raise CLIError('Jainam history requires epoch milliseconds for --start and --end.', 2) from None
            if start < 0 or end <= start:
                raise CLIError('History end must be after a nonnegative start.', 2)
            if args['exchange'].upper() not in {'NSE', 'NFO', 'CDS', 'BSE', 'BFO', 'BCD', 'MCX', 'INDICES'}:
                raise CLIError('Unsupported Jainam exchange.', 2)
            payload = {'token': args['instrument'], 'exchange': args['exchange'].upper(),
                       'resolution': args['interval'], 'from': str(start), 'to': str(end)}
        return 'POST' if payload else 'GET', base + paths[operation], headers, {}, payload

class JainamService(Service):
    def run(self, operation, **args):
        if operation != 'search' or self.demo:
            return super().run(operation, **args)
        path = os.getenv('JAINAM_CONTRACTS_FILE', '')
        if not path:
            raise CLIError('Set JAINAM_CONTRACTS_FILE to a downloaded JSON array from the broker contract master.', 2)
        p = Path(path)
        if p.stat().st_size > 25_000_000:
            raise CLIError('Contract file exceeds the 25 MB local search limit.', 2)
        rows = json.loads(p.read_text())
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise CLIError('Contract file must contain a JSON array of objects.', 2)
        query = args.get('query', '').strip().casefold()
        if not query:
            raise CLIError('Search query cannot be empty.', 2)
        matches = [r for r in rows if query in ' '.join(map(str, r.values())).casefold()][:50]
        from .core import redact
        result = self.envelope(operation, redact(matches, self.adapter.secrets()), 'local_contract_file', args)
        result['warnings'] = ['Local contract file may be outdated; maximum 50 matches. Refresh from the broker.']
        return result
