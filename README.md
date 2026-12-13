# dot

Tanmoy's skill pack for Claude Code, Codex and pi. Its 28 skills help you understand, design, clean and ship code. The `dotkit` CLI runs the checks that a script does better than a model.

## How skills start

The agent loads a skill when your request matches it. You can also start it yourself.

| Tool | Start a skill | How the agent finds skills |
|---|---|---|
| Claude Code | `/dot:<name>` | A start-up hook adds the skill list to each session. It also adds `.tmp/` to `.git/info/exclude`, so the scratch files of the skills stay out of git in this clone only. A prompt hook names the skill whose trigger words your prompt uses, when the session has not loaded it. A stop hook stops a reply that gives you a `!` command to run after you approved the change. |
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

| Group | Skill | Use it to |
|---|---|---|
| Understand | `how` | Explain how code works now, step by step, with an ASCII diagram |
| | `why` | Explain why code has its design, from commits and pull requests |
| | `explain` | Teach a part of the codebase to a novice |
| | `figure-out` | Find a bug's cause, plan a feature or improve a slow path |
| Design | `erd` | Draw an ASCII ERD of tables or DocTypes |
| | `doctype-design` | Design or review a lean Frappe DocType form |
| | `mockup` | Show screen options before UI code |
| | `state-chart` | Draw a lifecycle and find its bugs |
| | `formal-verify` | Model a system in PlusCal and check it with TLC |
| | `diagram` | Draw a hand-drawn style PNG and SVG diagram |
| Clean | `simplify` | Make code smaller and clearer, with better names |
| | `test` | Plan and write the few tests that catch real defects, and prove each one |
| | `no-compat` | Remove shims, aliases and fallbacks |
| | `prose` | Write text in Simplified Technical English |
| Safety | `blast-radius` | Find what a change can break outside its diff |
| | `correct` | Stop mistakes that come back, with a check or a test |
| Ship | `ship-it` | Clean up, review, commit and ship in one flow, with one stop |
| | `commit` | Plan small conventional commits |
| | `pr` | Write and raise a pull request, with backports |
| | `review` | Review your own work, with a Codex second opinion |
| | `pr-comments` | Keep a pull request green: review comments, failed checks and conflicts |
| | `pr-review` | Review another person's pull request |
| Operate | `rollout` | Change many servers in batches, with a health check between batches |
| | `benchmark` | Measure CPU, network, disk or object store speed, and compare with saved results |
| Other | `overnight` | Work through a list of items while you are away |
| | `recall` | Find a past Claude Code, Codex or pi session and what it found |
| | `audit-installed-skills` | Find installed skills that are unused, never loaded, too big or often corrected |
| | `show` | Open a file, diff or editor in a kitty overlay or split |
| | `handover` | Write a prompt so another agent can continue |
| | `work-log` | Summarize your work for a week or a month |
| | `dot` | List the skills and choose the right one |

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
dotkit benchmark record|show|compare  save system benchmark results outside the repo and compare two of them
dotkit lint <rule>                comments, compat, names, complexity, prose, tests, commit
dotkit chart <file.mmd>           ASCII state chart
dotkit tla check|chart|scaffold   PlusCal and TLC, state chart, property tests
dotkit pr threads|reply|resolve   pull request review threads
dotkit show <file> [--split]      file, --diff or --edit in a kitty overlay or split pane
dotkit hook route|handback         Claude Code prompt and stop hooks of the plugin
dotkit review                     Codex second opinion after your own review (Sol for code, Luna for text), skips when Codex is not available
```
