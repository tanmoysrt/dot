class Finding:
    def __init__(self, path, number, rule, message):
        self.path = path
        self.number = number
        self.rule = rule
        self.message = message

    def __str__(self):
        place = f"{self.path}:{self.number}" if self.number else self.path
        return f"{place}  {self.rule}  {self.message}"


def report(findings):
    findings = list(findings)
    for finding in findings:
        print(finding)
    print(f"{len(findings)} findings")
    return 1 if findings else 0


CODE = (".py", ".go", ".js", ".ts", ".tsx", ".jsx", ".vue", ".mjs")
