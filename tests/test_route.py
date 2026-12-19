import atexit
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "lib"))

from dotkit.hook.route import Router, loaded_skills  # noqa: E402
from dotkit.hook.handback import REASON  # noqa: E402
from dotkit.hook.replay import RouteReplay  # noqa: E402
from dotkit.skill_audit.handbacks import HandbackScan  # noqa: E402
from dotkit.skill_audit.routes import RouteScan  # noqa: E402


def write_transcript(entries):
    file = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    file.write("\n".join(json.dumps(entry) for entry in entries))
    file.close()
    atexit.register(lambda path=file.name: os.path.exists(path) and os.unlink(path))
    return file.name


def prompt(uuid, text):
    return {"uuid": uuid, "type": "user", "message": {"role": "user", "content": text}}


def hint(uuid, text):
    return {"uuid": uuid, "type": "attachment", "attachment": {"type": "hook_additional_context", "hookEvent": "UserPromptSubmit", "content": [text]}}


def skill_call(uuid, skill):
    return {"uuid": uuid, "type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": skill}}]}}


class RouterTest(unittest.TestCase):
    router = Router(ROOT)

    def skills(self, text):
        return [name for name, _ in self.router.matches(text)]

    def test_words_between_trigger_words_still_match(self):
        self.assertEqual(self.skills("ok raise the pr please"), ["pr"])

    def test_negated_trigger_gives_no_hint(self):
        self.assertEqual([self.skills(text) for text in ("no mockup, change the css", "do not make a mockup", "raise no pr")], [[], [], []])

    def test_negation_in_an_earlier_clause_keeps_the_hint(self):
        self.assertEqual(self.skills("dont wait, raise pr"), ["pr"])

    def test_gap_does_not_cross_a_sentence_end(self):
        self.assertEqual(self.skills("write code. tests are optional"), [])

    def test_placeholder_matches_the_subject(self):
        self.assertEqual(self.skills("how does the fd store work"), ["how"])

    def test_new_triggers_route_to_their_skill(self):
        prompts = ("recall the cpu testing", "check https://github.com/frappe/atlas/actions/runs/5/job/6", "lets commit")
        self.assertEqual([self.skills(text) for text in prompts], [["recall"], ["pr-comments"], ["commit"]])

    def test_handover_file_path_is_not_a_handover_request(self):
        self.assertEqual(self.skills("read .tmp/handover/route-scale.md and continue from it"), [])

    def test_same_name_skill_from_another_source_is_not_the_dot_skill(self):
        built_in = write_transcript([skill_call("a", "simplify")])
        dot = write_transcript([skill_call("a", "dot:simplify")])

        self.assertEqual((loaded_skills(built_in), loaded_skills(dot)), (set(), {"simplify"}))

    def test_slash_name_inside_tool_result_is_not_loaded(self):
        tool_result = {"uuid": "r", "type": "user", "message": {"content": [{"type": "tool_result", "content": "<command-name>/dot:pr</command-name>"}]}}
        transcript = write_transcript([tool_result])
        self.assertEqual(loaded_skills(transcript), set())


class RouteScanTest(unittest.TestCase):
    def test_counts_hints_and_loads_in_the_same_turn_only(self):
        transcript = write_transcript([
            prompt("1", "raise pr"),
            hint("2", 'This prompt matches dot:pr ("raise pr"). Load it with the Skill tool.'),
            skill_call("3", "dot:pr"),
            prompt("4", "do a mockup"),
            hint("5", 'This prompt matches dot:mockup ("do a mockup"). Load it with the Skill tool.'),
            prompt("6", "never mind"),
            skill_call("7", "dot:mockup"),
            {"uuid": "8", "type": "user", "message": {"content": [{"type": "tool_result", "content": 'This prompt matches dot:pr ("raise pr"). Load'}]}},
        ])

        scan = RouteScan().scan([("claude", transcript)])

        self.assertEqual((dict(scan.hinted), dict(scan.loaded)), ({"pr": 1, "mockup": 1}, {"pr": 1}))


    def test_slash_command_ends_the_turn_of_the_hint(self):
        transcript = write_transcript([
            prompt("1", "do a mockup"),
            hint("2", 'This prompt matches dot:mockup ("do a mockup"). Load it with the Skill tool.'),
            prompt("3", "<command-name>/dot:how</command-name>"),
            skill_call("4", "dot:mockup"),
        ])

        self.assertEqual(dict(RouteScan().scan([("claude", transcript)]).loaded), {})

    def test_fork_load_counts_whichever_file_is_read_first(self):
        parent = [prompt("1", "raise pr"), hint("2", 'This prompt matches dot:pr ("raise pr"). Load it with the Skill tool.')]
        fork = write_transcript(parent + [skill_call("3", "dot:pr")])
        original = write_transcript(parent)

        counts = [RouteScan().scan([("claude", first), ("claude", second)]) for first, second in ((original, fork), (fork, original))]

        self.assertEqual([(dict(scan.hinted), dict(scan.loaded)) for scan in counts], [({"pr": 1}, {"pr": 1})] * 2)

class RouteReplayTest(unittest.TestCase):
    def test_compares_first_loads_and_lists_hints_with_no_load(self):
        transcript = write_transcript([
            prompt("1", "ok raise the pr please"), skill_call("2", "dot:pr"),
            prompt("3", "<command-name>/dot:how</command-name>"),
            prompt("5", "explain how the fd store works"), skill_call("6", "dot:how"),
            prompt("7", "now tidy the wording of it"), skill_call("8", "dot:prose"),
            prompt("9", "fix the conflict on the branch"),
        ])
        replay = RouteReplay(ROOT)

        replay.replay_session(transcript, set())

        self.assertEqual((replay.first_loads, replay.misses, replay.unanswered),
                         ({"same": 1, "other": 0, "none": 1}, [("prose", "now tidy the wording of it")],
                          [("pr-comments", "fix the conflict on the branch")]))


class HandbackScanTest(unittest.TestCase):
    def test_counts_only_its_own_stops_and_what_came_next(self):
        stop = {"type": "user", "isMeta": True, "message": {"role": "user", "content": f"Stop hook feedback:\n[dotkit hook handback]: {REASON}"}}
        other = {"type": "user", "isMeta": True, "message": {"role": "user", "content": "Stop hook feedback:\n[goal]: keep going"}}
        transcript = write_transcript([
            prompt("1", "fix it"), {**stop, "uuid": "2"}, skill_call("3", "dot:pr"), prompt("4", "thanks"),
            {**other, "uuid": "5"}, prompt("6", "next"),
        ])

        scan = HandbackScan().scan([("claude", transcript)])

        self.assertEqual((scan.stops, scan.ran_tool, scan.next_prompts), (1, 1, ["thanks"]))

    def test_multi_entry_assistant_turn_counts_tool_call_and_block_prompt(self):
        stop = {"uuid": "2", "type": "user", "isMeta": True, "message": {"role": "user", "content": f"Stop hook feedback:\n[dotkit hook handback]: {REASON}"}}
        thinking = {"uuid": "3", "type": "assistant", "message": {"content": [{"type": "text", "text": "Running now."}]}}
        block_prompt = {"uuid": "5", "type": "user", "message": {"role": "user", "content": [{"type": "text", "text": "great"}]}}
        transcript = write_transcript([prompt("1", "fix it"), stop, thinking, skill_call("4", "dot:pr"), block_prompt])

        scan = HandbackScan().scan([("claude", transcript)])

        self.assertEqual((scan.stops, scan.ran_tool, scan.replied_only, scan.next_prompts), (1, 1, 0, ["great"]))

if __name__ == "__main__":
    unittest.main()
