"""Find every installed skill of Claude Code, Codex and pi, with its state and its size."""
import dataclasses
import datetime
import glob
import json
import os
import subprocess

HOME = os.path.expanduser("~")
CLAUDE_SKILLS = f"{HOME}/.claude/skills"
MANAGED = "synced"
TOKENS_PER_CHAR = 0.25


@dataclasses.dataclass
class Skill:
    tool: str
    name: str
    names: list
    folder: str
    kind: str
    enabled: bool
    model_invocable: bool
    description: str = ""
    installed: str = ""
    plugin: str = ""
    note: str = ""
    skill_file: str = ""
    references: list = dataclasses.field(default_factory=list)
    body_tokens: int = 0
    runs_alone: bool = False
    project_root: str = ""

    @property
    def id(self):
        return f"{self.tool}:{self.name}"

    @property
    def listing_tokens(self):
        """What the skill costs in every session while it is listed: its name and description."""
        if not (self.enabled and self.model_invocable):
            return 0
        return round((len(self.name) + len(self.description) + 12) * TOKENS_PER_CHAR)


def installed_skills(project_folders=()):
    """All skills of all three tools. `project_folders` are session folders: their .claude and .agents skills count too."""
    skills = claude_user_skills() + claude_commands(f"{HOME}/.claude/commands", "local") + claude_managed_skills() + plugin_skills()
    skills += codex_skills() + pi_skills() + project_skills(project_folders)
    return unique(skills)


# ---------- sources ----------

def claude_user_skills():
    skills = []
    for folder in sorted(glob.glob(f"{CLAUDE_SKILLS}/*")):
        name = os.path.basename(folder)
        if name == MANAGED:
            continue
        if os.path.exists(os.path.join(folder, "SKILL.md")):
            skills.append(read_skill("claude", name, folder, [name], "link" if os.path.islink(folder) else "local"))
            continue
        for nested in sorted(glob.glob(os.path.join(folder, "**", "SKILL.md"), recursive=True)):
            inner = os.path.dirname(nested)
            skill = read_skill("claude", os.path.relpath(inner, CLAUDE_SKILLS), inner, [], "unreachable", enabled=False)
            skill.note = "too deep: Claude Code reads only ~/.claude/skills/<name>/SKILL.md"
            skills.append(skill)
    return skills


def claude_commands(folder, kind):
    """Custom slash commands. Claude Code lists them to the model too, unless their front matter turns that off."""
    return [read_skill("claude", os.path.basename(path)[:-3], path, [os.path.basename(path)[:-3]], kind) for path in sorted(glob.glob(f"{folder}/*.md"))]


def claude_managed_skills():
    """Skills that claude.ai syncs into ~/.claude/skills/synced. They cannot be removed here. Each account has a copy: keep the newest."""
    newest = {}
    for manifest in sorted(glob.glob(f"{CLAUDE_SKILLS}/{MANAGED}/*/manifest.json"), key=lambda path: read_json(path).get("lastUpdated", 0)):
        for skill_file in glob.glob(os.path.join(os.path.dirname(manifest), "*", "SKILL.md")):
            newest[os.path.basename(os.path.dirname(skill_file))] = os.path.dirname(skill_file)
    return [read_skill("claude", f"anthropic-skills:{name}", folder, [f"anthropic-skills:{name}", name], "managed") for name, folder in sorted(newest.items())]


def plugin_skills():
    return [skill for plugin_id, entries in installed_plugins().items() for skill in one_plugin(plugin_id, entries)]


def one_plugin(plugin_id, entries):
    """The skills and commands of one plugin. Its state comes from all its install entries: enabled when any is."""
    latest = max(entries, key=lambda entry: entry.get("lastUpdated") or entry.get("installedAt") or "")
    root = latest.get("readFromFolder") or latest.get("installPath") or ""
    enabled = any(entry.get("enabled") for entry in entries)
    installed = min(entry.get("installedAt") or "unknown" for entry in entries)[:10]
    folders = [os.path.dirname(file) for file in sorted(glob.glob(os.path.join(root, "skills", "*", "SKILL.md")))]
    commands = sorted(glob.glob(os.path.join(root, "commands", "*.md")))
    if not folders and not commands:
        return [Skill("claude", plugin_id, [], root, "plugin-tool", enabled, False, plugin=plugin_id, installed=installed,
                      note="no skills or commands: LSP, hooks or tools")]
    hooks = os.path.exists(os.path.join(root, "hooks", "hooks.json"))
    return [plugin_part(plugin_id, path, enabled, installed, hooks) for path in folders + commands]


def plugin_part(plugin_id, path, enabled, installed, hooks):
    """One skill folder or command file of a plugin."""
    name = f"{plugin_id.split('@')[0]}:{os.path.basename(path).removesuffix('.md')}"
    skill = read_skill("claude", name, path, [name], "plugin" if enabled else "disabled", enabled, plugin_id, installed)
    skill.runs_alone = hooks
    skill.note = "plugin hooks run without an open" if hooks else ""
    return skill


def codex_skills():
    """Codex reads ~/.codex/skills, its .system skills and the shared ~/.agents/skills."""
    skills = []
    folders = sorted(glob.glob(f"{HOME}/.codex/skills/*")) + sorted(glob.glob(f"{HOME}/.codex/skills/.system/*")) + sorted(glob.glob(f"{HOME}/.agents/skills/*"))
    for folder in folders:
        if not os.path.exists(os.path.join(folder, "SKILL.md")):
            continue
        name = os.path.basename(folder)
        kind = "managed" if "/.system/" in folder else ("link" if os.path.islink(folder) else "local")
        skills.append(read_skill("codex", name, folder, [name], kind))
    return skills


def pi_skills():
    """pi reads ~/.pi/agent/skills, the folders in its settings and the skills of its npm packages."""
    roots = pi_roots()
    skills = []
    for root in roots:
        candidates = [root] if os.path.exists(os.path.join(root, "SKILL.md")) else sorted(glob.glob(os.path.join(root, "*")))
        for folder in [folder for folder in candidates if os.path.exists(os.path.join(folder, "SKILL.md"))]:
            name = os.path.basename(folder)
            skills.append(read_skill("pi", name, folder, [name], "link" if root != roots[0] else "local"))
    return skills


def pi_roots():
    roots = [f"{HOME}/.pi/agent/skills"]
    settings = f"{HOME}/.pi/agent/settings.json"
    if not os.path.exists(settings):
        return roots
    config = read_json(settings)
    packages = [package.removeprefix("npm:") for package in config.get("packages") or [] if package.startswith("npm:")]
    return roots + [os.path.expanduser(root) for root in config.get("skills") or []] + [f"{HOME}/.pi/agent/npm/node_modules/{name}/skills" for name in packages]


def project_skills(project_folders):
    """Skills and commands that a repo ships for Claude Code (.claude) and Codex (.agents), found from each session folder up to the home folder."""
    skills = []
    for root in sorted(project_roots(project_folders)):
        project = os.path.basename(root)
        for tool, pattern in (("claude", ".claude/skills/*/SKILL.md"), ("claude", ".claude/commands/*.md"), ("codex", ".agents/skills/*/SKILL.md")):
            for path in sorted(glob.glob(os.path.join(root, pattern))):
                folder = os.path.dirname(path) if path.endswith("SKILL.md") else path
                name = os.path.basename(folder).removesuffix(".md")
                skill = read_skill(tool, f"{name} [{project}]", folder, [name], "project")
                skill.project_root = os.path.realpath(root) + os.sep
                skills.append(skill)
    return skills


def project_roots(project_folders):
    roots = set()
    for folder in project_folders:
        while folder.startswith(HOME + os.sep) and folder not in roots:
            roots.add(folder)
            folder = os.path.dirname(folder)
    return roots


def unique(skills):
    """One entry for each tool and skill file, each with its own id. Two copies of one skill, such as in ~/.codex/skills
    and ~/.agents/skills, keep both entries: the second one gets its folder in its name."""
    seen, ids, kept = set(), set(), []
    for skill in skills:
        key = (skill.tool, skill.skill_file or skill.id)
        if key in seen:
            continue
        seen.add(key)
        if skill.id in ids:
            skill.name = f"{skill.name} [{short_folder(skill.folder)}]"
        ids.add(skill.id)
        kept.append(skill)
    return kept


def short_folder(folder):
    """The parent of a skill folder, such as ~/.agents/skills, to tell two copies of one skill apart."""
    parent = os.path.dirname(folder)
    if parent == HOME or parent.startswith(HOME + os.sep):
        return "~" + parent[len(HOME):]
    return parent


def installed_plugins():
    """Plugin entries by id. `claude plugin list --json` knows the enabled state. The JSON file is the fallback."""
    try:
        listed = subprocess.run(["claude", "plugin", "list", "--json"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        entries = json.loads(listed.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        path = f"{HOME}/.claude/plugins/installed_plugins.json"
        recorded = read_json(path) if os.path.exists(path) else {}
        return {plugin_id: [dict(entry, enabled=True) for entry in rows] for plugin_id, rows in recorded.get("plugins", recorded).items()}
    grouped = {}
    for entry in entries:
        grouped.setdefault(entry["id"], []).append(entry)
    return grouped


# ---------- one skill ----------

def read_skill(tool, name, path, names, kind, enabled=True, plugin="", installed=""):
    skill_file = path if os.path.isfile(path) else os.path.join(path, "SKILL.md")
    meta = frontmatter(skill_file)
    folder = os.path.dirname(skill_file)
    references = [] if os.path.isfile(path) else sorted(
        os.path.realpath(os.path.join(root, file)) for root, _, files in os.walk(os.path.realpath(folder)) for file in files
        if file.endswith(".md") and file != "SKILL.md"
    )
    return Skill(
        tool=tool, name=name, names=names, folder=path, kind=kind, enabled=enabled,
        model_invocable=meta.get("disable-model-invocation", "").lower() != "true",
        description=meta.get("description", ""), plugin=plugin,
        installed=installed or datetime.date.fromtimestamp(os.lstat(path).st_mtime).isoformat(),
        skill_file=os.path.realpath(skill_file), references=references, body_tokens=round(size(skill_file) * TOKENS_PER_CHAR),
    )


def frontmatter(path):
    """The YAML front matter keys of a skill file. Handles folded and literal block values."""
    try:
        with open(path, errors="ignore") as file:
            text = file.read()
    except OSError:
        return {}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = next((index for index, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    if end is None:
        return {}
    meta, key = {}, None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[:1] in (" ", "\t") and key:
            meta[key] = (meta[key] + " " + line.strip()).strip()
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        meta[key] = "" if value in (">", "|", ">-", "|-") else value.strip("\"'")
    return meta


def read_json(path):
    with open(path) as file:
        return json.load(file)


def size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0
