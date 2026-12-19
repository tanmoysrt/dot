"""Build and check artifact pages with the Node kit in skills/artifact/kit: MDX in, one self-contained HTML page out."""
import pathlib
import shutil
import subprocess

KIT = pathlib.Path(__file__).resolve().parents[2] / "skills" / "artifact" / "kit"


def add_artifact(commands):
    artifact = commands.add_parser("artifact", help="Build or check an MDX page with the artifact kit.")
    actions = artifact.add_subparsers(dest="action", required=True)
    build = actions.add_parser("build", help="Build one self-contained HTML page from an MDX file.")
    build.add_argument("source", help="The MDX file.")
    build.add_argument("-o", "--out", help="The HTML file to write. Default: the source name with .html.")
    build.add_argument("--crumb", action="append", default=[], help="A top bar link as 'label=url'. Give it once for each link.")
    build.set_defaults(run=build_page)
    check = actions.add_parser("check", help="Check an MDX file against the kit rules.")
    check.add_argument("source")
    check.set_defaults(run=lambda args: run_kit(["check", args.source]))


def build_page(args):
    command = ["build", args.source]
    if args.out:
        command += ["-o", args.out]
    for crumb in args.crumb:
        command += ["--crumb", crumb]
    return run_kit(command)


def run_kit(arguments):
    if not shutil.which("node"):
        print("Node.js is not installed. The artifact kit needs Node 20 or later.")
        return 1
    if not (KIT / "node_modules").is_dir():
        print(f"Installing the artifact kit packages in {KIT}")
        installed = subprocess.run(["npm", "ci", "--no-audit", "--no-fund", "--loglevel=error"], cwd=KIT)
        if installed.returncode:
            return installed.returncode
    return subprocess.run(["node", str(KIT / "build.mjs"), *arguments]).returncode
