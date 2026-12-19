import pathlib
import shutil
import subprocess
import unittest

KIT = pathlib.Path(__file__).resolve().parents[1] / "skills" / "artifact" / "kit"


class ArtifactKitTest(unittest.TestCase):
    def test_kit_node_tests_pass(self):
        """Runs the Node tests of the artifact kit. They need Node and the kit packages (npm ci in the kit)."""
        if not shutil.which("node") or not (KIT / "node_modules").is_dir():
            self.skipTest("Node or the artifact kit packages are not installed")
        tests = sorted(str(path) for path in (KIT / "test").glob("*.test.mjs"))
        result = subprocess.run(["node", "--test", *tests], cwd=KIT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout[-3000:] + result.stderr[-2000:])
