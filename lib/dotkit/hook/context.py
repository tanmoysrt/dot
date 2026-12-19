"""Keep the dot rules in the context: add principles.md once after a dot skill loads, and after a compaction name the dot
skills to load again. A skill links principles.md, but 31 of 74 sessions with a dot skill never read it."""
import json
import os
import sys

from dotkit.hook.route import is_compaction, parse, skill_names

MARKER = "dot principles: the shared rules of every dot skill. Apply each rule by its name. They stay in force for the whole session."


def principles_hook(root):
    """PostToolUse on Skill, and UserPromptSubmit for a /dot: command: when a dot skill starts for the first time in the
    session, or since a compaction, add the rules."""
    request = json.load(sys.stdin)
    if starts_dot_skill(request):
        print_context(request.get("hook_event_name", "PostToolUse"), principles_once(root, request.get("transcript_path")))


def starts_dot_skill(request):
    skill = (request.get("tool_input") or {}).get("skill") or ""
    return skill.startswith("dot:") or (request.get("prompt") or "").lstrip().startswith("/dot:")


def compact_hook(root):
    """SessionStart after a compaction: the skill text and the rules are gone from the context, so give the rules again
    and name each dot skill the session loaded, to load again."""
    request = json.load(sys.stdin)
    if request.get("source") != "compact":
        return
    skills = session_skills(request.get("transcript_path"))
    if skills:
        print_context("SessionStart", reload_note(skills) + principles_text(root))


def principles_once(root, transcript_path):
    """The rules, unless the context since the last compaction already has them."""
    return "" if has_principles(transcript_path) else principles_text(root)


def principles_text(root):
    with open(os.path.join(root, "principles.md")) as file:
        return f"{MARKER}\n\n{file.read()}"


def reload_note(names):
    if not names:
        return ""
    listed = ", ".join(f"dot:{name}" for name in names)
    return (
        f"IMPORTANT: The context was compacted, so the text of the dot skills is gone. This session used {listed}. "
        "Before you continue, load again with the Skill tool each of them that still fits the current task, and follow it. "
        "Keep the dot principles below in force.\n\n"
    )


def has_principles(transcript_path):
    found = False
    for line in transcript_lines(transcript_path):
        if is_compaction(line):
            found = False
        elif MARKER in line and is_hook_context(parse(line)):
            found = True
    return found


def is_hook_context(entry):
    """True when a hook added the marker. A message or a tool result that quotes it does not count."""
    attachment = entry.get("attachment") or {}
    return attachment.get("type") == "hook_additional_context" and any(MARKER in text for text in attachment.get("content") or [])


def session_skills(transcript_path):
    """Each dot skill the session loaded, in the order of its first load, before and after any compaction."""
    names = {}
    for line in transcript_lines(transcript_path):
        names.update(dict.fromkeys(skill_names(line)))
    return list(names)


def transcript_lines(transcript_path):
    if not transcript_path:
        return []
    try:
        with open(transcript_path, errors="ignore") as file:
            return file.readlines()
    except OSError:
        return []


def print_context(event, text):
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))
