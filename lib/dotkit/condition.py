import ast
import operator
import re

# Map JS unary `!` to Python unary `~` so it keeps higher precedence than `==` and `!=`.
JS_TO_PYTHON = [(r"===", "=="), (r"!==", "!="), (r"&&", " and "), (r"\|\|", " or "), (r"!(?!=)", "~"),
                (r"\btrue\b", "True"), (r"\bfalse\b", "False"), (r"\b(null|undefined)\b", "None")]
COMPARE = {
    ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt, ast.LtE: operator.le,
    ast.Gt: operator.gt, ast.GtE: operator.ge,
}


STRING = re.compile(r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')""")


class Unsupported(Exception):
    pass


class Condition:
    """A Frappe `depends_on` expression: a field name or `eval:<JavaScript>`.

    The DocType file is not trusted, so only a small set of operations runs.
    """

    def __init__(self, expression):
        self.expression = (expression or "").strip()

    def holds(self, doc):
        """True or False, or None when the expression cannot be read."""
        if not self.expression or doc is None:
            return True
        if not self.expression.startswith("eval:"):
            return bool(doc.get(self.expression))
        code = to_python(self.expression[5:].strip().rstrip(";"))
        try:
            return bool(Evaluator(doc).evaluate(ast.parse(code, mode="eval").body))
        except (Unsupported, SyntaxError, TypeError):
            return None


def to_python(code):
    """Translate the JavaScript operators and leave quoted strings as they are."""
    parts = STRING.split(code)
    for index in range(0, len(parts), 2):
        for pattern, replacement in JS_TO_PYTHON:
            parts[index] = re.sub(pattern, replacement, parts[index])
    return "".join(parts).strip()


class Evaluator:
    def __init__(self, doc):
        self.doc = doc

    def evaluate(self, node):
        visit = getattr(self, f"on_{type(node).__name__}", None)
        if not visit:
            raise Unsupported(type(node).__name__)
        return visit(node)

    def on_Constant(self, node):
        return node.value

    def on_List(self, node):
        return [self.evaluate(item) for item in node.elts]

    def on_Attribute(self, node):
        if isinstance(node.value, ast.Name) and node.value.id == "doc":
            return self.doc.get(node.attr)
        if node.attr == "length":
            return len(self.evaluate(node.value) or "")
        raise Unsupported(node.attr)

    def on_UnaryOp(self, node):
        if isinstance(node.op, (ast.Not, ast.Invert)):
            return not self.evaluate(node.operand)
        if isinstance(node.op, ast.USub):
            return -self.evaluate(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +self.evaluate(node.operand)
        raise Unsupported("operator")

    def on_BoolOp(self, node):
        stop_at = isinstance(node.op, ast.Or)
        for part in node.values:
            last = self.evaluate(part)
            if bool(last) is stop_at:
                break
        return last

    def on_Compare(self, node):
        left = self.evaluate(node.left)
        for kind, comparator in zip(node.ops, node.comparators):
            if type(kind) not in COMPARE:
                raise Unsupported("comparison")
            right = self.evaluate(comparator)
            if not COMPARE[type(kind)](left, right):
                return False
            left = right
        return True

    def on_Call(self, node):
        arguments = [self.evaluate(argument) for argument in node.args]
        if isinstance(node.func, ast.Name) and node.func.id == "in_list":
            return contains(*arguments)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "includes":
            return contains(self.evaluate(node.func.value), *arguments)
        raise Unsupported("call")


def contains(values, wanted):
    return wanted in (values or [])
