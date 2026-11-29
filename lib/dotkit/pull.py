import json
import re
import subprocess

THREADS_QUERY = """
query($owner: String!, $repo: String!, $number: Int!, $after: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      title
      reviewThreads(first: 100, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id isResolved isOutdated path line
          head: comments(first: 1) { nodes { id author { login } body } }
          recent: comments(last: 20) { nodes { id author { login } body } }
        }
      }
      comments(last: 30) { nodes { author { login } body createdAt } }
      reviews(last: 30) { nodes { author { login } body submittedAt } }
    }
  }
}"""
REPLY = "mutation($id: ID!, $body: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $id, body: $body}) { comment { url } } }"
RESOLVE = "mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) { thread { isResolved } } }"
SCORE = re.compile(r"Confidence Score:\s*(\d)\s*/\s*5", re.I)
NOISE = re.compile(r"<details>\s*<summary>[^<]*Prompt To Fix.*?</details>|<!--.*?-->|<[^>]+>|\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", re.S | re.I)
BOT = re.compile(r"greptile|\[bot\]|-bot$|^bot-", re.I)

LINK = re.compile(r"github\.com/([^/]+)/([^/]+)/pull/(\d+)")

class PullRequest:
    """Review threads of a pull request: list the open ones, reply to one, resolve one."""

    def __init__(self, reference):
        link = LINK.search(str(reference))
        self.owner, self.repo, number = link.groups() if link else (*repository(), reference)
        self.number = int(number)

    def threads(self, show_all):
        data = self.query()
        print(f"#{self.number} {data['title']}")
        score = latest_score(data)
        if score:
            print(f"Bot confidence score: {score}/5")
        threads = [thread for thread in data["threads"] if show_all or not thread["isResolved"]]
        print(f"{len(threads)} {'threads' if show_all else 'open threads'}\n")
        for thread in threads:
            first = thread["head"]["nodes"][0]
            replies = [comment for comment in thread["recent"]["nodes"] if comment["id"] != first["id"]]
            flags = " (outdated)" if thread["isOutdated"] else ""
            print(f"[{thread['id']}] {thread['path']}:{thread['line']}{flags}  {author(first)}")
            print(f"  {clean(first['body'])[:600]}")
            for reply in replies:
                print(f"  > {author(reply)}: {clean(reply['body'])[:200]}")
            print()

    def query(self):
        threads, cursor = [], None
        while True:
            args = ["-F", f"owner={self.owner}", "-F", f"repo={self.repo}", "-F", f"number={self.number}"]
            if cursor:
                args += ["-f", f"after={cursor}"]
            data = json.loads(gh("api", "graphql", "-f", f"query={THREADS_QUERY}", *args))["data"]["repository"]["pullRequest"]
            page = data["reviewThreads"]
            threads += page["nodes"]
            if not page["pageInfo"]["hasNextPage"]:
                data["threads"] = threads
                return data
            cursor = page["pageInfo"]["endCursor"]


def reply(thread, body):
    print(gh("api", "graphql", "-f", f"query={REPLY}", "-f", f"id={thread}", "-f", f"body={body}"))


def resolve(thread):
    print(gh("api", "graphql", "-f", f"query={RESOLVE}", "-f", f"id={thread}"))


def latest_score(data):
    """The score in the newest comment or review by a bot."""
    nodes = data["comments"]["nodes"] + data["reviews"]["nodes"]
    scored = [
        (node.get("createdAt") or node.get("submittedAt") or "", match.group(1))
        for node in nodes
        if BOT.search(author(node)) and (match := SCORE.search(node["body"] or ""))
    ]
    return max(scored)[1] if scored else None


def repository():
    output = gh("repo", "view", "--json", "owner,name", "--jq", '.owner.login + " " + .name')
    owner, name = output.split()
    return owner, name


def author(comment):
    return (comment.get("author") or {}).get("login", "?")


def clean(body):
    return " ".join(NOISE.sub(" ", body or "").split())


def gh(*args):
    result = subprocess.run(["gh", *args], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip())
    return result.stdout
