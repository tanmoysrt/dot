# dot

Tanmoy's skill pack for Claude Code and Codex. Skills run as `/dot:<name>`. The `dotkit` CLI does the checks that a script can do better than a model.

## Install

```sh
claude plugin marketplace add ~/Desktop/experiments/dot
claude plugin install dot@dot
ln -s ~/Desktop/experiments/dot/bin/dotkit ~/.local/bin/dotkit
for skill in ~/Desktop/experiments/dot/skills/*; do ln -sfn "$skill" ~/.codex/skills/; done
```

`dotkit` needs Python 3.11 or later, `git`, `gh` and Graphviz (`dot`). `dotkit tla` needs Java and `tla2tools.jar` (set `TLA2TOOLS_JAR`). The diagram and state chart renderers need Node.

## Skills

Run `/dot:dot` or `dotkit index` for the list. In Claude Code, a start-up hook adds this list to each session, so the model can find the right skill before it starts a task. The shared rules are in [principles.md](principles.md).

| Group | Skills |
|---|---|
| Understand | `why`, `how`, `explain`, `figure-out` |
| Design | `erd`, `doctype-design`, `mockup`, `state-chart`, `formal-verify`, `diagram` |
| Clean | `simplify`, `no-compat`, `prose` |
| Safety | `blast-radius`, `correct` |
| Ship | `commit`, `pr`, `pr-comments`, `review`, `pr-review` |
| Other | `handover`, `work-log`, `dot` |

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
dotkit review                     Codex second opinion after your own review (Sol for code, Luna for text), skips when Codex is not available
```
