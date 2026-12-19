---
name: test
description: Plan and write the few tests that catch real defects, and prove each one fails on its defect. Refactor first when the logic cannot run without heavy mocks. Use for /dot:test, "write tests", "add tests", "add a regression test", "test plan", "meaningful tests", "too many mocks", "weak tests" or "refactor for testability". Not for running the existing tests or fixing a failed CI check. Use pr-comments.
---

# Test

Write the smallest set of tests that fails when the behavior is wrong. A test that cannot fail for a wrong result costs upkeep and gives false trust.

## Non-negotiables

- Follow [principles.md](../../principles.md): **tests**, **separate-logic**, **verify**, **numbers**.
- Write tests only when the user asks or the repo rule requires them.
- Each test names the defect it catches. When you cannot name a realistic defect, do not write the test.
- Take each expected value from the requirement, written as a literal. Do not compute it with production code or a copy of its logic.
- Test behavior through a public entry point. Do not check private state or the order of internal calls, unless that order is the contract.
- Keep the rule under test real. Use, in this order: the real dependency, a fake with state, a stub for one input or one failure, a mock. Do not mock a method of the class under test.
- Check the result or the stored state. A check that a mock was called is enough only when the call to an external system is the contract, such as "deletes the token on the provider".
- Set no coverage or test count target. Do not add a test only to cover lines.
- Do not weaken, skip or delete a check to make a test pass.

## Steps

1. Read the repo test rule, the runner and the existing tests, fakes and fixtures. Reuse them.
2. Write the contract: the behavior, its rules and its failure cases. Mark what the code does that the requirement does not say. Ask about it, and do not encode it.
3. List realistic defects. Examples: a wrong boundary, a missing check, a swapped order, a lost commit or a leaked lock. Also an ignored error, or a second run that changes the state. Cross out the ones that existing tests already catch.
4. Sometimes the logic cannot run without patches of the code under test. Then plan a refactor first by [simplify](../simplify/SKILL.md). Move the decision into a function or class with no database, network or framework code. Keep a thin wrapper for the side effects. Do not add an interface only for tests.
5. Read [plan.md](references/plan.md) before you write the test plan. Show the plan in its format and wait for approval. Do not ask again when an approved proposal already has the plan, or when the user said "fix it" or "write the tests".
6. Do the refactor with no behavior change. Run the existing tests.
7. Write the tests. Test the logic with fixed literal cases, and use a table of cases for one contract. Add a test on the real path, such as the API with a real database, only for a wiring defect that no existing test catches.
8. Prove each test. Make its defect in the code, such as `>=` to `>`. Run the focused tests and see the named test fail on its check, not on an import or setup error. Then restore the code. For a bug fix, run the test on the old code. Run `git diff` to confirm that no defect stays.
9. Run `dotkit lint tests` on the changed tests. Fix each finding, or say why the call check is the contract.
10. Run the focused tests and the suite of the changed module.

## Reply

Give the table of tests, each with the defect you made and its result. Then give the command and its result, and what is not tested and why. Use the format in [plan.md](references/plan.md).
