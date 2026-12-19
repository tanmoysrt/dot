import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))

from dotkit.docs import DocsTree  # noqa: E402

REPEATED = ("The runtime shim watches each VM process with a pidfd and marks the VM as stopped when the process exits, "
            "so the control plane sees the exit within one second and starts the recovery job for that VM.")


class DocsTreeTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def write(self, name, text):
        path = os.path.join(self.folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as file:
            file.write(text)

    def findings(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            DocsTree(self.folder).report()
        return [line.split("  ")[:2] for line in output.getvalue().splitlines()[:-1]]

    def test_link_to_renamed_heading_is_broken(self):
        self.write("index.md", "# Docs\n\n[Restore](vm.md#restore-a-vm) [Stop](vm.md#stop-a-vm) [Drain](vm.md#drain)\n")
        self.write("vm.md", "# VM\n\n## Restore a snapshot\n\n## Stop a VM\n\n## How do I drain a host? {#drain}\n")

        self.assertEqual(self.findings(), [[os.path.join(self.folder, "index.md") + ":3", "broken-anchor"]])

    def test_only_unlinked_pages_below_the_root_entry_are_orphans(self):
        self.write("README.md", "# Docs\n\n[Networking](networking/)\n")
        self.write("networking/index.md", "# Networking\n")
        self.write("networking/old-flow.md", "# Old flow\n")

        self.assertEqual(self.findings(), [[os.path.join(self.folder, "networking", "old-flow.md"), "orphan"]])

    def test_paragraph_in_two_pages_is_reported_once_with_both_places(self):
        self.write("index.md", "# Docs\n\n[A](a.md) [B](b.md)\n")
        self.write("a.md", f"# A\n\n{REPEATED}\n")
        self.write("b.md", f"# B\n\nIntro line.\n\n{REPEATED}\n")

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            DocsTree(self.folder).report()
        repeats = [line for line in output.getvalue().splitlines() if "repeated" in line]
        self.assertEqual(repeats, [f"{self.folder}/a.md:3  repeated  same paragraph as {self.folder}/b.md:5, keep one and link to it"])


    def test_root_readme_is_not_an_orphan_when_the_folder_is_the_current_one(self):
        self.write("README.md", "# Docs\n\n[Guide](guide.md)\n")
        self.write("guide.md", "# Guide\n")
        previous = os.getcwd()
        os.chdir(self.folder)
        try:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                DocsTree(".").report()
        finally:
            os.chdir(previous)

        self.assertEqual(output.getvalue().splitlines(), ["2 pages, 4 lines, 0 problems, 0 history lines to check"])

    def test_parent_directory_link_to_root_checks_anchors_when_folder_is_dot(self):
        self.write("README.md", "# Docs\n\n[Nested](sub/page.md)\n")
        self.write("sub/page.md", "# Page\n\n[Home](../#missing)\n")
        previous = os.getcwd()
        os.chdir(self.folder)
        try:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                DocsTree(".").report()
        finally:
            os.chdir(previous)

        self.assertIn("broken-anchor", output.getvalue())

    def test_paragraph_in_three_pages_is_one_finding(self):
        self.write("index.md", "# Docs\n\n[A](a.md) [B](b.md) [C](c.md)\n")
        for name in ("a", "b", "c"):
            self.write(f"{name}.md", f"# {name}\n\n{REPEATED}\n")

        self.assertEqual(self.findings(), [[os.path.join(self.folder, "a.md") + ":3", "repeated"]])

    def test_link_forms_resolve_and_code_is_not_a_link(self):
        self.write("index.md", "# Docs\n\n[Guide][guide] and [Space](user%20guide.md) and `[x](missing.md)`\n\n"
                   "````md\n```\n[y](missing.md)\n```\n````\n\n[guide]: guide.md#setup\n")
        self.write("guide.md", "# Guide\n\n## _Setup_\n")
        self.write("user guide.md", "# User guide\n")

        self.assertEqual(self.findings(), [])

if __name__ == "__main__":
    unittest.main()
