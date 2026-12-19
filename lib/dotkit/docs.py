"""Take stock of a Markdown docs tree and find drift: broken links and anchors, orphan pages, paragraphs repeated in
two pages and lines that narrate history."""
import collections
import os
import re
import urllib.parse

from dotkit.lint import Finding

ENTRY_PAGES = ("README.md", "index.md")
SKIPPED_FOLDERS = {"node_modules", ".git", ".tmp", "vendor", "dist", "build"}
# An inline link. The target can hold one level of parentheses, such as guide_(linux).md.
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(<?((?:[^()\s<>]|\([^()\s]*\))+)>?(?:\s+\"[^\"]*\")?\)")
REFERENCE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?")
INLINE_CODE = re.compile(r"(`+).*?\1")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
# A scheme such as https: or mailto:, or a site route such as /api/. Neither is a file in the tree.
EXTERNAL = re.compile(r"^([a-z][a-z0-9+.-]*:|/)", re.I)
HTML_ANCHOR = re.compile(r"<a\s+(?:name|id)=\"([^\"]+)\"", re.I)
# Only phrases that narrate a change. Single words that also have a current-state meaning are left out.
HISTORY = re.compile(
    r"\b(was changed|we (?:changed|added|fixed|removed|replaced)|now uses|the new (?:implementation|flow|approach)"
    r"|initially|has been (?:changed|replaced|updated|moved|removed)|going forward|as of (?:v?\d+(?:\.\d+)*|now))\b", re.I)
SHINGLE = 8
MIN_WORDS = 25
REPEAT_SHARE = 0.6
PLACES_SHOWN = 3


def add_docs(commands):
    docs = commands.add_parser("docs", help="Check a Markdown docs tree for broken links, orphan pages, repeated paragraphs and history notes.")
    docs.add_argument("folder", nargs="?", default="docs", help="The docs folder. Default: docs.")
    docs.add_argument("--list", action="store_true", help="Also list each page with its lines and the pages that link to it.")
    docs.set_defaults(run=lambda args: DocsTree(args.folder).report(args.list))


class DocsTree:
    """All Markdown pages under one folder. A link to a folder opens its README.md or index.md."""

    def __init__(self, folder):
        self.folder = os.path.normpath(folder)
        self.pages = {path: Page(path) for path in map(os.path.normpath, markdown_files(self.folder))}

    def report(self, show_list=False):
        if not self.pages:
            print(f"No Markdown pages in {self.folder}")
            return 1
        inbound = self.inbound_links()
        if show_list:
            self.print_list(inbound)
        findings = [*self.read_findings(), *self.link_findings(), *self.orphan_findings(inbound), *self.repeat_findings(), *self.history_findings()]
        for finding in findings:
            print(finding)
        problems = [finding for finding in findings if finding.rule != "history"]
        lines = sum(page.line_count for page in self.pages.values())
        print(f"{len(self.pages)} pages, {lines} lines, {len(problems)} problems, {len(findings) - len(problems)} history lines to check")
        return 1 if problems else 0

    def read_findings(self):
        for page in self.pages.values():
            if page.read_error:
                yield Finding(page.path, 0, "unreadable", page.read_error)

    def link_findings(self):
        for page in self.pages.values():
            for number, target in page.links:
                problem = self.link_problem(page, target)
                if problem:
                    yield Finding(page.path, number, *problem)

    def orphan_findings(self, inbound):
        for path in self.pages:
            if not inbound[path] and not self.is_root_entry(path):
                yield Finding(path, 0, "orphan", "no Markdown page links to it. Check the site navigation too")

    def repeat_findings(self):
        """One finding for each group of paragraphs in different pages that share most of their 8-word windows."""
        paragraphs = [(page.path, number, windows) for page in self.pages.values() for number, windows in page.paragraph_windows()]
        groups = collections.defaultdict(list)
        joined = join_repeats(paragraphs)
        for index in range(len(paragraphs)):
            groups[joined.root(index)].append(paragraphs[index][:2])
        for places in groups.values():
            if len({path for path, _ in places}) > 1:
                first, *others = sorted(places)
                yield Finding(first[0], first[1], "repeated", f"same paragraph as {describe_places(others)}, keep one and link to it")

    def history_findings(self):
        for page in self.pages.values():
            for number, text in page.prose_lines():
                match = HISTORY.search(text)
                if match:
                    yield Finding(page.path, number, "history", f"\"{match.group(0)}\": check that it describes the system now")

    def link_problem(self, page, target):
        """The rule and message for a broken link, or None. External links are not checked."""
        if EXTERNAL.match(target):
            return None
        path_part, anchor = split_target(target)
        resolved = self.resolve(page, path_part) if path_part else page.path
        if resolved is None:
            return "broken-link", f"{target}: no such file"
        if anchor and resolved in self.pages and anchor not in self.pages[resolved].anchors:
            return "broken-anchor", f"{target}: no such heading in {resolved}"
        return None

    def resolve(self, page, path_part):
        candidate = os.path.normpath(os.path.join(os.path.dirname(page.path), path_part))
        if os.path.isdir(candidate):
            return next(
                (os.path.normpath(os.path.join(candidate, name)) for name in ENTRY_PAGES if os.path.normpath(os.path.join(candidate, name)) in self.pages),
                candidate,
            )
        return candidate if os.path.exists(candidate) else None

    def inbound_links(self):
        inbound = collections.Counter()
        for page in self.pages.values():
            paths = {split_target(target)[0] for _, target in page.links if not EXTERNAL.match(target)}
            targets = {self.resolve(page, path_part) for path_part in paths if path_part}
            for target in targets - {page.path, None}:
                inbound[target] += 1
        return inbound

    def is_root_entry(self, path):
        return os.path.normpath(os.path.dirname(path) or ".") == self.folder and os.path.basename(path) in ENTRY_PAGES

    def print_list(self, inbound):
        print(f"{'lines':>6} {'linked from':>11}  page")
        for path, page in sorted(self.pages.items()):
            print(f"{page.line_count:>6} {inbound[path]:>11}  {path}")


class Page:
    """One Markdown file: its links, heading anchors and prose, with code blocks left out."""

    def __init__(self, path):
        self.path = path
        self.read_error = None
        try:
            with open(path, errors="replace") as file:
                self.lines = file.read().splitlines()
        except OSError as error:
            self.read_error, self.lines = error.strerror or str(error), []
        self.line_count = len(self.lines)
        self.anchors = heading_anchors(self.prose_lines())
        self.links = [(number, target) for number, text in self.prose_lines() for target in link_targets(text)]

    def prose_lines(self):
        """(line number, text) outside fenced code. A fence closes only on the same marker, at least as long."""
        fence = None
        for number, text in enumerate(self.lines, 1):
            marker = FENCE.match(text)
            if marker and (fence is None or (marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence))):
                fence = None if fence else marker.group(1)
                continue
            if fence is None:
                yield number, text

    def paragraph_windows(self):
        """(first line, set of 8-word windows) for each paragraph of 25 words or more."""
        for number, text in self.paragraphs():
            words = re.findall(r"[a-z0-9]+", text.lower())
            if len(words) >= MIN_WORDS:
                yield number, {" ".join(words[index:index + SHINGLE]) for index in range(len(words) - SHINGLE + 1)}

    def paragraphs(self):
        start, block = None, []
        for number, text in [*self.prose_lines(), (self.line_count + 1, "")]:
            if text.strip() and not re.match(r"\s*(#|\||<)", text):
                start = start or number
                block.append(text.strip())
            elif block:
                yield start, " ".join(block)
                start, block = None, []


class Groups:
    """Union-find over paragraph indexes, so a paragraph repeated in many pages makes one finding."""

    def __init__(self, size):
        self.parents = list(range(size))

    def root(self, index):
        while self.parents[index] != index:
            self.parents[index] = self.parents[self.parents[index]]
            index = self.parents[index]
        return index

    def join(self, first, second):
        self.parents[self.root(first)] = self.root(second)


def join_repeats(paragraphs):
    owners = collections.defaultdict(set)
    for index, (_, _, windows) in enumerate(paragraphs):
        for window in windows:
            owners[window].add(index)
    groups = Groups(len(paragraphs))
    for index, (path, _, windows) in enumerate(paragraphs):
        shared = collections.Counter(other for window in windows for other in owners[window] if paragraphs[other][0] != path)
        for other, count in shared.items():
            if count / min(len(windows), len(paragraphs[other][2])) >= REPEAT_SHARE:
                groups.join(index, other)
    return groups


def describe_places(places):
    shown = ", ".join(f"{path}:{number}" for path, number in places[:PLACES_SHOWN])
    return shown + (f" and {len(places) - PLACES_SHOWN} more" if len(places) > PLACES_SHOWN else "")


def link_targets(text):
    """Inline and reference link targets on one line. Text in inline code is not a link."""
    text = INLINE_CODE.sub("", text)
    reference = REFERENCE.match(text)
    return [match.group(1) for match in LINK.finditer(text)] + ([reference.group(1)] if reference else [])


def split_target(target):
    """The decoded path and anchor of a link target, such as user%20guide.md#setup."""
    path_part, _, anchor = target.partition("#")
    return urllib.parse.unquote(path_part.partition("?")[0]), urllib.parse.unquote(anchor)


def heading_anchors(lines):
    """GitHub anchors from the shown heading text. A repeated anchor gets the first free -1, -2 suffix. A custom {#id} counts too."""
    anchors = set()
    for _, text in lines:
        anchors.update(HTML_ANCHOR.findall(text))
        heading = re.match(r"\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$", text)
        if not heading:
            continue
        custom = re.search(r"\s*\{#([\w-]+)\}$", heading.group(1))
        if custom:
            anchors.add(custom.group(1))
        anchors.add(free_anchor(heading_slug(heading.group(1)[:custom.start()] if custom else heading.group(1)), anchors))
    return anchors


def heading_slug(heading):
    shown = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    shown = re.sub(r"<[^>]+>|[`*]|(?<!\w)_+|_+(?!\w)", "", shown)
    return re.sub(r"[^\w\- ]", "", shown.strip().lower()).replace(" ", "-")


def free_anchor(slug, anchors):
    candidate, suffix = slug, 1
    while candidate in anchors:
        candidate, suffix = f"{slug}-{suffix}", suffix + 1
    return candidate


def markdown_files(folder):
    for root, folders, files in os.walk(folder):
        folders[:] = sorted(name for name in folders if name not in SKIPPED_FOLDERS and not name.startswith("."))
        yield from (os.path.join(root, name) for name in sorted(files) if name.endswith(".md"))
