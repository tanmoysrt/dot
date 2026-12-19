import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))

from dotkit.chart.canvas import Canvas  # noqa: E402
from dotkit.chart.model import StateChart  # noqa: E402
from dotkit.cli import split_command  # noqa: E402
from dotkit.condition import Condition  # noqa: E402
from dotkit.doctype_field import fit  # noqa: E402
from dotkit.lint.diff import parse_diff  # noqa: E402
from dotkit.lint.prose import ProseLint  # noqa: E402
from dotkit.skill_audit.inventory import frontmatter, short_folder  # noqa: E402
from dotkit.tla.graph import parse_state, unescape  # noqa: E402
from dotkit.tla.scaffold import read_invariants  # noqa: E402


class LintAndToolsTest(unittest.TestCase):
    def test_prose_lint_allows_markdown_images(self):
        findings = list(ProseLint([("doc.md", ["![diagram](diagram.png)"], None)]).findings())
        self.assertEqual(findings, [])

    def test_parse_diff_does_not_treat_added_plus_lines_as_file_headers(self):
        diff = "\n".join([
            "diff --git a/a.py b/a.py",
            "--- a/a.py",
            "+++ b/a.py",
            "@@ -1,0 +1,2 @@",
            "+++ comment",
            "+x = 1",
            "@@ -5,0 +7,1 @@",
            "+y = 2",
        ])
        self.assertEqual(parse_diff(diff), {"a.py": {1, 2, 7}})

    def test_split_command_keeps_double_dash_for_other_subcommands(self):
        self.assertEqual(split_command(["log", "task", "--", "-note"]), (["log", "task", "--", "-note"], []))
        self.assertEqual(split_command(["bench", "x", "--", "echo", "hi"]), (["bench", "x"], ["echo", "hi"]))
        self.assertEqual(split_command(["show", "--diff", "--", "HEAD~1"]), (["show", "--diff"], ["HEAD~1"]))

    def test_condition_keeps_js_bang_precedence_and_negative_numbers(self):
        self.assertIs(Condition("eval:!doc.name == false").holds({"name": ""}), False)
        self.assertIs(Condition("eval:doc.a == !doc.b").holds({"a": True, "b": False}), True)
        self.assertIs(Condition("eval:doc.qty < -1").holds({"qty": -2}), True)

    def test_fit_handles_widths_under_three(self):
        self.assertEqual(fit("abcdef", 2), "ab")
        self.assertEqual(fit("abcdef", 0), "")

    def test_empty_canvas_returns_empty_text(self):
        self.assertEqual(Canvas(StateChart(), "TB").text(), "")

    def test_tla_unescape_and_multiline_state(self):
        self.assertEqual(unescape(r'\\n\"a\"\nb'), '\\n"a"\nb')
        state = parse_state("/\\ a = [x |-> 1,\n    y |-> 2]\n/\\ b = 3")
        self.assertEqual(state, {"a": "[x |-> 1, y |-> 2]", "b": "3"})

    def test_read_invariants_stops_at_check_deadlock_and_ignores_comments(self):
        with tempfile.TemporaryDirectory() as folder:
            config_path = os.path.join(folder, "Spec.cfg")
            with open(config_path, "w") as file:
                file.write("INVARIANT\n  TypeOK \\* comment\n  \\* ignored\nCHECK_DEADLOCK FALSE\n")
            self.assertEqual(read_invariants(config_path), ["TypeOK"])

    def test_frontmatter_keeps_multiline_values_across_blank_lines_and_requires_closing(self):
        with tempfile.TemporaryDirectory() as folder:
            valid = os.path.join(folder, "valid.md")
            with open(valid, "w") as file:
                file.write("---\ndescription: |\n  line one\n\n  line two\n---\nbody\n")
            unclosed = os.path.join(folder, "unclosed.md")
            with open(unclosed, "w") as file:
                file.write("---\nname: broken\n")
            self.assertEqual(frontmatter(valid), {"description": "line one line two"})
            self.assertEqual(frontmatter(unclosed), {})

    def test_short_folder_only_replaces_leading_home(self):
        self.assertEqual(short_folder("/var/root/skills/my-skill"), "/var/root/skills")


if __name__ == "__main__":
    unittest.main()
