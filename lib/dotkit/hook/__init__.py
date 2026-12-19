"""Claude Code hooks of the dot plugin. Each reads the hook input as JSON on stdin and prints its answer as JSON."""
from dotkit.hook.context import compact_hook, principles_hook
from dotkit.hook.handback import handback_hook
from dotkit.hook.replay import RouteReplay
from dotkit.hook.route import route_hook


def add_hook(commands, root):
    hook = commands.add_parser("hook", help="Run a Claude Code hook of the plugin. It reads the hook input on stdin.")
    kinds = hook.add_subparsers(dest="kind", required=True)
    route = kinds.add_parser("route", help="UserPromptSubmit: name the dot skill whose trigger words the prompt uses.")
    route.set_defaults(run=lambda args: route_hook(root))
    handback = kinds.add_parser("handback", help="Stop: stop a reply that gives the user a ! command to run after approval.")
    handback.set_defaults(run=lambda args: handback_hook())
    principles = kinds.add_parser("principles", help="PostToolUse and UserPromptSubmit: add principles.md when a dot skill starts.")
    principles.set_defaults(run=lambda args: principles_hook(root))
    compact = kinds.add_parser("compact", help="SessionStart: after a compaction, name the dot skills to load again and add principles.md.")
    compact.set_defaults(run=lambda args: compact_hook(root))
    replay = kinds.add_parser("replay", help="Replay past Claude Code prompts through the route hook, and compare with the skills the agent loaded.")
    replay.add_argument("--days", type=int, default=30, help="Look back this many days.")
    replay.add_argument("--show", type=int, default=10, help="List this many misses and hints with no load.")
    replay.set_defaults(run=lambda args: RouteReplay(root).replay_days(args.days, args.show))
