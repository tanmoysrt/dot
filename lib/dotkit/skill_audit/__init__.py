"""Audit installed skills against past sessions: what is used, unused, too big or followed by corrections."""
import os
import time

from dotkit.sessions import TOOLS, session_cwd, session_files
from dotkit.skill_audit.inventory import installed_skills
from dotkit.skill_audit.report import print_report, save, verdicts
from dotkit.skill_audit.handbacks import HandbackScan
from dotkit.skill_audit.routes import RouteScan
from dotkit.skill_audit.usage import UsageScan


def add_skill_audit(commands):
    audit = commands.add_parser("skill-audit", help="Score installed Claude Code, Codex and pi skills against past sessions.")
    audit.add_argument("--days", type=int, default=30, help="Look back this many days.")
    audit.add_argument("--tool", choices=TOOLS, help="Count sessions of one tool only.")
    audit.add_argument("--all", action="store_true", help="Also list skills that need no action.")
    audit.add_argument("--json", default=".tmp/skill-audit.json", help="Where to save the full data.")
    audit.set_defaults(run=run_audit)


def run_audit(args):
    """With --tool, only that tool's skills are judged: the other tools have no scanned sessions to judge them by."""
    tools = [args.tool] if args.tool else TOOLS
    files = session_files(args.days, tools)
    skills = [skill for skill in installed_skills({session_cwd(path) for _, path in files} - {""}) if skill.tool in tools]
    scan = UsageScan(skills, since=time.time() - args.days * 86400)
    uses = scan.scan(files)
    rows = verdicts(skills, uses, scan.sessions)
    print_report(rows, scan.sessions, args.days, args.all)
    os.makedirs(os.path.dirname(args.json) or ".", exist_ok=True)
    save(rows, scan.sessions, args.days, args.json)
    if "claude" in tools:
        RouteScan().scan(files).report()
        HandbackScan().scan(files).report()
