import json
import os
import statistics
import subprocess
import time


class Benchmark:
    """Times a command several times and compares each labeled run with the first one, the baseline."""

    def __init__(self, name, directory=".tmp/bench"):
        self.path = os.path.join(directory, f"{name}.jsonl")

    def run(self, label, command, runs, warmup):
        if not command:
            return self.show()
        for _ in range(warmup):
            subprocess.run(command, capture_output=True)
        samples = []
        for _ in range(runs):
            start = time.perf_counter()
            result = subprocess.run(command, capture_output=True)
            samples.append(time.perf_counter() - start)
            if result.returncode != 0:
                print(f"Command failed with exit code {result.returncode}:\n{result.stderr.decode()[-2000:]}")
                return 1
        self.save({"label": label, "command": command, "samples": samples})
        self.show()

    def save(self, record):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a") as file:
            file.write(json.dumps(record) + "\n")

    def records(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path) as file:
            return [json.loads(line) for line in file if line.strip()]

    def show(self):
        records = self.records()
        if not records:
            print(f"No results at {self.path}")
            return 1
        baseline = statistics.median(records[0]["samples"])
        print(f"{'label':<28} {'median':>10} {'spread':>10} {'vs baseline':>12}")
        for record in records:
            median = statistics.median(record["samples"])
            spread = max(record["samples"]) - min(record["samples"])
            change = (median - baseline) / baseline * 100 if baseline else 0
            print(f"{record['label'][:28]:<28} {seconds(median):>10} {seconds(spread):>10} {change:>+11.1f}%")


def seconds(value):
    return f"{value * 1000:.1f} ms" if value < 1 else f"{value:.2f} s"
