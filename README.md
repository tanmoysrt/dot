# dot

dot is a pack of 33 skills for Claude Code, Codex, pi and Antigravity. Skills give the agent steps for tasks such as code review, bug checks and design.

Use dot to get evidence before a fix. Get a proposal before a design change. Run checks before you ship. The shared [principles](principles.md) set these rules.

## Install

Clone the repo:

```sh
git clone https://github.com/tanmoysrt/dot.git "$HOME/dot"
```

Choose an agent below. Claude Code hooks and dotkit need Python 3.11 or later.

**Claude Code**

```sh
claude plugin marketplace add "$HOME/dot"
claude plugin install dot@dot
```

**Codex**

```sh
mkdir -p "$HOME/.codex/skills"
for skill in "$HOME/dot/skills/"*; do ln -sfn "$skill" "$HOME/.codex/skills/"; done
```

**pi**

Add the absolute path to `dot/skills` to the `skills` list in `~/.pi/agent/settings.json`. For example, use `/home/alex/dot/skills`. Then run `/reload`.

**Antigravity**

Add the absolute path to `dot/skills` to the `entries` list in `~/.gemini/config/skills.json`. Make the file if it does not exist:

```json
{
  "entries": [
    { "path": "/home/alex/dot/skills" }
  ]
}
```

Then start a new session.

## Start with one task

Start a new session in your project. Choose a skill or name one directly:

| Agent | Choose a skill | Start a named skill |
|---|---|---|
| Claude Code | `/dot:dot` | `/dot:<name>` |
| Codex | `/skills` | `$<name>` |
| pi | `/skill:dot` | `/skill:<name>` |
| Antigravity | `/dot` | `/<name>` |

For example, in Claude Code:

> /dot:figure-out Investigate why the save request fails. Propose a fix before you edit code.

The agent checks possible causes and logs each test. Its reply gives the cause, evidence, rejected causes, proposed fix and the path to the log. It waits for approval before it applies the fix.

## Choose a skill by task

| Task | Skill | Use it to |
|---|---|---|
| Understand code | `how` | Explain how code works now, step by step, with an ASCII diagram, also for a beginner |
| | `why` | Explain why code has its design, from commits and pull requests |
| Find a cause or plan a change | `figure-out` | Find a bug's cause, plan a feature, split a large goal or improve a slow path |
| Design data, forms or screens | `erd` | Draw an ASCII ERD of tables or DocTypes |
| | `doctype-design` | Design or review a lean Frappe DocType form |
| | `mockup` | Show screen options before UI code |
| Check a lifecycle or draw a system | `state-chart` | Draw a lifecycle and find its bugs |
| | `formal-verify` | Model a system in PlusCal and check it with TLC |
| | `diagram` | Draw a hand-drawn style PNG and SVG diagram |
| Write a page for people | `artifact` | Write a plan, report or guide in MDX and build one consistent, self-contained HTML page |
| Make a social media post | `social` | Make an X or LinkedIn image or short video of code, a diagram, a chart, a launch or a web app feature, with post text that Codex writes and checks |
| Clean code, tests, text or docs | `simplify` | Make code smaller and clearer, with better names |
| | `test` | Plan and write the few tests that catch real defects, and prove each one |
| | `no-compat` | Remove shims, aliases and fallbacks |
| | `prose` | Write text in Simplified Technical English, and keep repo docs current |
| | `refactor-docs` | Audit a whole docs tree and merge, move or remove pages, with approval |
| Check risk or stop repeat mistakes | `blast-radius` | Find what a change can break outside its diff |
| | `correct` | Stop mistakes that come back, with a check or a test |
| Review and ship work | `review` | Review your own work, with a Codex second opinion |
| | `commit` | Plan small conventional commits |
| | `pr` | Write and raise a pull request, with backports |
| | `ship-it` | Clean up, review, commit and ship in one flow, with one stop |
| Review or fix a pull request | `pr-review` | Review another person's pull request |
| | `pr-explain` | Explain a pull request as a visual page, with animated walkthroughs of its flow and algorithm |
| | `pr-comments` | Keep a pull request green: review comments, failed checks and conflicts |
| Change servers or measure speed | `rollout` | Change many servers in batches, with a health check between batches |
| | `benchmark` | Measure CPU, network, disk or object store speed, and compare with saved results |
| Find past work or audit skills | `recall` | Find a past Claude Code, Codex or pi session and what it found |
| | `audit-installed-skills` | Find installed skills that are unused, never loaded, too big or often corrected |
| Work across sessions | `overnight` | Work through a list of items while you are away |
| | `handover` | Write a prompt so another agent can continue |
| | `work-log` | Summarize your work for a week or a month |
| Show a file or choose a skill | `show` | Open a file, diff or editor in a kitty overlay or split |
| | `dot` | List the skills and choose the right one |

See [skills](skills) for each skill's steps and requirements. Run `dotkit index` to list skills and check links.

## How skills start

The agent can load a skill when your request matches its description. You can also start a skill with the commands above.

The Claude Code plugin adds three hooks:

- At session start, it lists the skills and tells the agent to load one that fits. A dot skill comes before a built-in or Anthropic skill that also fits. It also excludes `.tmp/` from Git in that clone.
- After a prompt, it points to matching skills that the session has not loaded. The trigger words can have other words between them, and a negated request, such as "no mockup", gets no hint. The agent decides whether a skill fits.
- Before a reply ends, it stops a reply that gives you a `!` command for a change the agent can make itself. The reply passes when you asked for the command, when a tool call was blocked, or when the command needs a login or `sudo`.

Codex reads skills from `~/.codex/skills`. pi reads the configured `skills` folders. Antigravity reads the folders in `~/.gemini/config/skills.json`. These installs do not add the Claude Code hooks.

## dotkit

dotkit is the command-line tool for the skills. Scripts make repeat checks and measurements more consistent than a model.

To put dotkit on your command path:

```sh
mkdir -p "$HOME/.local/bin"
ln -s "$HOME/dot/bin/dotkit" "$HOME/.local/bin/dotkit"
```

Make sure `~/.local/bin` is on `PATH`. Run `dotkit --help` or `dotkit <command> --help` for syntax.

| Command | Job |
|---|---|
| `index`, `exclude-tmp` | List skills and check links, or exclude `.tmp/` from Git locally |
| `log`, `why` | Keep a work log, or find commits and pull requests behind code |
| `docs` | Find broken links and anchors, orphan pages, repeated paragraphs and history notes in a docs folder |
| `doctype`, `erd` | Check a Frappe DocType form, or draw its data links |
| `bench`, `benchmark` | Compare command times with the first result, or save and compare system benchmark results |
| `lint` | Check comments, compatibility code, names, complexity, prose, tests or commit text |
| `chart`, `tla` | Draw state charts, or check models and create property test files |
| `pr`, `review` | Manage pull request threads and checks, or ask Codex for a second review |
| `show` | Open a file, diff or editor in kitty |
| `social` | Render a post image or video from HTML, draft post text with Codex, check its facts, count its length, add music to a video and build a gallery to pick from |
| `rollout` | Track batches of targets and their status |
| `recall`, `skill-audit` | Find past sessions, or check installed skills and the plugin hooks against them |
| `hook` | Run the Claude Code prompt or stop hook, or replay past prompts through the prompt hook |

### Requirements by feature

- Install: Git and your chosen agent.
- dotkit and Claude Code hooks: Python 3.11 or later.
- Git history and GitHub tasks: `git` and `gh`, with GitHub access for `gh`.
- State chart layout: Graphviz (`dot`).
- TLA+ checks: Java and `tla2tools.jar`. Set `TLA2TOOLS_JAR` to the jar path.
- Diagram and state chart images: Node and npm. The render scripts download packages on first use.
- Social post images and videos: Playwright for Python with Chromium, and `ffmpeg`. Post text needs Codex. The reader review uses Antigravity when `agy` is installed.
- File display: kitty. A second review needs Codex. dotkit skips the second review when Codex cannot run.

## Updates

Run `git -C "$HOME/dot" pull` to update the clone. For Claude Code, then run:

```sh
claude plugin marketplace update dot
claude plugin update dot@dot
```

For Codex, run the `ln -sfn` loop from the Codex install step again, so that new skills get a link. Restart Claude Code, Codex and Antigravity sessions. Run `/reload` in pi.

For contributors, [CLAUDE.md](CLAUDE.md) lists the version and release steps.
