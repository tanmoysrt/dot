import re

# Short forms the user does not want in names, labels or prose. Keys are lowercase.
ABBREVIATIONS = {
    "addr": "address", "amt": "amount", "arg": "argument", "args": "arguments", "attr": "attribute",
    "auth": "authentication", "btn": "button", "buf": "buffer", "calc": "calculate", "cfg": "config",
    "cnt": "count", "conf": "config", "conn": "connection", "ctx": "context", "curr": "current",
    "db": "database", "desc": "description", "dest": "destination", "dir": "directory",
    "dst": "destination", "env": "environment", "err": "error", "evt": "event",
    "exp": "expiry", "fn": "function", "func": "function", "gen": "generate", "hdr": "header",
    "idx": "index", "img": "image", "impl": "implementation", "info": "information",
    "len": "length", "lst": "list", "mem": "memory", "mgr": "manager", "msg": "message", "num": "number",
    "obj": "object", "opt": "option", "opts": "options", "params": "parameters", "pkg": "package",
    "prev": "previous", "proc": "process", "pwd": "password", "qty": "quantity", "ref": "reference",
    "req": "request", "res": "response", "resp": "response", "ret": "result", "sec": "seconds",
    "src": "source", "srv": "server", "str": "string", "svc": "service", "sz": "size", "tbl": "table",
    "tmp": "temporary", "ts": "timestamp", "usr": "user", "util": "utility", "utils": "utilities",
    "val": "value", "var": "variable",
}

WORD = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")


def split_identifier(name):
    """Split snake_case, camelCase and PascalCase into lowercase words."""
    return [part.lower() for part in WORD.findall(name)]


def abbreviations_in(name):
    return [(word, ABBREVIATIONS[word]) for word in split_identifier(name) if word in ABBREVIATIONS]
