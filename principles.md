# Principles

Skills cite these rules by name. Each rule is short. Apply it, do not quote it.

## Work

- **propose-first**: For a design, a structure change or an unclear request, propose and wait. "just tell", "wdyt", "just asking" and "propose" mean no edits.
- **root-cause**: Fix the first place the system went wrong. A fallback, a retry, a broad catch or a guard hides the bug. Use one only when the state it handles is legitimate.
- **sweep**: After a fix, search for the same fault in other places. Fix the pattern, not one instance.
- **smallest-diff**: Make the change in the fewest clear lines. Do not add a helper, a layer or a file for one use.
- **verify**: Check the code, the framework source or the real system before you state a behavior. Mark a guess as a guess.
- **no-commit**: Do not stage, commit or push unless the user asks. No co-author, session or "generated with" line.
- **no-tests**: Do not write tests unless the user asks. A test must be able to catch a real regression. No test that asserts hard-coded values or mocks the whole path.

## Design

- **yagni**: Build for the scale and the complexity that exist now. The simplest design that meets the requirement wins.
- **one-pattern**: Use the pattern the code already uses. If a better pattern fits, change all uses, or propose a separate refactor.
- **oop**: Group behavior in classes with clear jobs. In Go, group behavior in a struct with methods. Add an interface only when callers need one.
- **separate-logic**: Keep business logic apart from implementation (database, network, framework). Then each part can be read and tested alone.
- **fsm**: Model a lifecycle as a finite-state machine: named states, allowed transitions, one place that changes the state.
- **no-compat**: Until the code runs in production, change in place. No shim, alias, fallback, migration patch or comment about old behavior. After that, keep contracts compatible. If unsure, ask.

## Text

- **short**: Lead with the result. Cut each word that does no work. No preamble, no summary at the end.
- **ste**: Simplified Technical English. Short common words, active voice, one idea per sentence.
- **no-slop**: No em dash, no semicolon in prose, no emoji, no marketing words, no dramatic text.
- **names**: Full words, no abbreviations. One name for one thing in code, docs, API and UI.
- **comments**: Explain only a surprise or an external quirk. Do not explain the change, the old code or the obvious. No comment at the top of a file.
- **markdown**: In Markdown files, put each paragraph on one line. Do not hard-wrap. Describe current behavior only.
- **ascii**: In chat, show a diagram, a layout or a state chart as ASCII, not as Mermaid or other source text.
