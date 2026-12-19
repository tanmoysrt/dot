"""Make social post images, videos and text: render HTML at post sizes, draft with Codex Luna, check facts with Codex Sol and
review as a reader with Antigravity (agy)."""
import datetime
import html
import os
import pathlib
import re
import shutil
import subprocess
import unicodedata
import webbrowser

from dotkit.review import TIMEOUT, UNAVAILABLE, CodexReview, codex_problem

# Page size in CSS pixels and the device scale. X shows 16:9 best. LinkedIn shows 4:5 best on phones.
SIZES = {"x": (1200, 675, 4 / 3), "linkedin": (1080, 1350, 1), "square": (1080, 1080, 1)}
# A phone shows a post image at about a third of its size. Text under 1/75 of the width is too small to read there.
MIN_TEXT_SHARE = 1 / 75
X_LIMIT = 280
X_URL_LENGTH = 23
LINKEDIN_FOLD = 140
LINKEDIN_LIMIT = 3000
# A link ends before trailing punctuation, as in "see example.com/a." where the dot ends the sentence.
# Scheme-less links require a common web TLD so dotted code names like main.go or os.path.join are not counted as links.
BARE_TLDS = "com|org|net|io|dev|me|ai|co|in|app|sh|gg|xyz|edu|gov|uk|de|fr|jp|ca|au|cloud|site|tech|page|so|to|ly|tv|cc|info|biz|run|build|tools|blog|news|fm"
URL = re.compile(
    rf"<LINK>|https?://(?:[a-z0-9-]+\.)+[a-z]{{2,}}(?:/\S*[^\s.,;:!?)]|/)?"
    rf"|(?<![/\w.-])(?:[a-z0-9-]+\.)+(?:{BARE_TLDS})(?=/|\b)(?:[/?]\S*[^\s.,;:!?)]|/)?",
    re.I,
)
HEADING = re.compile(r"^#*\s*(x|linkedin)\b[\w .-]*$", re.I)
MUSIC_FADE_IN, MUSIC_FADE_OUT = 0.6, 1.6
TITLE = re.compile(r"<title>(.*?)</title>", re.S)
GALLERY = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:Inter,sans-serif;background:#fafafa;margin:40px auto;color:#111;max-width:1000px}}
h2{{font-size:16px;margin:36px 0 10px;color:#555}}img,video{{width:100%;border:1px solid #e5e5e5;border-radius:8px;display:block}}
.posts{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.post{{background:#fff;border:1px solid #e5e5e5;border-radius:8px;padding:16px}}
pre{{white-space:pre-wrap;font:15px/1.5 Inter,sans-serif;margin:8px 0 0}}</style></head>
<body><h1>{title}</h1>{posts}{entries}</body></html>
"""
# X counts a character as 1 in these code point ranges and as 2 elsewhere, such as emoji and CJK.
X_LIGHT = ((0, 4351), (8192, 8205), (8208, 8223), (8242, 8247))

SEEK = """ms => {
  document.getAnimations().forEach(animation => { animation.pause(); animation.currentTime = ms })
  if (window.seek) return window.seek(ms)
}"""
# The last moment of the page: the end of its CSS animations, or window.duration for a page that draws with window.seek.
END = """() => Math.max(0, window.duration || 0,
  ...document.getAnimations().map(animation => animation.effect.getComputedTiming().endTime).filter(Number.isFinite))"""
SMALL_TEXT = """limit => {
  const small = []
  for (const node of document.querySelectorAll('body *')) {
    const own = [...node.childNodes].some(child => child.nodeType === 3 && child.textContent.trim())
    // Opacity 0 still counts: a video scene that fades in later is checked at second 0.
    if (!own || !node.checkVisibility({ visibilityProperty: true })) continue
    const size = parseFloat(getComputedStyle(node).fontSize)
    if (size < limit) small.push(`${size}px: ${node.textContent.trim().slice(0, 40)}`)
  }
  return small
}"""
WRITE_RUBRIC = """Write social media posts from the brief below. Output only the posts, each under its name, separated by a line with ---.
Use only the facts in the brief. Invent no number, date, price, customer, region or feature.
Line 1 is the hook: the problem, the number or the change. Then what changed, then why it matters, in short lines with a blank line between ideas.
Put the link and the handles at the end. Use no hashtags, emoji, hype words, exclamation marks or em dashes.
Give 3 different angles for X, each at most 280 characters with a URL counted as 23, unless the brief asks for a longer post.
Write a LinkedIn post only when the brief names LinkedIn. Then give it a first line under 140 characters.
Match the voice samples and follow the taste notes when the brief has them."""
CHECK_RUBRIC = """Check these social post files for factual errors. The brief lists the only facts that a post may state.
Read each post, each text in the HTML pages, and any code or config they show.
For each problem give: file, the wrong text, why it is wrong, the fix. Check that code and config are valid for the tool and version they name,
that each number has its unit, and that each diagram arrow and label is true. If there are no problems, say "No findings."
Do not edit files."""
READER_RUBRIC = """Review these social post files as a developer on X who does not know the author, the team or the product.
The brief is the first file. Judge each post, and each image or video page, on three points:
1. Engaging: line 1 makes a reader stop scrolling. It gives a number, a before and after, a surprise or a real problem.
2. Easy to understand: the reader gets the post and the image in one read. Flag jargon with no explanation, a number with
   no unit, a long sentence, and an image with more than one idea or more than about 12 words.
3. Correct: each claim and each number is in the brief.
In each page, also flag text cut at the frame edge, overlapping text, a logo shown more than once and small text above a title.
Follow the taste notes when they are given. For each problem give: file, the text, the problem, the fix.
Then rank the posts from best to worst, with one line each on why. If there are no problems, say "No findings." Do not edit files."""
AGY_MODEL = "gemini-4-neon-medium"


def add_social(commands):
    social = commands.add_parser("social", help="Render post images and videos, draft post text and check its facts.")
    actions = social.add_subparsers(dest="action", required=True)
    render = actions.add_parser("render", help="Render an HTML page to a PNG, or to an MP4 with --seconds.")
    render.add_argument("page")
    render.add_argument("out", help="A .png or .mp4 path.")
    render.add_argument("--size", choices=SIZES, default="x", help="x is 1600x900, linkedin is 1080x1350, square is 1080x1080.")
    render.add_argument("--seconds", type=float, default=6, help="Video length.")
    render.add_argument("--fps", type=int, default=30)
    render.add_argument("--at", type=float, help="For a PNG: the second of the animation to show.")
    render.set_defaults(run=lambda args: Renderer(args.size).render(args.page, args.out, args.seconds, args.fps, args.at))
    write = actions.add_parser("write", help="Draft post text from a brief with Codex Luna on high effort.")
    write.add_argument("brief", help="A Markdown file with the facts, the link, the handles and the image.")
    write.set_defaults(run=lambda args: write_posts(args.brief))
    check = actions.add_parser(
        "check", help="Check the facts with Codex Sol, then review as a reader with agy, or with Codex Luna when agy is missing.")
    check.add_argument("files", nargs="+", help="The brief first, then the posts and the HTML pages.")
    check.set_defaults(run=lambda args: check_post(args.files))
    gallery = actions.add_parser("gallery", help="Write index.html in a folder: the posts, then one entry for each concept to pick from.")
    gallery.add_argument("folder", help="The folder with the rendered .png and .mp4 files, and posts.md.")
    gallery.add_argument("--open", action="store_true", help="Open the page in the browser.")
    gallery.set_defaults(run=lambda args: write_gallery(pathlib.Path(args.folder), args.open))
    music = actions.add_parser("music", help="Put a music track under a video: cut to the video's length, faded in and out and leveled.")
    music.add_argument("video")
    music.add_argument("track")
    music.add_argument("out", help="The .mp4 path for the video with music.")
    music.add_argument("--start", type=float, default=0, help="The second of the track to start from, to skip its intro.")
    music.add_argument("--loudness", type=float, default=-18, help="Target loudness in LUFS.")
    music.set_defaults(run=lambda args: add_music(args.video, args.track, args.out, args.start, args.loudness))
    count = actions.add_parser("count", help="Count each post, separated by lines with ---, as X and LinkedIn count it.")
    count.add_argument("posts")
    count.set_defaults(run=lambda args: count_posts(pathlib.Path(args.posts).read_text()))


class Renderer:
    """Opens a page in headless Chromium at a post size, and saves a still or a frame-exact video."""

    def __init__(self, size):
        self.width, self.height, self.scale = SIZES[size]

    def render(self, page_path, out, seconds, fps, at):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise SystemExit("Install Playwright: pip install playwright && python3 -m playwright install chromium")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": self.width, "height": self.height}, device_scale_factor=self.scale)
            page.goto(pathlib.Path(page_path).resolve().as_uri())
            page.evaluate("document.fonts.ready")
            page.evaluate(SEEK, self.start_time(page, at, out.endswith(".mp4")))
            small = page.evaluate(SMALL_TEXT, self.width * MIN_TEXT_SHARE)
            if out.endswith(".mp4"):
                self.save_video(page, out, seconds, fps)
            else:
                page.screenshot(path=out)
            browser.close()
        print(f"Saved {out} ({round(self.width * self.scale)}x{round(self.height * self.scale)})")
        return report_small_text(small, self.width * MIN_TEXT_SHARE)

    def start_time(self, page, at, is_video):
        """The moment to check and to show in a still, in ms. A still with no --at shows the end, so a chart shows its bars."""
        if at is not None:
            return at * 1000
        return 0 if is_video else page.evaluate(END)

    def save_video(self, page, out, seconds, fps):
        if fps <= 0:
            raise SystemExit("--fps must be 1 or more")
        encoder = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out],
            stdin=subprocess.PIPE,
        )
        try:
            for frame in range(round(seconds * fps)):
                page.evaluate(SEEK, frame * 1000 / fps)
                encoder.stdin.write(page.screenshot(type="png"))
        except BaseException:
            encoder.kill()
            raise
        finally:
            try:
                encoder.stdin.close()
            except BrokenPipeError:
                pass
            encoder.wait()
        if encoder.returncode:
            raise SystemExit("ffmpeg could not encode the video")


def write_posts(brief_path):
    brief = pathlib.Path(brief_path).read_text() + personal_notes()
    return ask_codex("gpt-6-luna", "high", f"{WRITE_RUBRIC}\n\nBrief:\n{brief}")


def check_post(files):
    """Run both reviews, so a fact problem does not hide a reader problem. Fail when either fails."""
    facts = check_facts(files)
    reader = review_as_reader(files)
    return facts or reader


def check_facts(files):
    return ask_codex("gpt-6.1-sol", "medium", f"{CHECK_RUBRIC}\n\nThe brief is the first file. Files:\n{listed(files)}")


def review_as_reader(files):
    """A second model reads the post as a stranger would. agy gives a view from outside the Codex models that wrote it."""
    prompt = f"{READER_RUBRIC}{personal_notes()}\n\nThe brief is the first file. Files:\n{listed(files)}"
    if not shutil.which("agy"):
        print("agy is not installed, so Codex Luna does the reader review.")
        return ask_codex("gpt-6-luna", "medium", prompt)
    return ask_agy(prompt)


def count_posts(text):
    """Print the length of each post. Return 1 when a post is over the limit of its network.

    A post can start with a heading line, such as "X 2" or "LinkedIn", as Codex writes them. The heading names the network,
    and only that network's limits apply. A post with no heading gets the limits of both."""
    over = False
    for number, part in enumerate(part.strip() for part in re.split(r"^---$", text, flags=re.M) if part.strip()):
        network, post = split_heading(part)
        notes = limit_notes(post, network)
        over = over or any(note.startswith("over") for note in notes)
        label = f"{network or 'post'} {number + 1}"
        print(f"{label}: X {x_length(post)}/{X_LIMIT}, first line {len(post.splitlines()[0])}, total {len(post)}. {'; '.join(notes) or 'ok'}")
    return 1 if over else 0


def split_heading(part):
    """The network that the heading line names, x or linkedin, and the post without the heading."""
    first, _, rest = part.partition("\n")
    heading = HEADING.match(first.strip())
    if not heading or not rest.strip():
        return None, part
    return heading.group(1).lower(), rest.strip()


def limit_notes(post, network):
    """Each limit the post breaks on its network. A long first line is only a warning, because LinkedIn still posts it."""
    notes = []
    if network in (None, "x") and x_length(post) > X_LIMIT:
        notes.append(f"over the X limit of {X_LIMIT}")
    if network in (None, "linkedin") and len(post) > LINKEDIN_LIMIT:
        notes.append(f"over the LinkedIn limit of {LINKEDIN_LIMIT}")
    if network in (None, "linkedin") and len(post.splitlines()[0]) > LINKEDIN_FOLD:
        notes.append(f"first line longer than the LinkedIn fold of about {LINKEDIN_FOLD}")
    return notes


def write_gallery(folder, open_page):
    """One entry for each concept: its video when there is one, else its still. The caption is the page title."""
    media = {}
    for path in sorted(folder.glob("*.png")) + sorted(folder.glob("*.mp4")):
        media[path.stem] = path
    entries = "".join(gallery_entry(number + 1, path) for number, path in enumerate(media.values()))
    posts_path = folder / "posts.md"
    posts = gallery_posts(posts_path.read_text()) if posts_path.exists() else ""
    page = folder / "index.html"
    page.write_text(GALLERY.format(title=html.escape(folder.name), posts=posts, entries=entries))
    print(f"Saved {page}")
    if open_page:
        webbrowser.open(page.resolve().as_uri())
    return 0


def gallery_entry(number, path):
    source = path.with_suffix(".html")
    match = TITLE.search(source.read_text()) if source.exists() else None
    caption = html.escape(match.group(1).strip() if match else path.stem)
    name = html.escape(path.name)
    if path.suffix == ".mp4":
        return f'<h2>{number}. {caption}</h2><video src="{name}" autoplay loop muted controls></video>'
    return f'<h2>{number}. {caption}</h2><img src="{name}">'


def gallery_posts(text):
    cards = []
    for part in (part.strip() for part in re.split(r"^---$", text, flags=re.M) if part.strip()):
        network, post = split_heading(part)
        heading = part.splitlines()[0] if network else "Post"
        cards.append(f'<div class="post"><b>{html.escape(heading)}</b><pre>{html.escape(post)}</pre></div>')
    return f'<h2>Posts</h2><div class="posts">{"".join(cards)}</div>'


def add_music(video, track, out, start, loudness):
    """Cut the track to the video's length, fade it in and out, level it, and put it under the video."""
    seconds = media_seconds(video)
    fade_out = max(0, seconds - MUSIC_FADE_OUT)
    effects = f"afade=t=in:d={MUSIC_FADE_IN},afade=t=out:st={fade_out:.3f}:d={MUSIC_FADE_OUT},loudnorm=I={loudness}:TP=-1.5"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-ss", str(start), "-t", f"{seconds:.3f}", "-i", track,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", effects, "-c:a", "aac", "-b:a", "192k", "-t", f"{seconds:.3f}", out], check=True)
    print(f"Saved {out} ({seconds:.1f} s, music from {start:g} s of the track)")
    return 0


def media_seconds(path):
    probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]
    return float(subprocess.run(probe, capture_output=True, text=True, check=True).stdout)


def x_length(post):
    """The length X gives a post: each link counts as 23, and characters outside the light ranges count as 2."""
    post = unicodedata.normalize("NFC", post)
    without_links = URL.sub("", post)
    links = len(URL.findall(post))
    return links * X_URL_LENGTH + sum(1 if is_light(ord(char)) else 2 for char in without_links)


def is_light(code_point):
    return any(low <= code_point <= high for low, high in X_LIGHT)


def report_small_text(small, limit):
    if not small:
        return 0
    print(f"Text smaller than {limit:.0f} CSS px is hard to read on a phone. Make it larger:")
    for line in small[:20]:
        print(f"  {line}")
    return 1


def ask_codex(model, effort, prompt):
    problem = codex_problem()
    if problem:
        print(f"Codex did not run: {problem}. Tell the user. Do not write or check the post yourself.")
        return UNAVAILABLE
    return CodexReview(model, effort, ".tmp/social").ask(prompt)


def ask_agy(prompt):
    """Run agy once in its sandbox, so it can read the files but not change them. Save the answer in .tmp/social."""
    print(f"Reader review with agy ({AGY_MODEL}):")
    command = ["agy", "-p", prompt, "--model", AGY_MODEL, "--sandbox", "--print-timeout", f"{TIMEOUT}s"]
    try:
        finished = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIMEOUT + 60)
    except subprocess.TimeoutExpired:
        print(f"agy did not finish in {TIMEOUT // 60} minutes.")
        return 1
    streams = (finished.stdout, finished.stderr) if finished.returncode == 0 else (finished.stderr, finished.stdout)
    answer = "\n".join(stream.strip() for stream in streams if stream.strip())
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(".tmp/social", exist_ok=True)
    pathlib.Path(".tmp/social", f"{stamp}-{os.getpid()}-reader-{AGY_MODEL}.md").write_text(answer + "\n")
    print(answer)
    return finished.returncode


def personal_notes():
    """The user's voice samples and taste notes, from outside the repo, as text to add to a prompt."""
    notes = ""
    for title, name in (("Voice samples", "voice.md"), ("Taste notes", "taste.md")):
        path = config_path(name)
        if path.exists():
            notes += f"\n\n{title}:\n{path.read_text()}"
    return notes


def listed(files):
    return "\n".join(f"- {name}" for name in files)


def config_path(name):
    config = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return pathlib.Path(config, "dot", "social", name)
