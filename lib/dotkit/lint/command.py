import subprocess
import sys

from dotkit.lint import report
from dotkit.lint.comments import CommentLint
from dotkit.lint.commit import CommitLint
from dotkit.lint.compat import CompatLint
from dotkit.lint.complexity import ComplexityLint
from dotkit.lint.diff import Diff
from dotkit.lint.names import NameLint
from dotkit.lint.prose import ProseLint
from dotkit.lint.tests import TestLint

CODE_RULES = {
    "comments": lambda diff, args: CommentLint(diff),
    "compat": lambda diff, args: CompatLint(diff),
    "names": lambda diff, args: NameLint(diff, args.allow),
    "complexity": lambda diff, args: ComplexityLint(diff),
    "prose": lambda diff, args: ProseLint(prose_sources(diff, args)),
    "tests": lambda diff, args: TestLint(diff),
}


def add_lint(commands):
    lint = commands.add_parser("lint", help="Check the diff, or the given files, for one rule.")
    rules = lint.add_subparsers(dest="rule", required=True)
    for rule in CODE_RULES:
        parser = rules.add_parser(rule)
        parser.add_argument("paths", nargs="*", help="Check these whole files instead of the diff.")
        parser.add_argument("--base", help="Check the branch diff from this base, such as main.")
        parser.add_argument("--all", action="store_true", help="Check every tracked file.")
        if rule == "names":
            parser.add_argument("--allow", nargs="*", default=[], help="Names to accept.")
        if rule == "prose":
            parser.add_argument("--stdin", action="store_true", help="Read text from stdin.")
        parser.set_defaults(run=run_code_rule)
    commit = rules.add_parser("commit", help="Check a commit message.")
    commit.add_argument("--message", help="The message, or - to read it from stdin. Default: the message of --ref.")
    commit.add_argument("--ref", default="HEAD", help="Check the message of this commit.")
    commit.add_argument("--scopes", default="", help="Allowed scopes, comma separated.")
    commit.add_argument("--max-length", type=int, default=72, help="Longest subject. Use 80 for a pull request title.")
    commit.set_defaults(run=run_commit_rule)


def run_code_rule(args):
    diff = Diff(base=args.base, all_files=args.all, paths=args.paths)
    return report(CODE_RULES[args.rule](diff, args).findings())


def run_commit_rule(args):
    message = sys.stdin.read() if args.message == "-" else args.message
    if message is None:
        message = subprocess.run(["git", "log", "-1", "--format=%B", args.ref], capture_output=True, text=True).stdout
    scopes = [scope for scope in args.scopes.split(",") if scope]
    return report(CommitLint(message, scopes, args.max_length).findings())


def prose_sources(diff, args):
    if args.stdin:
        return [("stdin", sys.stdin.read().splitlines(), None)]
    return [(path, diff.file_lines(path), diff.changed[path]) for path in diff.paths((".md", ".txt"))]
