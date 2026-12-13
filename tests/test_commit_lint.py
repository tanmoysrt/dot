import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))

from dotkit.lint.commit import CommitLint


def attribution_lines(message):
    return [finding.number for finding in CommitLint(message, []).findings() if finding.rule == "attribution"]


class AttributionTest(unittest.TestCase):
    def test_normal_words_in_a_subject_pass(self):
        for subject in (
            "feat(skills): Add a terminal session to the social skill",
            "fix(dotkit): Read Claude and Codex session files",
        ):
            self.assertEqual(attribution_lines(subject), [], subject)

    def test_attribution_lines_fail(self):
        for line in (
            "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>",
            "🤖 Generated with [Claude Code](https://claude.com/claude-code)",
            "Generated with Codex",
            "🤖 Claude Code",
            "Claude-Session: 2785fa09",
            "https://claude.ai/code/session_01abc",
        ):
            self.assertEqual(attribution_lines(f"fix(dotkit): Fix it\n\n{line}"), [3], line)


if __name__ == "__main__":
    unittest.main()
