<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="dot" width="160">
  </picture>
</p>

<p align="center"><b>Skills that make a coding agent check facts, explain clearly and ship small, reviewed changes.</b></p>

<p align="center"><a href="#install">Install</a> · <a href="#use">Use</a> · <a href="#skills">Skills</a> · <a href="principles.md">Principles</a></p>

<p align="center"><img src="https://img.shields.io/badge/Claude%20Code-plugin-1E3A5F?style=flat" alt="Claude Code plugin"> <img src="https://img.shields.io/badge/Codex-skills-1E3A5F?style=flat" alt="Codex skills"> <img src="https://img.shields.io/badge/pi-skills-1E3A5F?style=flat" alt="pi skills"> <img src="https://img.shields.io/badge/Antigravity-skills-1E3A5F?style=flat" alt="Antigravity skills"> <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-71717A?style=flat" alt="MIT License"></a></p>

---

**dot** is a pack of skills and shared [principles](principles.md) for Claude Code, Codex, pi and Antigravity. Each skill gives the agent the steps for one task. Examples are finding the cause of a bug, reviewing a change and writing a pull request.

## Install

Paste this prompt into your agent:

> Install dot globally from https://github.com/tanmoysrt/dot. Install its skills for this agent, add `dotkit` to `PATH` and install what it needs.

The skills run `dotkit`, a helper CLI that needs Python 3. Some skills also need Node 20 or later, `gh` or the Codex CLI.

<details>
<summary>Manual install and update</summary>

```sh
git clone https://github.com/tanmoysrt/dot.git "$HOME/dot"
mkdir -p "$HOME/.local/bin" && ln -s "$HOME/dot/bin/dotkit" "$HOME/.local/bin/dotkit"
```

- **Claude Code:** `claude plugin marketplace add "$HOME/dot"`, then `claude plugin install dot@dot`
- **Codex:** `mkdir -p "$HOME/.codex/skills"`, then `for skill in "$HOME/dot/skills/"*; do ln -sfn "$skill" "$HOME/.codex/skills/"; done`
- **pi:** add the full path of `dot/skills` to `skills` in `~/.pi/agent/settings.json`, then run `/reload`
- **Antigravity:** add `{ "path": "/path/to/dot/skills" }` to `entries` in `~/.gemini/config/skills.json`, then start a new session

To update, run `git -C "$HOME/dot" pull`. Then:

- **Claude Code:** `claude plugin marketplace update dot`, then `claude plugin update dot@dot`
- **Codex:** run the link command again, and remove the links to folders that no longer exist
- **pi:** run `/reload`
- **Antigravity:** start a new session

</details>

## Use

A skill loads when your prompt matches it. To call one directly, use `/dot:<name>` in Claude Code, `$<name>` in Codex, `/skill:<name>` in pi or `/<name>` in Antigravity.

> /dot:figure-out Find why the save request fails. Propose a fix before you edit code.

## Skills

| | Skill | Use it to |
|---|---|---|
| Understand | [`how`](skills/how/SKILL.md) | Explain how code works or why it has its design, for an expert or a beginner |
| | [`figure-out`](skills/figure-out/SKILL.md) | Find the cause of a bug, plan a feature or fix a slow path |
| | [`blast-radius`](skills/blast-radius/SKILL.md) | Find what a change can break, and prove the safe case by running code |
| Design | [`diagram`](skills/diagram/SKILL.md) | Draw PNG and SVG diagrams, ASCII ERDs or state charts |
| | [`mockup`](skills/mockup/SKILL.md) | Show layout options before you write UI code |
| | [`doctype-design`](skills/doctype-design/SKILL.md) | Design or review a lean Frappe DocType form |
| | [`formal-verify`](skills/formal-verify/SKILL.md) | Model a system in PlusCal and check it with TLC |
| Build | [`simplify`](skills/simplify/SKILL.md) | Make code smaller, fix names and remove legacy shims |
| | [`test`](skills/test/SKILL.md) | Write a few tests, and prove that each one fails when its bug is present |
| | [`correct`](skills/correct/SKILL.md) | Stop a repeated mistake with a type, a check or a test |
| Ship | [`review`](skills/review/SKILL.md) | Review your own work, with a Codex second opinion |
| | [`commit`](skills/commit/SKILL.md) | Plan and stage small conventional commits |
| | [`pr`](skills/pr/SKILL.md) | Write and open a pull request, with backports |
| | [`ship-it`](skills/ship-it/SKILL.md) | Clean up, review, commit and open a pull request or a release |
| PRs | [`pr-review`](skills/pr-review/SKILL.md) | Review another person's pull request |
| | [`pr-comments`](skills/pr-comments/SKILL.md) | Fix review threads, failed checks and conflicts |
| | [`pr-explain`](skills/pr-explain/SKILL.md) | Turn a pull request into a visual page with animated walkthroughs |
| Write | [`prose`](skills/prose/SKILL.md) | Write docs and messages in Simplified Technical English, or audit a docs tree |
| | [`artifact`](skills/artifact/SKILL.md) | Write a plan, report or guide as one self-contained HTML page |
| | [`social`](skills/social/SKILL.md) | Make X or LinkedIn images, videos and posts |
| Operate | [`rollout`](skills/rollout/SKILL.md) | Change many hosts in batches, with a health check after each batch |
| | [`benchmark`](skills/benchmark/SKILL.md) | Measure system speed and compare with saved results |
| Sessions | [`overnight`](skills/overnight/SKILL.md) | Work through a long list while you are away, until each item is checked |
| | [`handover`](skills/handover/SKILL.md) | Write a short prompt for the next session |
| | [`recall`](skills/recall/SKILL.md) | Find a past Claude Code, Codex or pi session |
| | [`work-log`](skills/work-log/SKILL.md) | Summarize your shipped work for a week or a month |
| | [`audit-installed-skills`](skills/audit-installed-skills/SKILL.md) | Find unused or often corrected skills from past sessions |
| | [`show`](skills/show/SKILL.md) | Open a file, image, PDF or diff in kitty |
| | [`dot`](skills/dot/SKILL.md) | List the skills and pick the right one |

## Update

Ask your agent to update dot.

## License

[MIT](LICENSE)
