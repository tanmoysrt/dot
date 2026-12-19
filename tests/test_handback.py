import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "lib"))

from dotkit.hook.handback import hands_back  # noqa: E402
from dotkit.skill_audit.usage import classify  # noqa: E402


class HandsBackTest(unittest.TestCase):
    def test_step_handed_back_in_prose_is_stopped(self):
        reply = "Rollback is ready. Tell me when you have done step 1, and I will help you check the results."
        self.assertTrue(hands_back("update the proxy on all nodes", reply, blocked=False))

    def test_your_step_block_is_stopped(self):
        reply = "**Your step**\n```\nssh ubuntu@host nano ~/atlas-vm.toml\n```\nThen tell me \"done\"."
        self.assertTrue(hands_back("set up the new region", reply, blocked=False))

    def test_step_is_allowed_when_the_user_asked_for_a_script(self):
        reply = "Run it, then send me the output."
        self.assertFalse(hands_back("gimme the script and i will run", reply, blocked=False))

    def test_step_is_allowed_after_a_blocked_tool_call(self):
        self.assertFalse(hands_back("drop the cache", "Then tell me, and I will check it.", blocked=True))

    def test_step_text_inside_a_code_block_is_not_a_handback(self):
        reply = "The script prints this:\n```\necho 'then tell me'\n```"
        self.assertFalse(hands_back("check the script", reply, blocked=False))

    def test_quoted_step_phrase_is_an_example_not_a_handback(self):
        reply = 'The hook now stops replies such as "Tell me when you have done step 1" or "Your step".'
        self.assertFalse(hands_back("apply the changes", reply, blocked=False))

    def test_step_that_needs_a_secret_from_the_user_is_allowed(self):
        reply = "I don't have a Route53 key for this zone. Put the two values in that file, then tell me when it's done."
        self.assertFalse(hands_back("set up the region", reply, blocked=False))

    def test_host_key_reset_command_is_allowed(self):
        reply = "The host key changed. Run this:\n```\n! ssh-keygen -R 10.0.0.5\n```"
        self.assertFalse(hands_back("ssh to the host", reply, blocked=False))

    def test_code_word_token_does_not_excuse_a_step(self):
        reply = "The token parser is fixed.\n\nRun pytest and let me know when it finishes."
        self.assertTrue(hands_back("fix the parser", reply, blocked=False))

    def test_one_word_quote_is_still_a_step(self):
        self.assertTrue(hands_back("fix the parser", 'Run pytest and tell me "done".', blocked=False))

    def test_finished_work_that_names_your_step_is_not_a_handback(self):
        self.assertFalse(hands_back("do step 2", "I completed your step and checked the result.", blocked=False))

    def test_user_only_need_in_the_paragraph_before_the_step_is_allowed(self):
        reply = "I opened a tab. Type your sudo password there.\n\nWhen the script ends, tell me \"done\"."
        self.assertFalse(hands_back("check the pool", reply, blocked=False))

    def test_step_between_two_inline_code_spans_is_still_a_step(self):
        self.assertTrue(hands_back("fix the parser", "Run `pytest` and then tell me `done`.", blocked=False))

    def test_code_word_password_does_not_excuse_a_step(self):
        reply = 'The password validator is fixed.\n\nRun pytest and tell me "done".'
        self.assertTrue(hands_back("fix the validator", reply, blocked=False))

    def test_quoted_key_name_does_not_excuse_a_step(self):
        reply = 'The error no longer says "invalid API key".\n\nRun pytest and tell me "done".'
        self.assertTrue(hands_back("fix the error", reply, blocked=False))

    def test_markdown_image_syntax_in_inline_code_is_not_a_command(self):
        reply = "An image is `![alt](x.png)`, and `a != b` compares. Do you approve the set?"
        self.assertFalse(hands_back("define the components", reply, blocked=False))

    def test_inline_bang_command_is_still_stopped(self):
        self.assertTrue(hands_back("define the components", "Run `! npm install` to finish.", blocked=False))

    def test_hold_scope_at_start_of_prompt_is_allowed(self):
        self.assertFalse(hands_back("don't run it, show me the steps", "Run `! make build`.", blocked=False))
        self.assertFalse(hands_back("no change needed", 'Then tell me "done".', blocked=False))


class ClassifyTest(unittest.TestCase):
    def test_status_word_reverted_is_not_a_correction(self):
        self.assertIsNone(classify("reverted"))

    def test_request_to_revert_is_a_correction(self):
        self.assertEqual(classify("revert it"), "corrections")


if __name__ == "__main__":
    unittest.main()
