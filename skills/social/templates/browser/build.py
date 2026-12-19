"""Write the HyperFrames project in video/: the captured frames as one screen video in a light browser window,
with a camera, a pointer, key badges and captions. Edit the settings below, then run: python3 build.py
"""
import html
import json
import pathlib
import re
import subprocess

URL_LABEL = "example.com/app/todo"   # the text in the window's address bar
VIEWPORT = (960, 510)                # the same as in capture.py
SKIP = 0                             # frames to drop at the start, such as a frame that shows private data
HOLD_FIRST = 1.0                     # extra seconds on the first frame: it is the thumbnail on X
OUTRO = 2.4                          # seconds after the last step: the closing caption needs 2 s or more
PROJECT = pathlib.Path("video")

# Each shot: the step it starts from, seconds before (-) or after (+) it, how long the move takes,
# and the point (x, y) in viewport px to put in the center at a zoom. Up to 1.28x the whole window width stays in view.
SHOTS = [
    ("search", -0.4, 0.9, (480, 215, 1.28)),
    ("open", -0.1, 0.9, (480, 330, 1.28)),
    ("end", 1.0, 1.0, (480, 255, 1.0)),
]
# Each caption: shown from a step, hidden at a step. Sentence case, no eyebrows.
CAPTIONS = [
    ("start", 0.2, "search", -0.2, "Filter and search"),
    ("search", 0.0, "confirm", 0.0, "Open the one you need"),
    ("end", 0.0, None, 0.0, "Your product name"),
]
KEYS = []                            # key badges, such as [("run", "Ctrl", "Enter")]: the step and its keys

WINDOW_LEFT, SCREEN_TOP, WINDOW_WIDTH, STAGE_CENTER = 210, 76, 1500, (960, 450)
FULL_WIDTH_ZOOM = 1920 / WINDOW_WIDTH
K = WINDOW_WIDTH / VIEWPORT[0]


def main():
    frames = json.loads(pathlib.Path("frames.json").read_text())
    events, points, clicks = load_events(frames)
    write_screen(frames)
    duration = round(events["end"] / 1000 + OUTRO, 2)
    page = pathlib.Path("template.html.in").read_text()
    replacements = {
        "__URL__": html.escape(URL_LABEL),
        "__SCREEN_HEIGHT__": str(round(VIEWPORT[1] * K)),
        "__DURATION__": str(duration),
        "__TIMELINE__": "\n      ".join(timeline(events, duration, points, clicks)),
        "__CAPTIONS__": captions_html(),
        "__KEYS__": keys_html(),
        "__RIPPLES__": ripples_html(points, clicks),
    }
    page = re.sub("|".join(map(re.escape, replacements)), lambda match: replacements[match.group(0)], page)
    (PROJECT / "index.html").write_text(page)
    for name, _, _, (_, _, zoom) in SHOTS:
        if zoom > FULL_WIDTH_ZOOM:
            print(f"Shot at {name} zooms {zoom}x: it cuts the window at the sides. Check that it frames the whole element.")
    print(f"Saved {PROJECT / 'index.html'} ({duration} s)")


def load_events(frames):
    """Step times in ms after SKIP and HOLD_FIRST, with a built-in "start" step at 0; the point of each step; the clicked steps."""
    skipped = sum(hold for _, hold in frames[:SKIP])
    captured = json.loads(pathlib.Path("events.json").read_text())
    times = {"start": 0}
    for name, event in captured.items():
        ms = max(0, event["ms"] - skipped)
        times[name] = ms + (HOLD_FIRST * 1000 if ms > 0 else 0)
    points = {name: event["point"] for name, event in captured.items() if event.get("point")}
    clicks = {name for name, event in captured.items() if event.get("click")}
    return times, points, clicks


def write_screen(frames):
    """One H.264 video from the frames, each held for its time, with the last frame held through the outro."""
    (PROJECT / "assets").mkdir(parents=True, exist_ok=True)
    kept = frames[SKIP:]
    if not kept:
        raise SystemExit(f"SKIP={SKIP} drops all {len(frames)} frames")
    concat_path = lambda name: str(pathlib.Path("frames", name).resolve()).replace("'", "'\\''")
    lines = []
    for index, (name, hold) in enumerate(kept):
        seconds = hold / 1000 + (HOLD_FIRST if index == 0 else 0)
        lines += [f"file '{concat_path(name)}'", f"duration {seconds}"]
    lines.append(f"file '{concat_path(kept[-1][0])}'")
    pathlib.Path("frames.txt").write_text("\n".join(lines) + "\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", "frames.txt",
                    "-vf", f"fps=30,tpad=stop_mode=clone:stop_duration={OUTRO + 1},format=yuv420p",
                    "-c:v", "libx264", "-crf", "12", str(PROJECT / "assets" / "screen.mp4")], check=True)


def timeline(events, duration, points, clicks):
    at = lambda name, offset: round(max(0, events[name] / 1000 + offset), 3) if name else duration
    lines = ['tl.fromTo("#window", { y: 24, scale: 0.985 }, { y: 0, scale: 1, duration: 0.9, ease: "power3.out" }, 0);',
             f'tl.set("#camera", {json.dumps(camera(VIEWPORT[0] / 2, VIEWPORT[1] / 2, 1.0))}, 0);']
    for name, offset, length, (x, y, zoom) in SHOTS:
        start = max(0, min(at(name, offset), round(duration - length, 3)))
        lines.append(f'tl.to("#camera", {{ ...{json.dumps(camera(x, y, zoom))}, duration: {length}, ease: "power2.inOut" }}, {start});')
    for number, (show, show_offset, hide, hide_offset, _) in enumerate(CAPTIONS):
        lines.append(f'tl.fromTo("#caption{number}", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, {at(show, show_offset)});')
        if hide:
            lines.append(f'tl.to("#caption{number}", {{ y: -10, opacity: 0, duration: 0.3, ease: "power2.in" }}, {at(hide, hide_offset)});')
    for number, (name, *_) in enumerate(KEYS):
        lines.append(f'tl.fromTo("#key{number}", {{ scale: 0.8, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)" }}, {at(name, -0.25)});')
        lines.append(f'tl.to("#key{number}", {{ opacity: 0, duration: 0.3 }}, {at(name, 0.85)});')
    return lines + pointer(at, duration, points, clicks)


def pointer(at, duration, points, clicks):
    """The pointer glides to each step with a point, and pulses with a ripple on each click."""
    lines, first, ripple_index = [], True, 0
    for name, point in points.items():
        x, y = canvas(*point)
        if first:
            lines.append(f'tl.fromTo("#pointer", {{ x: {round(x + 220)}, y: {round(y + 260)}, opacity: 0 }}, {{ x: {round(x)}, y: {round(y)}, opacity: 1, duration: 0.5, ease: "power2.inOut" }}, {at(name, -0.55)});')
            first = False
        else:
            lines.append(f'tl.to("#pointer", {{ x: {round(x)}, y: {round(y)}, duration: 0.5, ease: "power2.inOut" }}, {at(name, -0.55)});')
        if name in clicks:
            lines.append(f'tl.to("#pointer", {{ scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }}, {at(name, -0.04)});')
            lines.append(f'tl.set("#ripple{ripple_index}", {{ x: {round(x)}, y: {round(y)}, scale: 0.2, opacity: 0.5 }}, {at(name, -0.04)});')
            lines.append(f'tl.to("#ripple{ripple_index}", {{ scale: 1.6, opacity: 0, duration: 0.5, ease: "power2.out" }}, {at(name, -0.04)});')
            ripple_index += 1
    if points:
        lines.append(f'tl.to("#pointer", {{ opacity: 0, duration: 0.3 }}, {round(max(0, duration - 1.2), 3)});')
    return lines


def canvas(x, y):
    return WINDOW_LEFT + K * x, SCREEN_TOP + K * y


def camera(x, y, zoom):
    """The camera transform that puts the viewport point (x, y) in the center of the stage."""
    px, py = canvas(x, y)
    return {"x": round(STAGE_CENTER[0] - zoom * px, 1), "y": round(STAGE_CENTER[1] - zoom * py, 1), "scale": zoom}


def captions_html():
    return "".join(f'<div class="caption" id="caption{number}">{html.escape(text)}</div>' for number, (*_, text) in enumerate(CAPTIONS))


def keys_html():
    return "".join(f'<div class="key" id="key{number}">{"".join(f"<b>{html.escape(key)}</b>" for key in keys)}</div>' for number, (_, *keys) in enumerate(KEYS))


def ripples_html(points, clicks):
    clicked = [name for name in points if name in clicks]
    return "".join(f'<div class="ripple" id="ripple{number}"></div>' for number in range(len(clicked)))


if __name__ == "__main__":
    main()
