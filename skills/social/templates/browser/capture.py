"""Drive a real web app and save one frame for each visible change, how long to hold it, and where each step happens.

Run: python3 capture.py   (needs state.json, a signed-in browser session: see references/browser.md)
Writes frames/*.png, frames.json ([file, hold ms] for each frame) and events.json (the time and place of each step).
Edit URL, VIEWPORT and flow() for your feature. Stop before any button that changes data, such as Install, Delete or Save.
"""
import json
import pathlib

from playwright.sync_api import sync_playwright

URL = "http://localhost:8000/app/todo"
# The window in the video is 1500 px wide. A 960 px viewport shows 13 px UI text at about 20 px.
VIEWPORT = {"width": 960, "height": 510}
SCALE = 3          # pixel density, so the camera can zoom in and stay sharp
TYPE_MS = 32       # how long each typed letter shows
WAIT_MS = 70       # how long each frame shows while the app is busy


def flow(page, recorder):
    """The steps of the feature. Each step saves the frames it changes."""
    recorder.snap(900)
    recorder.click("filter", page.get_by_role("button", name="Filter"), hold=800)
    recorder.type("search", page.get_by_placeholder("Search"), "invoice", hold=600)
    recorder.click("open", page.get_by_text("Invoice", exact=False).first, hold=1500)
    recorder.point("confirm", page.get_by_role("button", name="Save"), hold=2200)   # move to it, do not click it


class Recorder:
    """Saves frames and step times. A step's time is the sum of the holds before it."""

    def __init__(self, page, folder="frames"):
        self.page, self.frames, self.events = page, [], {}
        self.folder = pathlib.Path(folder)
        self.folder.mkdir(exist_ok=True)
        for old in self.folder.glob("*.png"):
            old.unlink()

    def snap(self, hold):
        path = self.folder / f"{len(self.frames):04d}.png"
        self.page.screenshot(path=path)
        self.frames.append([path.name, hold])

    def mark(self, name, locator=None, click=False):
        point = None
        if locator is not None:
            box = locator.bounding_box()
            if box is None:
                raise RuntimeError(f"step {name!r}: element is not visible")
            point = [box["x"] + box["width"] / 2, box["y"] + box["height"] / 2]
        self.events[name] = {"ms": sum(hold for _, hold in self.frames), "point": point, "click": click}
        return point

    def click(self, name, locator, hold=900):
        point = self.mark(name, locator, click=True)
        self.page.mouse.click(*point)
        self.page.wait_for_timeout(500)
        self.snap(hold)

    def point(self, name, locator, hold=1500):
        self.page.mouse.move(*self.mark(name, locator))
        self.page.wait_for_timeout(300)
        self.snap(hold)

    def type(self, name, locator, text, hold=500):
        self.click(name, locator, hold=200)
        for letter in text:
            self.page.keyboard.type(letter)
            self.page.wait_for_timeout(20)
            self.snap(TYPE_MS)
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        self.snap(hold)

    def wait_for(self, name, text, hold=1800, seconds=6):
        """Save frames while the app works, until the text shows."""
        self.mark(name)
        for _ in range(int(seconds * 1000 / 120)):
            self.page.wait_for_timeout(120)
            self.snap(WAIT_MS)
            if self.page.get_by_text(text).count():
                break
        self.page.wait_for_timeout(300)
        self.snap(hold)

    def save(self):
        self.events["end"] = {"ms": sum(hold for _, hold in self.frames), "point": None, "click": False}
        pathlib.Path("frames.json").write_text(json.dumps(self.frames))
        pathlib.Path("events.json").write_text(json.dumps(self.events, indent=1))
        print(len(self.frames), "frames,", {name: event["ms"] for name, event in self.events.items()})


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE, storage_state="state.json")
        page = context.new_page()
        page.goto(URL)
        page.wait_for_load_state("networkidle")
        recorder = Recorder(page)
        flow(page, recorder)
        recorder.save()
        browser.close()
