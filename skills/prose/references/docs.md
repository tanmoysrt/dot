# Repo docs

Docs describe the system as it is now. They do not tell the story of how it was built.

## Before you write

1. Find the page that owns the fact. Search the docs for its main words. Change that page.
2. Make a new page only when no page owns the subject. Link to it from the nearest index or parent page.
3. Check each claim against the code, a test, the config or a command output.

## Write

- Change the text in place. Do not add an "update" note or a second section under the old one.
- Delete the text that the change makes wrong. Do not leave old and new behavior side by side.
- Keep each fact in one place. On other pages, link to it.
- Write for what the reader must do or know. Each page has one kind:

  | Kind | The reader wants to | Example |
  |---|---|---|
  | Tutorial | learn by doing it once | Create your first VM |
  | How-to | do one task | Recover a failed VM |
  | Reference | look up an exact fact | VM API fields |
  | Explanation | understand how and why | How VM networking works |

- Keep contracts, limits, failure modes, data-loss risks and warnings, also when you make a page shorter.
- Do not document what the code already says plainly, such as each argument of a simple function.

## Records of the past

Some text records the past on purpose: decision records, incident reports, changelogs and migration guides. Keep each kind in its own place, such as `docs/decisions/` or `docs/incidents/`. Do not rewrite a record as current state. When a decision is replaced, mark it as replaced and link to the new one.

When a change removes a reason that a reader still needs, put the reason in a decision record, not in the page about current behavior.

## Check

Run `dotkit docs <folder>`. Fix each broken link, broken anchor and orphan page that your change made. Read each history line it marks.

Before and after for one paragraph:

```
Before  Initially, the VM manager used polling to detect process exits. With the new runtime shim, this was changed, and it now uses pidfds.
After   The runtime shim watches each VM process with a pidfd. It detects the exit without polling.
```
