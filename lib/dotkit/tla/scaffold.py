import json
import os
import re

from dotkit.tla.graph import StateGraph

ACTION = re.compile(r"^(\w+)(?:\((.*)\))?$")
DIRECTIVE = re.compile(r"^[A-Z][A-Z0-9_]*$")
GENERATED = {"Terminating", "Initial predicate", "Stuttering"}


class Scaffold:
    """Property tests that mirror a checked model: one rule for each action, one check for each invariant."""

    def __init__(self, module, output, language):
        self.module = module
        self.output = output
        self.language = language
        graph = StateGraph(output)
        self.variables = graph.variables()
        self.actions = collect_actions(action for _, _, action in graph.edges)
        self.invariants = read_invariants(os.path.join(output, f"{module}.cfg"))

    def write(self):
        text = self.python() if self.language == "py" else self.go()
        name = f"test_{snake(self.module)}_model.py" if self.language == "py" else f"{snake(self.module)}_model_test.go"
        path = os.path.join(self.output, name)
        with open(path, "w") as file:
            file.write(text)
        print(f"Wrote {path}\nActions: {', '.join(self.actions)}\nInvariants: {', '.join(self.invariants) or 'none'}")

    def python(self):
        rules = []
        for action, arguments in self.actions.items():
            if arguments:
                values = ", ".join(repr(value) for value in sorted(arguments))
                rules.append(f"    @rule(argument=st.sampled_from([{values}]))\n    def {snake(action)}(self, argument):\n"
                             f'        """TLA+ action {action}."""\n        raise NotImplementedError\n')
            else:
                rules.append(f'    @rule()\n    def {snake(action)}(self):\n        """TLA+ action {action}."""\n        raise NotImplementedError\n')
        checks = [f'    @invariant()\n    def {snake(name)}(self):\n        """TLA+ invariant {name}."""\n'
                  f"        model = to_model(self.system)\n        raise NotImplementedError\n" for name in self.invariants]
        return PYTHON.format(module=self.module, variables=", ".join(self.variables), trace=repr(f"{self.output}/result.json"),
                             body="\n".join(rules + checks))

    def go(self):
        rules = []
        for action, arguments in self.actions.items():
            draw = ""
            if arguments:
                choices = ", ".join(json.dumps(choice) for choice in sorted(arguments))
                draw = f'\n\t\t\t\targument := rapid.SampledFrom([]string{{{choices}}}).Draw(t, "argument")\n\t\t\t\t_ = argument'
            rules.append(f'\t\t\t"{action}": func(t *rapid.T) {{{draw}\n\t\t\t\tt.Fatal("map action {action}")\n\t\t\t}},')
        checks = "\n".join(f'\t// {name}\n\tt.Fatal("check invariant {name}")' for name in self.invariants)
        return GO.format(module=self.module, variables=", ".join(self.variables), rules="\n".join(rules), checks=checks)


def collect_actions(labels):
    actions = {}
    for label in labels:
        match = ACTION.match(label.replace('"', ""))
        if match and match.group(1) not in GENERATED:
            arguments = actions.setdefault(match.group(1), set())
            if match.group(2):
                arguments.add(match.group(2))
    return actions


def read_invariants(path):
    if not os.path.exists(path):
        return []
    names, reading = [], False
    with open(path) as file:
        for line in file:
            words = line.split(r"\*", 1)[0].split()
            if not words:
                continue
            if words[0] in ("INVARIANT", "INVARIANTS"):
                names += words[1:]
                reading = True
            elif DIRECTIVE.match(words[0]):
                reading = False
            elif reading:
                names += words
    return names


def snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


PYTHON = '''"""Property tests that mirror the TLA+ model {module}."""
import json
import pathlib

from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, initialize, invariant, rule

TRACE = pathlib.Path({trace})


def to_model(system):
    """Map the real object to the model variables: {variables}."""
    raise NotImplementedError


class {module}Machine(RuleBasedStateMachine):
    @initialize()
    def start(self):
        self.system = None
        raise NotImplementedError

{body}

Test{module} = {module}Machine.TestCase


def test_counterexample_trace():
    """Replay the TLC counterexample on the real code. The real code must not reach the broken state."""
    trace = json.loads(TRACE.read_text())["trace"] if TRACE.exists() else []
    for step in trace:
        raise NotImplementedError(step["action"])
'''

GO = '''package model

import (
\t"testing"

\t"pgregory.net/rapid"
)

// toModel maps the real object to the model variables: {variables}.
func toModel(system any) map[string]any {{
\tpanic("map the real state")
}}

func Test{module}Model(t *testing.T) {{
\trapid.Check(t, func(t *rapid.T) {{
\t\tvar system any
\t\tt.Repeat(map[string]func(*rapid.T){{
{rules}
\t\t\t"": func(t *rapid.T) {{ checkInvariants(t, system) }},
\t\t}})
\t}})
}}

func checkInvariants(t *rapid.T, system any) {{
\tmodel := toModel(system)
\t_ = model
{checks}
}}
'''
