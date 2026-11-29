import os

from dotkit.tla.graph import StateGraph
from dotkit.tla.run import TlaModel
from dotkit.tla.scaffold import Scaffold


def add_tla(commands):
    tla = commands.add_parser("tla", help="Check a TLA+ or PlusCal model, chart it, and scaffold property tests.")
    actions = tla.add_subparsers(dest="action", required=True)

    check = actions.add_parser("check", help="Translate PlusCal, run TLC, save the result and the state graph.")
    check.add_argument("spec", help="The .tla file.")
    check.add_argument("--config", help="The .cfg file. Default: next to the spec.")
    check.add_argument("--workers", default="auto")
    check.set_defaults(run=lambda args: TlaModel(args.spec, args.config).check(args.workers))

    chart = actions.add_parser("chart", help="Draw the checked state graph as an ASCII state chart.")
    chart.add_argument("spec")
    chart.add_argument("--view", nargs="*", help="Variables that define a chart state. Default: pc, or all variables.")
    chart.add_argument("--direction", default="TB", choices=["TB", "LR"])
    chart.set_defaults(run=lambda args: StateGraph(output_of(args.spec)).chart(args.view, args.direction))

    scaffold = actions.add_parser("scaffold", help="Write property tests with one rule for each action seen by TLC.")
    scaffold.add_argument("spec")
    scaffold.add_argument("--lang", choices=["py", "go"], default="py")
    scaffold.set_defaults(run=lambda args: Scaffold(module_of(args.spec), output_of(args.spec), args.lang).write())


def module_of(spec):
    return os.path.splitext(os.path.basename(spec))[0]


def output_of(spec):
    return os.path.abspath(os.path.join(".tmp", "tla", module_of(spec)))
