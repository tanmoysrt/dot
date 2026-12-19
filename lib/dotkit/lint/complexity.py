import ast
import re

from dotkit.lint import CODE, Finding

MAX_BRANCHES = 8
MAX_FUNCTION_LINES = 50
MAX_NESTING = 3
MAX_FILE_LINES = 500
BRANCHES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.With, ast.match_case)
NESTS = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.Try, ast.Match)
GO_FUNC = re.compile(r"^func\s+(?:\([^)]*\)\s*)?(\w+)")
GO_BRANCH = re.compile(r"\b(if|for|case)\b|&&|\|\|")


class ComplexityLint:
    """Changed functions with many branches, deep nesting or many lines, and long files."""

    def __init__(self, diff):
        self.diff = diff

    def findings(self):
        changed = {}
        for line in self.diff.lines(CODE):
            changed.setdefault(line.path, set()).add(line.number)
        for path, numbers in changed.items():
            lines = self.diff.file_lines(path)
            if len(lines) > MAX_FILE_LINES:
                yield Finding(path, 0, "file", f"{len(lines)} lines, split by responsibility")
            functions = python_functions(path, lines) if path.endswith(".py") else go_functions(path, lines)
            for function in functions:
                if numbers & set(range(function.start, function.end + 1)):
                    yield from function.findings(path)


class Function:
    def __init__(self, name, start, end, branches, nesting):
        self.name, self.start, self.end = name, start, end
        self.branches, self.nesting = branches, nesting

    def findings(self, path):
        length = self.end - self.start + 1
        if self.branches + 1 > MAX_BRANCHES:
            yield Finding(path, self.start, "complexity", f"{self.name}: complexity {self.branches + 1}, keep it under {MAX_BRANCHES}")
        if self.nesting > MAX_NESTING:
            yield Finding(path, self.start, "nesting", f"{self.name}: {self.nesting} levels deep, return early or split")
        if length > MAX_FUNCTION_LINES:
            yield Finding(path, self.start, "length", f"{self.name}: {length} lines, split it")


def python_functions(path, lines):
    try:
        tree = ast.parse("\n".join(lines))
    except SyntaxError:
        return []
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = list(own_nodes(node))
            branches = sum(1 for child in body if isinstance(child, BRANCHES))
            branches += sum(len(child.values) - 1 for child in body if isinstance(child, ast.BoolOp))
            found.append(Function(node.name, node.lineno, node.end_lineno, branches, depth(node)))
    return found


def own_nodes(node):
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        yield child
        yield from own_nodes(child)


def depth(node, level=0):
    deepest = level
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        deepest = max(deepest, depth(child, level + isinstance(child, NESTS)))
    return deepest


def go_functions(path, lines):
    if not path.endswith(".go"):
        return []
    found, index = [], 0
    while index < len(lines):
        match = GO_FUNC.match(lines[index])
        if not match or "{" not in lines[index]:
            index += 1
            continue
        start, balance, branches, deepest = index, 0, 0, 0
        while index < len(lines):
            code = re.sub(r'"(?:\\.|[^"\\])*"|`[^`]*`|\'(?:\\.|[^\'\\])*\'', '""', lines[index]).split("//")[0]
            balance += code.count("{") - code.count("}")
            branches += len(GO_BRANCH.findall(code))
            deepest = max(deepest, balance - 1)
            if balance <= 0 and index > start:
                break
            index += 1
        found.append(Function(match.group(1), start + 1, index + 1, branches, deepest))
        index += 1
    return found
