# dot

Tanmoy's skill pack for Claude Code, Codex and pi. Its 25 skills help you understand, design, clean and ship code. The `dotkit` CLI runs the checks that a script does better than a model.

## How skills start

- **auto**: the agent loads the skill when your request matches it. You can also start it yourself.
- **slash**: the skill starts only when you type it.

| Tool | Start a skill | How the agent finds skills |
|---|---|---|
| Claude Code | `/dot:<name>` | A start-up hook adds the skill list to each session. |
| Codex | `$<name>` or `/skills` | Codex reads the skill list from `~/.codex/skills`. |
| pi | `/skill:<name>` | pi reads the `skills` folder. Run `/reload` after a change. |

## Install

```sh
# Claude Code
claude plugin marketplace add ~/Desktop/experiments/dot
claude plugin install dot@dot

# Codex
for skill in ~/Desktop/experiments/dot/skills/*; do ln -sfn "$skill" ~/.codex/skills/; done

# pi: add the folder to "skills" in ~/.pi/agent/settings.json
#   "skills": ["/home/<user>/Desktop/experiments/dot/skills"]

# dotkit
ln -s ~/Desktop/experiments/dot/bin/dotkit ~/.local/bin/dotkit
```

`dotkit` needs Python 3.11 or later, `git`, `gh` and Graphviz (`dot`). `dotkit tla` needs Java and `tla2tools.jar` (set `TLA2TOOLS_JAR`). The `diagram` and `state-chart` skills need Node to draw images.

## Update

After a change to a skill, raise `version` in `.claude-plugin/plugin.json`, then run:

```sh
claude plugin marketplace update dot && claude plugin update dot@dot
```

Restart open sessions. Codex and pi read the files directly, so they need only a new session or `/reload`.

## Skills

Run `/dot:dot` or `dotkit index` for the full list.

| Group | Skill | Starts | Use it to |
|---|---|---|---|
| Understand | `how` | auto | Explain how code works now, step by step, with an ASCII diagram |
| | `why` | auto | Explain why code has its design, from commits and pull requests |
| | `explain` | auto | Teach a part of the codebase to a novice |
| | `figure-out` | slash | Find a bug's cause, plan a feature or improve a slow path |
| Design | `erd` | auto | Draw an ASCII ERD of tables or DocTypes |
| | `doctype-design` | auto | Design or review a lean Frappe DocType form |
| | `mockup` | auto | Show screen options before UI code |
| | `state-chart` | auto | Draw a lifecycle and find its bugs |
| | `formal-verify` | slash | Model a system in PlusCal and check it with TLC |
| | `diagram` | auto | Draw a hand-drawn style PNG and SVG diagram |
| Clean | `simplify` | auto | Make code smaller and clearer, with better names |
| | `no-compat` | slash | Remove shims, aliases and fallbacks |
| | `prose` | auto | Write text in Simplified Technical English |
| Safety | `blast-radius` | auto | Find what a change can break outside its diff |
| | `correct` | slash | Stop mistakes that come back, with a check or a test |
| Ship | `commit` | slash | Plan small conventional commits |
| | `pr` | slash | Write and raise a pull request |
| | `review` | slash | Review your own work, with a Codex second opinion |
| | `pr-comments` | slash | Triage review comments from bots and people |
| | `pr-review` | slash | Review another person's pull request |
| Other | `overnight` | slash | Work through a list of items while you are away |
| | `show` | auto | Open a file, diff or editor in a kitty overlay or split |
| | `handover` | slash | Write a prompt so another agent can continue |
| | `work-log` | slash | Summarize your work for a week or a month |
| | `dot` | auto | List the skills and choose the right one |

## Principles

All skills follow the shared rules in [principles.md](principles.md): how to work, how to design code and how to write text. Each rule has a name, such as **verify** or **code-shape**, and skills cite rules by name.

## dotkit

```
dotkit index                      list skills, check links
dotkit log <slug> "<entry>"       append-only work log
dotkit why <path>:<lines>         commits and pull requests behind lines
dotkit doctype <file.json>        DocType form as ASCII like the browser, with balance checks (--doc for a record)
dotkit erd <folder> --only ...    ASCII ERD of DocTypes
dotkit bench <slug> -- <command>  time a command against a baseline
dotkit lint <rule>                comments, compat, names, complexity, prose, commit
dotkit chart <file.mmd>           ASCII state chart
dotkit tla check|chart|scaffold   PlusCal and TLC, state chart, property tests
dotkit pr threads|reply|resolve   pull request review threads
dotkit show <file> [--split]      file, --diff or --edit in a kitty overlay or split pane
dotkit review                     Codex second opinion after your own review (Sol for code, Luna for text), skips when Codex is not available
```
