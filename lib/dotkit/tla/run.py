import json
import os
import re
import shutil
import subprocess

JAR = os.environ.get("TLA2TOOLS_JAR", os.path.expanduser("~/.local/lib/tlaplus/tla2tools.jar"))
STATE_LINE = re.compile(r"^State (\d+): <(.+?)(?: line \d+.*)?>$")
VIOLATION = re.compile(r"^Error: (Invariant|Temporal property|Action property) (\S+) is violated|^Error: (Deadlock) reached")
COUNTS = re.compile(r"(\d+) states generated, (\d+) distinct states found")


class TlaModel:
    """A TLA+ or PlusCal spec, its TLC run, and the result in .tmp/tla/<module>/."""

    def __init__(self, path, config=None):
        self.path = os.path.abspath(path)
        self.module = os.path.splitext(os.path.basename(path))[0]
        self.config = os.path.abspath(config or os.path.splitext(self.path)[0] + ".cfg")
        self.output = os.path.abspath(os.path.join(".tmp", "tla", self.module))

    def check(self, workers):
        if not os.path.exists(JAR):
            print(f"No tla2tools.jar at {JAR}. Set TLA2TOOLS_JAR.")
            return 2
        os.makedirs(self.output, exist_ok=True)
        if self.is_pluscal() and not self.translate():
            return 2
        config = self.prepare_config()
        result = self.run_tlc(config, workers)
        with open(os.path.join(self.output, "result.json"), "w") as file:
            json.dump(result, file, indent=2)
        print_result(result, self.output)
        return 0 if result["status"] == "passed" else 1

    def is_pluscal(self):
        with open(self.path) as file:
            return re.search(r"--(fair )?algorithm", file.read()) is not None

    def translate(self):
        result = subprocess.run(["java", "-cp", JAR, "pcal.trans", "-nocfg", self.path], capture_output=True, text=True)
        if "Translation completed" not in result.stdout:
            print("PlusCal translation failed:\n" + (result.stdout + result.stderr)[-3000:])
            return False
        return True

    def prepare_config(self):
        """Copy the config and name the spec when the config does not, which PlusCal configs often miss."""
        target = os.path.join(self.output, f"{self.module}.cfg")
        if os.path.exists(self.config):
            with open(self.config) as file:
                text = file.read()
        else:
            text = ""
        with open(self.path) as file:
            spec = file.read()
        if not re.search(r"^\s*(INIT|SPECIFICATION)\b", text, re.M) and re.search(r"^Spec\s*==", spec, re.M):
            text += "\nSPECIFICATION Spec\n"
        with open(target, "w") as file:
            file.write(text)
        return target

    def run_tlc(self, config, workers):
        states = os.path.join(self.output, "states")
        command = [
            "java", "-XX:+UseParallelGC", "-cp", JAR, "tlc2.TLC", "-config", config, "-workers", workers,
            "-dump", "dot,actionlabels", states, "-metadir", os.path.join(self.output, "meta"), "-cleanup", self.path,
        ]
        result = subprocess.run(command, capture_output=True, text=True, cwd=os.path.dirname(self.path))
        shutil.rmtree(os.path.join(self.output, "meta"), ignore_errors=True)
        for leftover in os.listdir(os.path.dirname(self.path)):
            if leftover.startswith(f"{self.module}_TTrace_"):
                os.remove(os.path.join(os.path.dirname(self.path), leftover))
        return parse_output(result.stdout + result.stderr)


def parse_output(text):
    result = {"status": "error", "violation": None, "generated": 0, "distinct": 0, "trace": [], "log": ""}
    if "Model checking completed. No error has been found." in text:
        result["status"] = "passed"
    for line in text.splitlines():
        if match := VIOLATION.match(line):
            result["status"] = "violated"
            result["violation"] = match.group(2) or match.group(3)
        if match := COUNTS.search(line):
            result["generated"], result["distinct"] = int(match.group(1)), int(match.group(2))
    result["trace"] = parse_trace(text)
    if result["status"] == "error":
        error_lines = [line for line in text.splitlines() if "Error" in line or "error" in line]
        result["log"] = ("\n".join(error_lines) if error_lines else text)[-3000:]
    return result


def parse_trace(text):
    trace, current, last_variable = [], None, None
    for line in text.splitlines():
        if match := STATE_LINE.match(line):
            current = {"step": int(match.group(1)), "action": match.group(2), "state": {}}
            trace.append(current)
        elif current is not None and line.startswith("/\\ "):
            name, _, value = line[3:].partition(" = ")
            current["state"][name] = value
            last_variable = name
        elif current is not None and line.strip() and last_variable and not line.startswith(("State", "Error", "Back to")):
            current["state"][last_variable] += " " + line.strip()
        elif not line.strip():
            last_variable = None
    return trace


def print_result(result, output):
    if result["status"] == "passed":
        print(f"All invariants hold. {result['distinct']} distinct states, {result['generated']} generated.")
    elif result["status"] == "violated":
        print(f"{result['violation']} is violated. Shortest trace, {len(result['trace'])} states:")
        for step in result["trace"]:
            values = ", ".join(f"{name} = {value}" for name, value in step["state"].items())
            print(f"  {step['step']}. {step['action']}: {values}")
    else:
        print("TLC failed:\n" + result["log"])
    print(f"\nResult: {output}/result.json   State graph: {output}/states.dot")
