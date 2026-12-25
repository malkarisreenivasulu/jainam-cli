"""Shell entry point. stdout is data; errors are emitted on stderr."""
import argparse
import csv
import io
import json
import sys
from rich.console import Console
from rich.table import Table
from . import __version__
from .adapter import Adapter, JainamService
from .core import CLIError, Service, preview

def parser():
    p = argparse.ArgumentParser(description=Adapter.description,
        epilog='No command opens the terminal workspace. Use --demo to explore offline. Live order submission is unavailable.')
    p.add_argument('--version', action='version', version=__version__)
    p.add_argument('--demo', action='store_true', help='Use clearly marked synthetic data; never contacts a broker')
    p.add_argument('--format', choices=['table', 'json', 'csv'], default='table', help='Output format; JSON is the stable scripting contract')
    p.add_argument('--json', action='store_const', const='json', dest='format', help='Alias for --format json')
    sub = p.add_subparsers(dest='command')
    sub.add_parser('doctor', help='Inspect required environment variables without reading a broker account')
    sub.add_parser('capabilities', help='Show implemented commands and explicit feature gaps')
    sub.add_parser('tui', help='Open the interactive terminal workspace')
    for name in ['profile', 'funds', 'holdings', 'positions', 'orders', 'trades']:
        sub.add_parser(name, help=f'Read {name} from the broker (or demo fixtures)')
    s = sub.add_parser('search', help='Search instruments; Jainam uses an explicitly supplied local contract JSON')
    s.add_argument('query')
    for name in ['quote', 'depth', 'candles']:
        s = sub.add_parser(name, help=f'Read {name}; availability depends on the broker API')
        s.add_argument('--exchange', required=True, help='XTS numeric segment, e.g. 1; Jainam name, e.g. NSE')
        s.add_argument('--instrument', required=True, help='Verified broker instrument identifier; no symbol guessing')
        if name == 'candles':
            s.add_argument('--start', required=True, help='XTS broker datetime string; Jainam epoch milliseconds')
            s.add_argument('--end', required=True)
            s.add_argument('--interval', default='60', help='XTS compression seconds; Jainam resolution value')
    s = sub.add_parser('order-preview', help='Calculate a local LIMIT ticket estimate; never sends an order')
    s.add_argument('--instrument', required=True)
    s.add_argument('--quantity', required=True)
    s.add_argument('--price', required=True)
    s.add_argument('--side', choices=['BUY', 'SELL'], default='BUY')
    s.add_argument('--lot-size', type=int, default=1)
    return p

def capabilities():
    return {'project': Adapter.name, 'version': __version__, 'implemented':
            ['offline_demo', 'terminal_workspace', 'json_csv_export', 'doctor', 'profile', 'funds',
             'holdings', 'positions', 'orders', 'trades', 'instrument_search', 'candles', 'local_order_preview'],
            'market_snapshots': Adapter.snapshots,
            'unavailable': ['live_order_submission', 'modify_cancel', 'streaming', 'option_chain',
                            'technical_indicators', 'GTT', 'IPOs', 'mutual_funds', 'auto_upgrade']}

def table_for(data):
    # Broker envelopes are preserved in JSON; human-facing tables show their records.
    if isinstance(data, dict) and 'result' in data:
        data = data['result']
    if isinstance(data, dict) and len(data) == 1:
        value = next(iter(data.values()))
        if isinstance(value, list):
            data = value
    table = Table(show_header=True, expand=True)
    if isinstance(data, list) and data and all(isinstance(r, dict) for r in data):
        columns = list(dict.fromkeys(k for row in data for k in row))
        total_columns, total_rows = len(columns), len(data)
        priority = ['ExchangeSegment', 'ExchangeInstrumentID', 'Name', 'DisplayName', 'Series', 'LotSize']
        if len(columns) > 8:
            columns = ([key for key in priority if key in columns] +
                       [key for key in columns if key not in priority])[:8]
        for key in columns:
            table.add_column(str(key), overflow='ellipsis', max_width=36)
        for row in data[:50]:
            table.add_row(*(cell(row.get(k, '')) for k in columns))
        if total_rows > 50 or total_columns > len(columns):
            table.caption = f'Showing {min(total_rows, 50)}/{total_rows} rows and {len(columns)}/{total_columns} fields. Use --json for complete data.'
    else:
        table.add_column('Field')
        table.add_column('Value')
        rows = data.items() if isinstance(data, dict) else [('data', data)]
        for key, value in rows:
            table.add_row(str(key), cell(value))
    return table

def cell(value):
    return json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value)

def render(result, fmt):
    if fmt == 'json':
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    elif fmt == 'csv':
        # CSV keeps metadata with every row; nested broker fields remain JSON strings.
        data = result.get('data', result)
        rows = data if isinstance(data, list) else [data]
        rows = [r if isinstance(r, dict) else {'value': r} for r in rows]
        keys = list(dict.fromkeys(k for r in rows for k in r))
        out = io.StringIO()
        metadata = ['_source', '_received_at', '_freshness']
        writer = csv.DictWriter(out, fieldnames=metadata + keys)
        writer.writeheader()
        for row in rows:
            record = {k: cell(v) for k, v in row.items()}
            record.update(dict(zip(metadata, [result.get('source', ''), result.get('received_at', ''), result.get('freshness', '')])))
            # Prevent spreadsheet formula execution in broker-controlled strings.
            writer.writerow({k: "'" + v if v.startswith(('=', '+', '-', '@', '\t', '\r')) else v for k, v in record.items()})
        print(out.getvalue(), end='')
    else:
        console = Console(markup=False, highlight=False)
        console.print(f"{Adapter.name} | {result.get('source', 'local')} | {result.get('freshness', 'local')}")
        console.print(table_for(result.get('data', result)))
        for warning in result.get('warnings', []):
            console.print('Warning: ' + warning)

def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    service = JainamService(Adapter(), demo=args.demo)
    try:
        if args.command in {None, 'tui'}:
            if not sys.stdin.isatty() or not sys.stdout.isatty():
                raise CLIError('Interactive workspace needs a terminal. Use --help or --demo --json holdings.', 2)
            from .tui import Workspace
            Workspace(service).run()
            return 0
        if args.command == 'doctor':
            result = service.doctor()
            render(result, args.format)
            return 0 if args.demo or result['configuration_ready'] else 3
        elif args.command == 'capabilities':
            result = capabilities()
        elif args.command == 'order-preview':
            result = preview(args.instrument, args.quantity, args.price, args.side, args.lot_size)
        else:
            params = {k: v for k, v in vars(args).items() if k not in {'command', 'demo', 'format'}}
            if 'query' in params and not params['query'].strip():
                raise CLIError('Search query cannot be empty.', 2)
            result = service.run(args.command, **params)
        render(result, args.format)
        return 0
    except CLIError as exc:
        error = {'error': str(exc), 'exit_code': exc.code}
        print(json.dumps(error) if args.format == 'json' else f'Error: {exc}', file=sys.stderr)
        return exc.code
    except (OSError, ValueError):
        print('Error: Invalid local configuration or data file.', file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130

if __name__ == '__main__':
    raise SystemExit(main())
