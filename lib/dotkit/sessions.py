"""Read the session files that Claude Code, Codex and pi keep on disk, in one shape for all three."""
import datetime
import glob
import json
import os
import itertools

HOME = os.path.expanduser("~")
SOURCES = {
    "claude": (f"{HOME}/.claude/projects/*/*.jsonl", "claude --resume {id}"),
    "codex": (f"{HOME}/.codex/sessions/*/*/*/*.jsonl", "codex resume {id}"),
    "pi": (f"{HOME}/.pi/agent/sessions/*/*.jsonl", "pi --session {id}"),
}
TOOLS = tuple(SOURCES)
TOOL_CALLS = ("tool_use", "toolCall")
CODEX_CALLS = ("custom_tool_call", "function_call", "local_shell_call")
REJECTED = "doesn't want to proceed"


def session_files(days, tools=TOOLS, skip_scratch=True):
    """(tool, path) of each session changed in the last `days` days, newest first. Scratch sessions of trigger tests live in /tmp projects."""
    since = datetime.datetime.now().timestamp() - days * 86400
    found = []
    for tool in tools:
        for path in glob.glob(SOURCES[tool][0]):
            if skip_scratch and "-tmp-" in os.path.basename(os.path.dirname(path)):
                continue
            try:
                modified = os.path.getmtime(path)
            except OSError:
                continue
            if modified >= since:
                found.append((modified, tool, path))
    return [(tool, path) for _, tool, path in sorted(found, reverse=True)]


def events(path, seen):
    """Yield (kind, text, time, repeated) in order: ("user", text) and ("call", text). A call is the tool name and its input as text.
    The time is the entry's own time stamp in seconds, or None when the entry has none.
    `repeated` is true when the entry's uuid is already in `seen`: a forked or resumed Claude Code session copies the entries
    of its parent with the same uuids. The caller replays them for context but counts them once."""
    for entry in read_entries(path):
        repeated = is_seen(entry, seen)
        stamp = timestamp(entry)
        for kind, text in entry_events(entry):
            yield kind, text, stamp, repeated


def is_seen(entry, seen):
    uuid = entry.get("uuid")
    if not uuid:
        return False
    if uuid in seen:
        return True
    seen.add(uuid)
    return False


def session_cwd(path):
    """The folder the session ran in, from its first entries."""
    return next(filter(None, map(cwd_of, itertools.islice(read_entries(path), 20))), "")


def timestamp(entry):
    stamp = entry.get("timestamp")
    if not isinstance(stamp, str):
        return None
    try:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def entry_events(entry):
    payload = entry.get("payload") if isinstance(entry.get("payload"), dict) else {}
    if payload.get("type") in CODEX_CALLS:
        return [("call", f"{payload.get('name')} {payload.get('input') or payload.get('arguments') or payload.get('action')}")]
    message = message_of(entry)
    if message.get("role") == "user" and not entry.get("isMeta"):
        return user_event(message.get("content"))
    if message.get("role") == "assistant":
        return assistant_calls(message.get("content"))
    return []


def assistant_calls(content):
    parts = content if isinstance(content, list) else []
    return [("call", f"{part.get('name')} {json.dumps(part.get('input') or part.get('arguments'))}") for part in parts if is_tool_call(part)]


def user_event(content):
    """A user message. A rejected tool call has no text, but it is a reply from the user."""
    text = text_of(content).strip() or (REJECTED if rejected(content) else "")
    return [("user", text)] if text else []


def is_tool_call(part):
    return isinstance(part, dict) and part.get("type") in TOOL_CALLS


def read_entries(path):
    try:
        file = open(path, errors="ignore")
    except OSError:
        return
    with file:
        for line in file:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                yield entry


def message_of(entry):
    """Codex puts a message in `payload`. Claude Code and pi put it in `message`."""
    if entry.get("type") == "response_item":
        return entry.get("payload") or {}
    if entry.get("type") in ("user", "assistant", "message"):
        return entry.get("message") or {}
    return {}


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(part.get("text") or "" for part in content if isinstance(part, dict) and "text" in (part.get("type") or ""))
    return ""


def rejected(content):
    return isinstance(content, list) and any(
        isinstance(part, dict) and part.get("type") == "tool_result" and REJECTED in str(part.get("content")) for part in content
    )


def cwd_of(entry):
    """Claude Code and pi keep the folder on the entry. Codex keeps it in the payload of its first entry."""
    payload = entry.get("payload")
    return entry.get("cwd") or (payload.get("cwd") if isinstance(payload, dict) else None)


def session_id(tool, path):
    """Claude Code names the file by the session ID. Codex and pi put a time stamp before the ID."""
    name = os.path.basename(path)[: -len(".jsonl")]
    if tool == "claude":
        return name
    return name[-36:]


def resume_command(tool, path):
    return SOURCES[tool][1].format(id=session_id(tool, path))
