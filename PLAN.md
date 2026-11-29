# dot plan

## Shape

```
dot/
  .claude-plugin/plugin.json      Claude Code plugin, skills show as /dot:<name>
  bin/dotkit                       `dotkit`: one Python CLI, stdlib only, all deterministic checks
  skills/<name>/SKILL.md          short, imperative, STE
  skills/<name>/references/*.md   loaded only when needed
```

- Claude Code: install as a local plugin. Codex: symlink `skills/*` into `~/.codex/skills`. Symlink `bin/dotkit` into `~/.local/bin`.
- Skills call `dotkit <command>` for checks. The CLI prints findings. The skill decides what to do.
- A broad skill loads one category and the leaves it needs. No recursive routing.

## Skills

| Kind | Skill | Job | `dot` command |
|---|---|---|---|
| Index | `dot` | List skills, when to use each | `dotkit index` (also checks broken skill links) |
| Broad | `figure-out` | Router: bug, feature, investigate, perf | `dotkit log` (append-only log) |
| Understand | `why` | Reason from commits, blame, PRs. Mark guesses. | `dotkit why <path:line>` |
| | `how` | How X works, step by step, small ASCII diagram | - |
| Design | `erd` | ASCII ERD for new or changed tables | `dotkit erd <doctype dir>` |
| | `doctype-design` | Lean, balanced DocType layout | `dotkit doctype <json>`: ASCII layout + lint |
| | `mockup` | ASCII layout first, then several HTML variants (in moki when it is connected) | - |
| | `state-chart` | Mermaid state chart, rules, bug paths (from tanmoy-state-chart) | - |
| | `formal-verify` | TLA+ model, TLC, chart, property tests | `dotkit tla check / chart / scaffold` |
| | `diagram` | Hand-drawn roughjs diagram, render and fix loop | `dotkit diagram` (renders) |
| Clean | `simplify` | Smaller code, full names, few comments, YAGNI, existing pattern | `dotkit lint complexity / names / comments` |
| | `no-compat` | Remove shims, fallbacks, old-behavior traces | `dotkit lint compat` |
| | `prose` | STE, no em dash, no hard wrap | `dotkit lint prose` |
| Safety | `blast-radius` | Find breakage outside the diff, prove the safety fact by running code | - |
| | `correct` | Stop repeated mistakes with structure, types, checks or tests | - |
| Ship | `commit` | Plan small conventional commits, stage one, wait for "next" | `dotkit lint commit`: checks the message format, no co-author line |
| | `pr` | Short Problem / Solution description | - |
| | `pr-comments` | Read bot comments. Fix the valid ones. Reply to and resolve the rest. Repeat until clear. | `dotkit pr threads <pr>` |
| | `review` | Own review first, then a focused Codex second opinion when available | `dotkit review` (skips without Codex) |
| | `pr-review` | Review another person's PR by link, repo rules, draft comments, post as pending | `dotkit review --pr`, `dotkit pr threads` |
| Misc | `handover` | Compact prompt for the next agent | - |
| | `work-log` | Weekly or monthly log from gh and fr | - |

## figure-out categories

- **bug:** Reproduce. Find the root cause. Fix at the root with the smallest diff, no patch or fallback. Then search for the same bug elsewhere. Keep a log.
- **feature:** Restate the requirement. Give 2 to 3 designs, recommend the simplest one that meets the scale. Backend: OOP, business logic apart from implementation, state as a finite-state machine (FSM), `erd` for tables, `doctype-design` for DocTypes. Frontend: `mockup` before code. Wait for approval.
- **investigate:** Read the code. Rank hypotheses. Test each one in order, reproduce. Report the cause and the fix, which `bug` or `feature` can then do. Keep a log.
- **perf:** Take a baseline. Do low-effort, high-gain changes first, fewest lines. Measure after each one. List skipped high-effort changes. Keep a log.

## formal-verify pipeline

1. Write the model in PlusCal inside `Spec.tla`. Give each label the name of its method in code, when one exists. Name each invariant.
2. `dotkit tla check`: translate PlusCal to TLA+ (`pcal.trans`), run TLC. Save each counterexample trace as JSON. When all invariants hold, say so and give the state count.
3. `dotkit tla chart`: state graph from TLC (`-dump dot`) to a state chart. Default output is ASCII in chat. HTML only for an artifact, a publish or a user request.
4. `dotkit tla scaffold --lang py|go`: Hypothesis `RuleBasedStateMachine` or Go `rapid` state machine. One rule for each action, one check for each invariant, a `to_model()` function from code state to model state. Replay each TLC trace as a test.
5. CrossHair: optional, for pure Python functions.

Renderers (decided 2026-11-29):
- ASCII: `dotkit chart`. Graphviz places boxes and routes edges with right angles. dotkit draws them as characters.
- HTML and pages: Pele SVG. roughjs hand-drawn (`dotkit chart --json | node rough.mjs`) only on request.

`state-chart` uses the same renderers. It shows ASCII in chat, not Mermaid source.

## Principles

One file, `principles.md`, at the plugin root. Short numbered rules: root cause, smallest diff, YAGNI, OOP, FSM for state, business logic apart from implementation, no compat, tests by the repo rule, propose first. Skills cite rules by name. No separate principle skills.

## Existing skills

`state-chart` and `prose` replace `tanmoy-state-chart` and `technical-writing`, and the old copies are removed. The rules of `code-style` are now **code-shape** in principles.md, and the old skill is removed. `tanmoy-publish` stays outside dot for now.

## Triggering

- Slash only: `figure-out`, ship skills, `formal-verify`, `handover`, `work-log`.
- Model can also start: understand, clean, `diagram`, `state-chart`, `doctype-design`.
- Each description has trigger phrases from the history and one "not for" line.

## Build order

1. Skeleton, `dot` CLI, `dotkit index`.
2. Leaves that `figure-out` uses: `why`, `how`, `erd`, `doctype-design`, `mockup`.
3. `figure-out`.
4. Clean skills and `dotkit lint`.
5. Ship skills.
6. `state-chart`, `formal-verify` (they share the ASCII renderer), `diagram`, `handover`, `work-log`.
7. Review each skill with Codex `gpt-6-luna` at medium effort. Test triggers on real prompts from the history.
