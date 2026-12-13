"""Claude Code hooks of the dot plugin. Each reads the hook input as JSON on stdin and prints its answer as JSON."""
from dotkit.hook.handback import handback_hook
from dotkit.hook.route import route_hook


def add_hook(commands, root):
    hook = commands.add_parser("hook", help="Run a Claude Code hook of the plugin. It reads the hook input on stdin.")
    kinds = hook.add_subparsers(dest="kind", required=True)
    route = kinds.add_parser("route", help="UserPromptSubmit: name the dot skill whose trigger words the prompt uses.")
    route.set_defaults(run=lambda args: route_hook(root))
    handback = kinds.add_parser("handback", help="Stop: stop a reply that gives the user a ! command to run after approval.")
    handback.set_defaults(run=lambda args: handback_hook())
