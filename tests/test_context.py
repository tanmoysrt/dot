import contextlib
import io
import json
import os
import sys
import unittest
import unittest.mock

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.dirname(__file__))

from dotkit.hook import context  # noqa: E402
from dotkit.hook.route import loaded_skills  # noqa: E402
from test_route import hint, skill_call, write_transcript  # noqa: E402

COMPACTION = {"uuid": "c", "type": "system", "subtype": "compact_boundary", "content": "Conversation compacted"}


def run_hook(hook, request):
    with contextlib.redirect_stdout(io.StringIO()) as output, unittest.mock.patch.object(context.sys, "stdin", io.StringIO(json.dumps(request))):
        hook(ROOT)
    text = output.getvalue()
    return json.loads(text)["hookSpecificOutput"]["additionalContext"] if text else ""


class PrinciplesTest(unittest.TestCase):
    def test_first_dot_skill_adds_the_principles(self):
        transcript = write_transcript([skill_call("a", "dot:how")])
        added = run_hook(context.principles_hook, {"tool_input": {"skill": "dot:how"}, "transcript_path": transcript})
        self.assertIn("**act-on-approval**", added)

    def test_principles_come_once_until_a_compaction(self):
        before = write_transcript([hint("a", context.MARKER)])
        after = write_transcript([hint("a", context.MARKER), COMPACTION])
        request = {"tool_input": {"skill": "dot:pr"}}
        self.assertEqual(run_hook(context.principles_hook, {**request, "transcript_path": before}), "")
        self.assertIn(context.MARKER, run_hook(context.principles_hook, {**request, "transcript_path": after}))

    def test_other_skill_adds_nothing(self):
        transcript = write_transcript([])
        self.assertEqual(run_hook(context.principles_hook, {"tool_input": {"skill": "simplify"}, "transcript_path": transcript}), "")

    def test_slash_command_adds_the_principles(self):
        transcript = write_transcript([])
        request = {"hook_event_name": "UserPromptSubmit", "prompt": "/dot:pr raise it", "transcript_path": transcript}
        self.assertIn(context.MARKER, run_hook(context.principles_hook, request))


    def test_quoted_marker_in_a_message_does_not_count(self):
        transcript = write_transcript([{"uuid": "q", "type": "user", "message": {"role": "user", "content": context.MARKER}}])
        self.assertIn(context.MARKER, run_hook(context.principles_hook, {"tool_input": {"skill": "dot:pr"}, "transcript_path": transcript}))


class CompactTest(unittest.TestCase):
    def test_compaction_names_each_dot_skill_to_load_again(self):
        transcript = write_transcript([skill_call("a", "dot:figure-out"), skill_call("b", "simplify"), COMPACTION, skill_call("c", "dot:pr")])
        added = run_hook(context.compact_hook, {"source": "compact", "transcript_path": transcript})
        self.assertIn("This session used dot:figure-out, dot:pr.", added)
        self.assertIn(context.MARKER, added)

    def test_compaction_without_dot_skills_adds_nothing(self):
        transcript = write_transcript([skill_call("a", "simplify")])
        self.assertEqual(run_hook(context.compact_hook, {"source": "compact", "transcript_path": transcript}), "")

    def test_normal_start_adds_nothing(self):
        transcript = write_transcript([skill_call("a", "dot:pr")])
        self.assertEqual(run_hook(context.compact_hook, {"source": "startup", "transcript_path": transcript}), "")

    def test_message_that_names_compact_boundary_is_not_a_compaction(self):
        call = {"type": "tool_use", "name": "Grep", "input": {"pattern": "compact_boundary"}}
        message = {"uuid": "m", "type": "assistant", "message": {"content": [call]}}
        transcript = write_transcript([skill_call("a", "dot:pr"), message])
        self.assertEqual(loaded_skills(transcript), {"pr"})

    def test_route_hint_comes_back_after_a_compaction(self):
        transcript = write_transcript([skill_call("a", "dot:pr"), COMPACTION, skill_call("b", "dot:how")])
        self.assertEqual(loaded_skills(transcript), {"how"})


if __name__ == "__main__":
    unittest.main()
