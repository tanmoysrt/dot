import argparse
import sys

from dotkit.bench import Benchmark
from dotkit.benchmark import add_benchmark
from dotkit.chart.command import draw_chart
from dotkit.docs import add_docs
from dotkit.doctype import Layout
from dotkit.erd import Diagram
from dotkit.hook import add_hook
from dotkit.lint.command import add_lint
from dotkit.log import AppendLog
from dotkit import pull
from dotkit.recall import add_recall
from dotkit.review import CodexReview
from dotkit.rollout import add_rollout
from dotkit.scratch import exclude_scratch
from dotkit.skill_audit import add_skill_audit
from dotkit.show import Show
from dotkit.artifact import add_artifact
from dotkit.social import add_social
from dotkit.tla.command import add_tla
from dotkit.skills import SkillIndex
from dotkit.why import History


def main(root):
    parser = argparse.ArgumentParser(prog="dotkit", description="Deterministic checks for the dot skills.")
    commands = parser.add_subparsers(dest="command", required=True)

    index = commands.add_parser("index", help="List the skills. Exit 1 when a skill or a link is broken.")
    index.set_defaults(run=lambda args: SkillIndex(root).report())

    exclude = commands.add_parser("exclude-tmp", help="Add .tmp/ to .git/info/exclude of the current repo, so scratch files stay out of git.")
    exclude.set_defaults(run=lambda args: exclude_scratch())

    log = commands.add_parser("log", help="Append to, or show, an append-only work log in ./.tmp/logs.")
    log.add_argument("name", help="Log name, such as the bug or task slug.")
    log.add_argument("entry", nargs="?", help="Text to append. Without it, print the log.")
    log.add_argument("--kind", default="note", help="hypothesis, test, result, change, decision or note.")
    log.set_defaults(run=lambda args: AppendLog(args.name).run(args.entry, args.kind))

    why = commands.add_parser("why", help="Commits and pull requests behind a file or a line range.")
    why.add_argument("target", help="path, path:line or path:start-end")
    why.add_argument("--limit", type=int, default=15)
    why.set_defaults(run=lambda args: History(args.target, args.limit).report())

    doctype = commands.add_parser("doctype", help="Draw a DocType form as ASCII and check its balance.")
    doctype.add_argument("path", help="The DocType JSON file.")
    doctype.add_argument("--doc", help="A record as JSON, such as from /api/resource/<DocType>/<name>.")
    doctype.set_defaults(run=lambda args: Layout(args.path, args.doc).report())

    erd = commands.add_parser("erd", help="ASCII ERD of Frappe DocTypes.")
    erd.add_argument("paths", nargs="+", help="DocType JSON files or app folders.")
    erd.add_argument("--only", nargs="*", default=[], help="Keep only these DocType names.")
    erd.set_defaults(run=lambda args: Diagram(args.paths, set(args.only)).report())

    bench = commands.add_parser("bench", help="Time a command and compare it with the first run, the baseline.")
    bench.add_argument("name", help="Benchmark name, such as the task slug.")
    bench.add_argument("--label", default="run", help="What changed in this run.")
    bench.add_argument("--runs", type=positive, default=10)
    bench.add_argument("--warmup", type=non_negative, default=1)
    bench.set_defaults(run=lambda args: Benchmark(args.name).run(args.label, command, args.runs, args.warmup))
    bench.epilog = "Put the command after --. Without a command, print the results."

    add_lint(commands)
    add_tla(commands)

    chart = commands.add_parser("chart", help="Draw a Mermaid stateDiagram-v2 file as an ASCII state chart.")
    chart.add_argument("path", help="The .mmd file, or - for stdin.")
    chart.add_argument("--direction", default="TB", choices=["TB", "LR"])
    chart.add_argument("--json", action="store_true", help="Print the layout in pixels for an HTML or image renderer.")
    chart.set_defaults(run=lambda args: draw_chart(args.path, args.direction, args.json))

    pr = commands.add_parser("pr", help="Review threads, checks and merge state of a pull request.").add_subparsers(dest="action", required=True)
    threads = pr.add_parser("threads", help="List open review threads and the bot confidence score.")
    threads.add_argument("number", help="Pull request number or link.")
    threads.add_argument("--all", action="store_true", help="Show resolved threads too.")
    threads.set_defaults(run=lambda args: pull.PullRequest(args.number).threads(args.all))
    status = pr.add_parser("status", help="Merge state and each failed check with the end of its log. Exit 1 when red or in conflict.")
    status.add_argument("number", help="Pull request number or link.")
    status.set_defaults(run=lambda args: pull.PullRequest(args.number).status())
    reply = pr.add_parser("reply", help="Reply in a review thread.")
    reply.add_argument("thread")
    reply.add_argument("body")
    reply.set_defaults(run=lambda args: pull.reply(args.thread, args.body))
    resolve = pr.add_parser("resolve", help="Resolve a review thread.")
    resolve.add_argument("thread")
    resolve.set_defaults(run=lambda args: pull.resolve(args.thread))

    review = commands.add_parser("review", help="Ask Codex for a second review. Skips with exit code 3 when Codex cannot run.")
    review.add_argument("--base", help="Review the branch diff from this base.")
    review.add_argument("--commit", help="Review one commit.")
    review.add_argument("--pr", help="Review a pull request by number or link, without a checkout.")
    review.add_argument("--rules", nargs="+", help="Repo rule files that the review applies.")
    review.add_argument("--text", nargs="+", help="Review the text of these files. The default model is then gpt-6-luna.")
    review.add_argument("--model")
    review.add_argument("--effort", default="medium")
    review.add_argument("--focus", help="What to look at most.")
    review.set_defaults(run=lambda args: CodexReview(args.model or ("gpt-6-luna" if args.text else "gpt-6.1-sol"), args.effort).review(
        args.base, args.commit, args.focus, args.pr, args.text, args.rules))

    add_show(commands, lambda: command)
    add_rollout(commands)
    add_recall(commands)
    add_skill_audit(commands)
    add_hook(commands, root)
    add_benchmark(commands)
    add_docs(commands)
    add_artifact(commands)
    add_social(commands)

    argv, command = split_command(sys.argv[1:])
    args = parser.parse_args(argv)
    return args.run(args) or 0


def add_show(commands, git_args):
    show = commands.add_parser("show", help="Show a file in a kitty overlay, or a split pane with --split. Exit 3 without kitty.")
    show.add_argument("paths", nargs="*", help="A file to show, or two files to compare side by side.")
    show.add_argument("--split", action="store_true", help="Show in a pane on the right, not over the chat.")
    show.add_argument("--page", type=int, default=1, help="The PDF page to show.")
    show.add_argument("--diff", action="store_true", help="Show the git diff side by side. Put git diff arguments after --.")
    show.add_argument("--edit", action="store_true", help="Open the file in hx and wait until the user closes it.")
    show.add_argument("--close", action="store_true", help="Close the split pane.")
    show.set_defaults(run=lambda args: run_show(args, git_args()))


def run_show(args, git_args):
    show = Show(args.split)
    if args.close:
        return show.close()
    if args.diff:
        return show.diff(git_args)
    if args.edit:
        if len(args.paths) != 1:
            raise SystemExit("--edit takes one file")
        return show.edit(args.paths[0])
    if len(args.paths) == 2:
        return show.compare(*args.paths)
    if len(args.paths) == 1:
        return show.file(args.paths[0], args.page)
    raise SystemExit("give one file, two files to compare, --diff or --close")


def split_command(argv):
    """Split `dotkit bench ... -- cmd` and `dotkit show --diff -- git-args` at `--`."""
    if "--" not in argv or not argv:
        return argv, []
    index = argv.index("--")
    head = argv[:index]
    if head and (head[0] == "bench" or (head[0] == "show" and "--diff" in head)):
        return head, argv[index + 1 :]
    return argv, []


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def non_negative(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return number
