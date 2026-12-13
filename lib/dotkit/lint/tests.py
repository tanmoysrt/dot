import ast
import os

from dotkit.lint import Finding

# A mock check proves only that a call happened. It is the contract only when the call itself is the behavior, such as
# "sends one email", and then the test should say so in its name.
MOCK_CHECKS = {"assert_called", "assert_called_once", "assert_called_with", "assert_called_once_with", "assert_any_call",
               "assert_has_calls", "assert_not_called", "assert_awaited", "assert_awaited_once", "assert_awaited_with",
               "assert_awaited_once_with", "assert_not_awaited"}
CHECK_PREFIXES = ("assert", "check", "expect", "verify")
RAISES = {"raises", "assertRaises", "assertRaisesRegex", "assertWarns"}
MOCK_RECORDS = {"call_args", "call_args_list", "mock_calls", "method_calls", "call_count", "called", "await_args"}


class TestLint:
    """Python tests that may not fail for a wrong result: no check at all, or only checks that mocks were called.
    These are warnings: a call to an external system can be the contract, and a test can prove that no error is raised."""

    def __init__(self, diff):
        self.diff = diff

    def findings(self):
        for path in self.diff.paths((".py",)):
            if is_test_file(path):
                yield from self.check_file(path)

    def check_file(self, path):
        try:
            tree = ast.parse("\n".join(self.diff.file_lines(path)))
        except SyntaxError:
            return
        changed = self.diff.changed[path]
        for function in test_functions(tree):
            if changed is None or changed & set(range(function.lineno, function.end_lineno + 1)):
                yield from check_test(path, function)


def check_test(path, function):
    kinds = {check_kind(node) for node in own_nodes(function)} - {None}
    if not kinds:
        yield Finding(path, function.lineno, "no-check",
                      f"{function.name} checks nothing. Add a check, unless the test proves that no error is raised")
    elif kinds == {"mock"}:
        yield Finding(path, function.lineno, "calls-only",
                      f"{function.name} only checks mock calls. Check the result or the stored state, unless the call to an "
                      "external system is the contract")


def check_kind(node):
    """"state" for a check of a value, a state or a raised error, "mock" for a mock call check, else None."""
    if isinstance(node, ast.Assert):
        return "mock" if reads_mock_record(node.test) else "state"
    if not isinstance(node, ast.Call):
        return None
    name = called_name(node.func)
    if name in MOCK_CHECKS:
        return "mock"
    if name in RAISES:
        return "state"
    if name.startswith(CHECK_PREFIXES):
        return "mock" if any(reads_mock_record(argument) for argument in node.args) else "state"
    return None


def reads_mock_record(expression):
    """A check such as assertEqual(update.call_args.args[0], ...) also proves only that a call happened."""
    return any(isinstance(node, ast.Attribute) and node.attr in MOCK_RECORDS for node in ast.walk(expression))


def own_nodes(function):
    """The nodes that a test runs. A nested function counts only when the test uses its name, such as asyncio.run(run())."""
    nodes = list(direct_nodes(function.body))
    used = {node.id for node in nodes if isinstance(node, ast.Name)}
    for node in nodes:
        yield node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in used:
            yield from own_nodes(node)


def direct_nodes(body):
    """The nodes of a body without the bodies of nested functions, classes and lambdas."""
    pending = list(body)
    while pending:
        node = pending.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            pending.extend(ast.iter_child_nodes(node))


def called_name(func):
    if isinstance(func, ast.Attribute):
        return func.attr
    return func.id if isinstance(func, ast.Name) else ""


def test_functions(tree):
    return [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test")]


def is_test_file(path):
    name = os.path.basename(path)
    return name.startswith("test_") or name.endswith("_test.py")
