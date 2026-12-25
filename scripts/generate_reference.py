"""Regenerate the help section without changing the hand-written command guide."""
from pathlib import Path
from jainam_cli.cli import parser
p = parser()
parts = [p.format_help()]
for action in p._actions:
    if hasattr(action, 'choices') and isinstance(action.choices, dict):
        parts.extend(sub.format_help() for sub in action.choices.values())
path = Path(__file__).resolve().parents[1] / 'docs/COMMANDS.md'
prefix = path.read_text().split('<!-- GENERATED -->')[0]
path.write_text(prefix + '<!-- GENERATED -->\n\n' + '\n'.join('```text\n' + text + '```\n' for text in parts))
