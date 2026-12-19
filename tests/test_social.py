import contextlib
import io
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))

from unittest import mock

from dotkit import social
from dotkit.social import Renderer, add_music, count_posts, media_seconds, write_gallery, x_length

try:
    import playwright  # noqa: F401
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


class ReaderReviewTest(unittest.TestCase):
    def test_codex_luna_reviews_when_agy_is_missing(self):
        with mock.patch.object(social.shutil, "which", return_value=None), \
                mock.patch.object(social, "ask_codex", return_value=0) as ask_codex, \
                contextlib.redirect_stdout(io.StringIO()):
            social.review_as_reader(["brief.md", "posts.md"])
        self.assertEqual(ask_codex.call_args.args[:2], ("gpt-6-luna", "medium"))

    def test_prompt_carries_the_taste_notes(self):
        with tempfile.TemporaryDirectory() as config:
            notes = pathlib.Path(config, "dot", "social")
            notes.mkdir(parents=True)
            (notes / "taste.md").write_text("one chart, no eyebrow")
            with mock.patch.dict(social.os.environ, {"XDG_CONFIG_HOME": config}):
                self.assertIn("Taste notes:\none chart, no eyebrow", social.personal_notes())


class CountTest(unittest.TestCase):
    def test_link_counts_as_23_and_emoji_as_2(self):
        self.assertEqual(x_length("Try it: frappe.io/products/some/long/path"), len("Try it: ") + 23)
        self.assertEqual(x_length("ok \U0001F680"), 5)
        self.assertEqual(x_length("See frappe.io/products."), len("See .") + 23)
        self.assertEqual(x_length("https://example.com/"), 23)
        code = "Edit main.go, server.json, and os.path.join"
        self.assertEqual(x_length(code), len(code))

    def test_post_over_the_x_limit_fails(self):
        posts = "short post\n---\n" + "word " * 60
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(count_posts(posts), 1)
        self.assertIn("post 2: X 299/280", output.getvalue())

    def test_heading_picks_the_network(self):
        linkedin = "LinkedIn\n" + "word " * 100
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(count_posts(linkedin + "\n---\nX 2\nshort post"), 0)
        self.assertIn("linkedin 1: X 499/280", output.getvalue())
        self.assertIn("x 2: X 10/280, first line 10, total 10. ok", output.getvalue())



class GalleryTest(unittest.TestCase):
    def test_one_entry_per_concept_with_escaped_text(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for name in ("chart.png", "chart.mp4", "code.png"):
                root.joinpath(name).write_bytes(b"")
            root.joinpath("code.html").write_text("<title>Code card: a < b</title>")
            root.joinpath("posts.md").write_text("X 1\nTry it: <LINK>\n---\nLinkedIn\nLonger post")
            with contextlib.redirect_stdout(io.StringIO()):
                write_gallery(root, False)
            page = root.joinpath("index.html").read_text()
        self.assertIn('<h2>1. chart</h2><video src="chart.mp4"', page)
        self.assertNotIn('src="chart.png"', page)
        self.assertIn("<h2>2. Code card: a &lt; b</h2>", page)
        self.assertIn("Try it: &lt;LINK&gt;", page)
        self.assertIn("<b>LinkedIn</b>", page)

@unittest.skipUnless(HAS_PLAYWRIGHT, "playwright is not installed")
class RenderTest(unittest.TestCase):
    def test_small_label_on_linkedin_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text('<h1 style="font-size:80px">Big title</h1><p style="font-size:13px">FLIGHT</p><p style="display:none;font-size:9px">hidden</p><p style="visibility:hidden;font-size:9px">hidden</p>')
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(Renderer("linkedin").render(str(page), f"{folder}/out.png", 0, 30, None), 1)
            self.assertIn("13px: FLIGHT", output.getvalue())
            self.assertNotIn("hidden", output.getvalue())
            self.assertTrue(pathlib.Path(folder, "out.png").exists())

    def test_still_shows_the_end_of_the_animation(self):
        from playwright.sync_api import sync_playwright
        with tempfile.TemporaryDirectory() as folder, sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            path = pathlib.Path(folder, "chart.html")
            path.write_text('<style>@keyframes grow { from { width: 0 } } .bar { width: 90%; animation: grow 1.2s .5s both }</style><div class="bar">9.2</div>')
            page.goto(path.as_uri())
            renderer = Renderer("x")
            self.assertEqual(renderer.start_time(page, None, False), 1700)
            self.assertEqual(renderer.start_time(page, None, True), 0)
            self.assertEqual(renderer.start_time(page, 3, False), 3000)
            page.evaluate("window.duration = 8000")
            self.assertEqual(renderer.start_time(page, None, False), 8000)
            browser.close()

    def test_render_waits_for_an_async_seek(self):
        # The label shows only after the promise resolves: a render that does not wait misses it.
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder, "page.html")
            page.write_text("""<p id="label" style="font-size:12px"></p><script>
window.duration = 1000
window.seek = (ms) => new Promise(done => setTimeout(() => { label.textContent = 'late'; done() }, 100))
</script>""")
            with contextlib.redirect_stdout(io.StringIO()) as output:
                Renderer("x").render(str(page), f"{folder}/out.png", 0, 30, None)
            self.assertIn("12px: late", output.getvalue())



@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class MusicTest(unittest.TestCase):
    def test_track_is_cut_to_the_video(self):
        with tempfile.TemporaryDirectory() as folder:
            video, track, out = (f"{folder}/{name}" for name in ("video.mp4", "track.wav", "out.mp4"))
            make = ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi"]
            subprocess.run(make + ["-i", "color=white:s=320x180:d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", video], check=True)
            subprocess.run(make + ["-i", "sine=frequency=440:duration=20", track], check=True)
            with contextlib.redirect_stdout(io.StringIO()):
                add_music(video, track, out, 5, -18)
            streams = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.split()
            self.assertEqual(sorted(streams), ["audio", "video"])
            self.assertAlmostEqual(media_seconds(out), 3, delta=0.15)

if __name__ == "__main__":
    unittest.main()
