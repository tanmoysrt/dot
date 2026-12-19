"""Stop a reply that hands an approved command or step back to the user, by the act-on-approval principle."""
import dataclasses
import json
import re
import sys

from dotkit.sessions import read_entries

HANDED_COMMAND = re.compile(r"^\s*!\s?(\S.*)$", re.M)
CODE_BLOCK = re.compile(r"```[^\n]*\n(.*?)```", re.S)
# A ! command in inline code. `![alt](file.png)` is Markdown image syntax and `!=` is an operator, not commands.
INLINE_COMMAND = re.compile(r"(?<!`)`!\s?(?![\[=])([^`\n]+)`")
ASKED_FOR_COMMAND = re.compile(r"command|gimme|give me|guide|script|i will run|i'll run|query|how to|how do|tell me what", re.I)
# The hold-scope words: the user asked for an answer or a limit, not for a change.
HELD_SCOPE = re.compile(
    r"\b(do ?n.?t|no) (run|execute|fix|patch|modif|change|touch|do)|no modification|just (tell|asking|explain)|explain|wdyt|show the diff",
    re.I,
)
BLOCKED = re.compile(r"denied|AccessDenied|doesn't want to proceed|gave no verdict", re.I)
NEEDS_USER = re.compile(r"\bsudo\b|\blogin\b|\bauth\b|\bpasswd\b|\bssh-keygen\b|credentials")
# A step only the user can do: give a secret, sign in, or act in their own browser or account.
USER_ONLY_STEP = re.compile(
    r"\b(api key|access key|(?:api|access) token|secret|credential|(?:your|sudo)\s+password|host key|sign(?:ed)? in|log ?in|(?:browser|chrome) extension|enroll)"
    r"|i (?:don't|do not) have|i can(?:'t|not)",
    re.I,
)
# A reply that waits for the user to do a step and report back, such as "Tell me when you have done step 1".
HANDED_STEP = re.compile(
    r"tell me when you(?:'ve| have)? (?:done|run|finished)|when you have (?:done|run|finished)[^.\n]*, (?:tell|send|let)"
    r"|let me know when (?:it|you(?:'ve| have)?) (?:done|run|finish|complete)|\bthen tell me\b|send me the output"
    r"|^\W*your steps?\b|run the steps yourself|tell me \"?done\"?",
    re.I | re.M,
)
# A quote or inline code of two or more words is an example, not a step for the user. A one-word quote, such as "done",
# stays.
QUOTED = re.compile(r'"[^"\n]*"|“[^”\n]*”|`[^`\n]*`')
PARAGRAPH_BREAK = re.compile(r"\n\s*\n")
REASON = (
    "act-on-approval: this reply gives the user a command or a step to run. No tool call was blocked in this turn, and the "
    "user did not ask for the command. Run it yourself now. If you cannot, give the reason in one line, such as a missing key."
)


@dataclasses.dataclass
class Turn:
    prompt: str = ""
    reply: str = ""
    blocked: bool = False


def handback_hook():
    request = json.load(sys.stdin)
    if request.get("stop_hook_active") or not request.get("transcript_path"):
        return
    turn = last_turn(read_entries(request["transcript_path"]))
    reply = request.get("last_assistant_message") or turn.reply
    if hands_back(turn.prompt, reply, turn.blocked):
        print(json.dumps({"decision": "block", "reason": REASON}))


def hands_back(prompt, reply, blocked):
    """True when the reply asks the user to run a ! command or do a step that the agent could do itself."""
    if blocked or ASKED_FOR_COMMAND.search(prompt) or HELD_SCOPE.search(prompt):
        return False
    commands = [command for block in CODE_BLOCK.findall(reply) for command in HANDED_COMMAND.findall(block)]
    commands += INLINE_COMMAND.findall(CODE_BLOCK.sub(" ", reply))
    commands = [command for command in commands if command.strip()]
    if any(NEEDS_USER.search(command) for command in commands):
        return False
    if commands:
        return True
    paragraphs = PARAGRAPH_BREAK.split(CODE_BLOCK.sub(" ", reply))
    return any(handed_step(paragraph, previous) for previous, paragraph in zip([""] + paragraphs, paragraphs))


def handed_step(paragraph, previous):
    """True when the paragraph asks the user to do a step, and neither it nor the paragraph before it says that the step
    needs something only the user has."""
    if not HANDED_STEP.search(QUOTED.sub(drop_example, paragraph)):
        return False
    return not USER_ONLY_STEP.search(QUOTED.sub(" ", previous + "\n" + paragraph))


def drop_example(match):
    """Blank a quote of two or more words. Keep a one-word quote, which is often the reply the user should send."""
    return " " if " " in match.group(0) else match.group(0)


def last_turn(entries):
    """The last prompt that a person typed, the last reply text after it, and whether a tool call was blocked since."""
    turn = Turn()
    for entry in entries:
        if not entry.get("isMeta"):
            turn = add_entry(turn, entry.get("type"), (entry.get("message") or {}).get("content"))
    return turn


def add_entry(turn, kind, content):
    """A typed prompt starts a new turn. A tool result can mark the turn blocked. Assistant text is the reply so far."""
    if kind == "user":
        prompt = typed_prompt(content)
        if prompt:
            turn = Turn(prompt=prompt)
        turn.blocked = turn.blocked or was_blocked(content)
    elif kind == "assistant":
        turn.reply = reply_text(content) or turn.reply
    return turn


def typed_prompt(content):
    """The text a person typed. Tool results, system notices such as a task notification, and the summary after a
    compaction are not prompts."""
    if isinstance(content, list):
        if any(isinstance(part, dict) and part.get("type") == "tool_result" for part in content):
            return ""
        content = " ".join(part.get("text", "") for part in content if isinstance(part, dict) and part.get("type") == "text")
    text = (content or "").strip() if isinstance(content, str) else ""
    return "" if text.startswith(("<", "This session is being continued")) else text


def was_blocked(content):
    parts = content if isinstance(content, list) else []
    return any(
        isinstance(part, dict) and part.get("type") == "tool_result" and part.get("is_error") and BLOCKED.search(str(part.get("content"))[:300])
        for part in parts
    )


def reply_text(content):
    parts = content if isinstance(content, list) else []
    return "\n".join(part.get("text", "") for part in parts if isinstance(part, dict) and part.get("type") == "text").strip()
