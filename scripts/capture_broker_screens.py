"""Capture broker-backed terminal screens with account values hidden.

Uses environment-provided sessions; never creates or persists credentials.
"""
import argparse
import asyncio
from pathlib import Path
from jainam_cli.adapter import Adapter, JainamService
from jainam_cli.core import Service
from jainam_cli.tui import Workspace
from textual.widgets import Input, Static


def hide_account_values(value):
    if isinstance(value, dict):
        return {key: hide_account_values(item) for key, item in value.items()}
    if isinstance(value, list):
        return [hide_account_values(item) for item in value]
    return '[private]'


class ScreenshotService:
    def __init__(self, service):
        self.service = service
        self.adapter = service.adapter
        self.demo = False

    def run(self, operation, **args):
        result = self.service.run(operation, **args)
        if operation in {'profile', 'funds', 'holdings', 'positions', 'orders', 'trades'}:
            result = dict(result)
            result['data'] = hide_account_values(result['data'])
            result['warnings'] = result['warnings'] + ['Account values hidden for this public screenshot.']
        return result

    def doctor(self):
        return self.service.doctor()


async def capture(output, query, account=False):
    output.mkdir(parents=True, exist_ok=True)
    service = ScreenshotService(JainamService(Adapter()))
    app = Workspace(service)
    views = [('markets', 'search'), ('diagnostics', 'doctor')]
    if account:
        views = [('overview', 'profile'), ('markets', 'search'), ('portfolio', 'holdings'),
                 ('orders', 'orders-book'), ('diagnostics', 'doctor')]
    async with app.run_test(size=(140, 40)) as pilot:
        app.sub_title = 'BROKER / ACCOUNT VALUES HIDDEN'
        app.query_one('#status', Static).update('READ ONLY / BROKER SOURCES / ACCOUNT VALUES HIDDEN / FRESHNESS UNVERIFIED')
        for pane, button in views:
            app.action_workspace(pane)
            await pilot.pause(0.2)
            if pane == 'markets':
                app.query_one('#query', Input).value = query
            await pilot.click('#' + button)
            await app.workers.wait_for_complete()
            await pilot.pause(0.2)
            screenshot = app.export_screenshot(title=Adapter.name + ' · Broker connection')
            (output / (pane + '.svg')).write_text('\n'.join(line.rstrip() for line in screenshot.splitlines()) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('docs/screenshots/broker'))
    parser.add_argument('--query', default='RELIANCE')
    parser.add_argument('--account', action='store_true', help='Also query account screens; scalar values are masked')
    args = parser.parse_args()
    asyncio.run(capture(args.output, args.query, args.account))


if __name__ == '__main__':
    main()
