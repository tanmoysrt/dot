import os
import re

LINK = re.compile(r"\]\(([^)#\s]+)")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
SKILL_MENTION = re.compile(r"\bdot:([a-z][a-z0-9-]*)")


class Skill:
    def __init__(self, directory):
        self.directory = directory
        self.path = os.path.join(directory, "SKILL.md")
        with open(self.path) as file:
            self.text = file.read()
        self.meta = self.read_frontmatter()

    @property
    def name(self):
        return self.meta.get("name", "")

    @property
    def description(self):
        return self.meta.get("description", "").strip("\"'")

    @property
    def slash_only(self):
        return self.meta.get("disable-model-invocation") == "true"

    def problems(self, known_names):
        found = []
        if self.name != os.path.basename(self.directory):
            found.append(f"name {self.name!r} does not match the folder")
        if not self.description:
            found.append("no description")
        raw_value = self.meta.get("description", "")
        if ": " in raw_value and not raw_value.startswith(("\"", "'")):
            found.append("description has ': ', which is not valid YAML without quotes")
        for path in self.markdown_files():
            with open(path) as file:
                raw = file.read()
            text = CODE.sub("", raw)
            where = os.path.relpath(path, self.directory)
            for target in LINK.findall(text):
                if "://" not in target and not os.path.exists(os.path.join(os.path.dirname(path), target)):
                    found.append(f"{where}: broken link {target}")
            for name in SKILL_MENTION.findall(raw):
                if name not in known_names:
                    found.append(f"{where}: unknown skill dot:{name}")
        return found

    def markdown_files(self):
        for folder, folders, files in os.walk(self.directory):
            folders[:] = [name for name in folders if name != "node_modules"]
            for name in sorted(files):
                if name.endswith(".md"):
                    yield os.path.join(folder, name)

    def read_frontmatter(self):
        match = re.match(r"---\n(.*?)\n---", self.text, re.S)
        if not match:
            return {}
        meta = {}
        for line in match.group(1).splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
        return meta


class SkillIndex:
    def __init__(self, root):
        directory = os.path.join(root, "skills")
        self.skills = [
            Skill(os.path.join(directory, name))
            for name in sorted(os.listdir(directory))
            if os.path.exists(os.path.join(directory, name, "SKILL.md"))
        ]

    def report(self):
        names = {skill.name for skill in self.skills}
        broken = 0
        for skill in self.skills:
            trigger = "slash" if skill.slash_only else "auto "
            print(f"{skill.name:<16} {trigger}  {first_sentence(skill.description)}")
            for problem in skill.problems(names):
                broken += 1
                print(f"  ! {problem}")
        return 1 if broken else 0


def first_sentence(text):
    return text.split(". ")[0].rstrip(".") + "."
