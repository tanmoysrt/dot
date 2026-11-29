# Comments and docs

A comment explains what the code cannot say. Most code needs no comment. A strange case needs a good one.

## When to comment

Comment when a reader will ask "why is this here?" and the code cannot answer:

- a failure that occurs only in some setups, such as a network that drops idle connections
- an external quirk: a library, kernel, provider or API that does not behave as expected
- an order or rule that must hold, such as a lock order
- a business or concurrency rule
- a value that looks random, such as a timeout or a retry count

## How to write it

Say these things, in this order:

1. When it happens.
2. What breaks without this code.
3. Why this code prevents it.
4. A reference, when one exists: an issue, an upstream bug, a spec or a doc page.

When a case needs an explanation, give the full explanation. There is no length limit. Follow [prose](../../prose/SKILL.md): common words, active voice and one idea per sentence.

## Where and how it looks

- Put each comment next to the line it explains, inside the function. Do not collect all the explanations at the top of the function.
- Put a blank line above a comment of 3 or more lines.
- Split a long comment into short paragraphs, with an empty comment line between them.

```go
// A hijacked TCP connection can stay idle for a long time, for example
// during a long command that writes no output. Some networks then close it
// with ECONNTIMEOUT, and the client cannot know its state. TCP keepalive
// prevents this unless the connection is really broken.
//
// See tcp(7) for the keepalive settings.
if tcpConn, ok := conn.(*net.TCPConn); ok {
	_ = tcpConn.SetKeepAlive(true)
	_ = tcpConn.SetKeepAlivePeriod(30 * time.Second)
}
```

This example is adapted from [moby](https://github.com/moby/moby/blob/master/client/hijack.go#L60-L69).

Separate the steps of a function with blank lines, not with comments:

```python
def resize(self, memory_mib):
	self.check_running()
	self.check_capacity(memory_mib)

	self.memory_mib = memory_mib
	self.save()

	MetalClient(self.server).resize(self.name, memory_mib)
```

## Do not

- Do not describe a past bug, the change that fixed it or the old code. Put that in the commit message. Describe the failure the code prevents now.
- Do not add a comment that only names the next block, such as `# validate input`. A blank line between blocks is enough.
- Do not repeat what the code says. A better name or a smaller function often removes the need for a comment.
- Add a comment at the top of a file only when the file needs context that its name does not give.
- Start a docstring with one sentence that says what the code does. Put the explanation of a strange case in a comment next to the line it explains.
- In Go, keep one package comment for each package and a doc comment for each exported declaration. Start it with the name.
- Make docs describe current behavior. Link to the source of a fact instead of repeating it.

## Check

Run `dotkit lint comments`. It finds comments that narrate the change, repeat the code or are commented-out code, and large comments with no blank line above. For each finding, fix the comment or keep it and explain why. Then read the other added comments and ask: would a new engineer miss this line?
