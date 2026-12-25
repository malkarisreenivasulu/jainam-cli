"""Keyboard-first snapshot workspace. Network requests run outside the UI thread."""
from textual import work
from textual.binding import Binding
from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll
from textual.widgets import Header, Footer, TabbedContent, TabPane, Static, Input, Button, RichLog
from .cli import table_for
from .core import CLIError

class Workspace(App):
    CSS = """
    Screen { background: #0b1220; }
    #status { height: 3; padding: 1 2; background: #18263a; color: #73e0c1; }
    TabPane { padding: 1 2; }
    Horizontal { height: auto; }
    Input { margin: 1 0; }
    Button { margin: 0 1 1 0; }
    RichLog { min-height: 8; border: round #32465e; }
    .intro { margin-bottom: 1; }
    """
    BINDINGS = [('q', 'quit', 'Quit'), Binding('1', 'workspace("overview")', 'Overview', priority=True),
                Binding('2', 'workspace("markets")', 'Markets', priority=True), Binding('3', 'workspace("portfolio")', 'Portfolio', priority=True),
                Binding('4', 'workspace("orders")', 'Orders', priority=True), Binding('5', 'workspace("diagnostics")', 'Diagnostics', priority=True),
                Binding('6', 'workspace("guide")', 'Guide', priority=True)]

    def __init__(self, service):
        super().__init__()
        self.service = service
        self.title = service.adapter.name
        self.sub_title = 'DEMO · SYNTHETIC' if service.demo else 'BROKER · READ ONLY'

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static('DEMO / SYNTHETIC DATA' if self.service.demo else 'READ ONLY / SNAPSHOTS / FRESHNESS UNVERIFIED', id='status')
        with TabbedContent(id='workspaces'):
            with TabPane('1 Overview', id='overview'):
                yield Static('Your account at a glance. Choose a snapshot; nothing is fetched on startup.', classes='intro')
                with Horizontal():
                    yield Button('Profile', id='profile')
                    yield Button('Funds', id='funds')
                yield RichLog(id='overview-output', wrap=True)
            with TabPane('2 Markets', id='markets'):
                yield Static('Search instruments. XTS uses the broker API; Jainam searches your local contract JSON.', classes='intro')
                yield Input(placeholder='Search text, e.g. DEMO', id='query')
                yield Button('Search', id='search')
                yield Static('Quote/depth/history commands are available in the shell. See the command reference.')
                yield RichLog(id='markets-output', wrap=True)
            with TabPane('3 Portfolio', id='portfolio'):
                with Horizontal():
                    yield Button('Holdings', id='holdings')
                    yield Button('Positions', id='positions')
                yield RichLog(id='portfolio-output', wrap=True)
            with TabPane('4 Orders', id='orders'):
                yield Static('Read order and trade books. Order previews are local shell commands; submission is unavailable.', classes='intro')
                with Horizontal():
                    yield Button('Order book', id='orders-book')
                    yield Button('Trade book', id='trades')
                yield RichLog(id='orders-output', wrap=True)
            with TabPane('5 Diagnostics', id='diagnostics'):
                yield Button('Check local configuration', id='doctor')
                yield RichLog(id='diagnostics-output', wrap=True)
            with TabPane('6 Guide', id='guide'):
                with VerticalScroll():
                    yield Static('KEYBOARD\n1–6: switch workspace • Tab/Shift+Tab: move focus • Enter: activate • q: quit\n\n'
                                 'WORKFLOW\nExplore --demo first. Configure your own broker session in environment variables. '
                                 'Run doctor, then profile. All broker responses are snapshots. '
                                 'received_at is retrieval time, not exchange time.\n\n'
                                 'EXPORT\nUse --json holdings or --format csv holdings from the shell. '
                                 'See docs/SCREENS.md and docs/COMMANDS.md.\n\n'
                                 'LIMITATIONS\nNo streams, charts, option chain, order submission, GTT, IPO or mutual fund APIs. '
                                 'A broker acknowledgement never proves an order fill.')
        yield Footer()

    def check_action(self, action, parameters):
        if action == "workspace" and isinstance(self.focused, Input):
            return False
        return True

    def action_workspace(self, name):
        self.set_focus(None)
        self.query_one(TabbedContent).active = name

    def on_button_pressed(self, event):
        operation = {'orders-book': 'orders'}.get(event.button.id, event.button.id)
        pane = self.query_one(TabbedContent).active
        args = {'query': self.query_one('#query', Input).value} if operation == 'search' else {}
        if operation == 'search' and not args['query'].strip():
            self.query_one(f'#{pane}-output', RichLog).write('Enter a search query first.')
            return
        self.fetch(operation, pane, args)

    @work(thread=True, exclusive=True)
    def fetch(self, operation, pane, args):
        try:
            result = self.service.doctor() if operation == 'doctor' else self.service.run(operation, **args)
            self.call_from_thread(self.show_result, pane, result)
        except (CLIError, OSError, ValueError) as exc:
            message = str(exc) if isinstance(exc, CLIError) else 'Invalid local configuration or contract file.'
            self.call_from_thread(self.show_result, pane, {'error': message})

    def show_result(self, pane, result):
        output = self.query_one(f'#{pane}-output', RichLog)
        output.clear()
        if 'received_at' in result:
            output.write(f"{result['source']} / received {result['received_at']} / {result['freshness']}")
        output.write(table_for(result.get('data', result)))
        for warning in result.get('warnings', []):
            output.write('Warning: ' + warning)
