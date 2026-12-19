import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

PREVIEW_TITLE = "dot-preview"
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MARKDOWN = {".md", ".markdown"}
WAIT_FOR_KEY = 'printf "\\n  q or any key to close"; read -rsn1'


class Show:
    """Opens files in a kitty overlay or split pane, so the chat stays clean."""

    def __init__(self, split=False):
        self.split = split
        self.socket = kitty_socket()

    def file(self, path, page=1):
        path = Path(path).resolve()
        if not path.exists():
            raise SystemExit(f"{path}: no such file")
        return self.launch(viewer(path, page), str(path))

    def diff(self, git_args):
        if subprocess.run(["git", "diff", "--quiet", *git_args]).returncode == 0:
            print("no changes to show")
            return 0
        tool = 'difftool.dot-kitten.cmd=kitten diff "$LOCAL" "$REMOTE"'
        command = f"git -c {shlex.quote(tool)} difftool --tool=dot-kitten --no-prompt --dir-diff " + shlex.join(git_args)
        return self.launch(command, "git diff " + " ".join(git_args))

    def compare(self, left, right):
        return self.launch(f"kitten diff {shlex.quote(left)} {shlex.quote(right)}", f"{left} {right}")

    def edit(self, path):
        """Blocks until the user closes the editor, so the agent reads the file after the edit."""
        return self.launch(f"hx {shlex.quote(str(Path(path).resolve()))}", path, wait=True)

    def close(self):
        if self.socket:
            self.kitty("close-window", "--match", f"title:{PREVIEW_TITLE}", check=False)

    def launch(self, command, label, wait=False):
        if not self.socket:
            print(f"kitty is not running. Open it yourself: {label}")
            return 3
        if self.split:
            self.close()
            placement = ["--type=window", "--location=vsplit", "--keep-focus", "--title", PREVIEW_TITLE]
        else:
            placement = ["--type=overlay", "--title", PREVIEW_TITLE]
        window = self.kitty("launch", *placement, "--cwd", os.getcwd(), "bash", "-c", command).strip()
        if wait:
            self.wait_closed(window)
            print(f"closed: {label}")
        else:
            print(f"shown in kitty {'split' if self.split else 'overlay'}: {label}")
        return 0

    def wait_closed(self, window):
        while self.kitty("ls", "--match", f"id:{window}", check=False):
            time.sleep(1)

    def kitty(self, *args, check=True):
        reply = subprocess.run(["kitty", "@", "--to", self.socket, *args], capture_output=True, text=True)
        if check and reply.returncode:
            raise SystemExit(reply.stderr.strip())
        return reply.stdout if reply.returncode == 0 else ""


def viewer(path, page):
    quoted = shlex.quote(str(path))
    suffix = path.suffix.lower()
    if suffix in IMAGES:
        return f"kitten icat --align center {quoted}; {WAIT_FOR_KEY}"
    if suffix == ".svg":
        png = path.with_suffix(".png")
        if not png.exists():
            raise SystemExit(f"{path}: kitty cannot draw SVG, and {png.name} is not next to it")
        return viewer(png, page)
    if suffix == ".pdf":
        folder = Path(tempfile.mkdtemp(prefix="dot-show-"))
        image = folder / "page"
        try:
            subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", str(page), "-l", str(page), "-singlefile", str(path), str(image)], check=True)
        except BaseException:
            shutil.rmtree(folder, ignore_errors=True)
            raise
        return f"kitten icat --align center {shlex.quote(str(image))}.png; {WAIT_FOR_KEY}; rm -rf {shlex.quote(str(folder))}"
    if suffix in MARKDOWN and shutil.which("glow"):
        return f"glow --pager {quoted}"
    return f"bat --paging=always --style=numbers,header {quoted}"


def kitty_socket():
    if os.environ.get("KITTY_LISTEN_ON"):
        return os.environ["KITTY_LISTEN_ON"]
    if not shutil.which("ss"):
        return None
    match = re.search(r"@kitty-\d+", subprocess.run(["ss", "-xl"], capture_output=True, text=True).stdout)
    return f"unix:{match.group()}" if match else None
