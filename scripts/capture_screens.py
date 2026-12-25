"""Capture real demo-mode terminal screens as portable SVGs."""
import asyncio
from pathlib import Path
from jainam_cli.adapter import Adapter
from jainam_cli.core import Service
from jainam_cli.tui import Workspace
from textual.widgets import Input

async def capture():
    root = Path(__file__).resolve().parents[1] / 'docs/screenshots'
    root.mkdir(parents=True, exist_ok=True)
    app = Workspace(Service(Adapter(), demo=True))
    async with app.run_test(size=(120, 38)) as pilot:
        for pane, button in [('overview','profile'), ('markets','search'), ('portfolio','holdings'),
                             ('orders','orders-book'), ('diagnostics','doctor'), ('guide',None)]:
            app.action_workspace(pane)
            await pilot.pause(0.2)
            if pane == 'markets':
                app.query_one('#query', Input).value = 'DEMO'
            if button:
                await pilot.click('#' + button)
                await app.workers.wait_for_complete()
            await pilot.pause(0.2)
            screenshot = app.export_screenshot(title='Jainam CLI · Synthetic demo')
            (root / (pane + '.svg')).write_text('\n'.join(line.rstrip() for line in screenshot.splitlines()) + '\n', encoding='utf-8')

if __name__ == '__main__':
    asyncio.run(capture())
