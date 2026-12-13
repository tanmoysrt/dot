# Test plan

Show this plan before you write tests. Keep each cell short. Leave a row out when it has nothing.

```
Test plan: <unit>. <N> logic tests and <M> real-path tests. <Replaces K weak tests.>

Why        <what the current tests miss, with one real failure path>
Refactor   <the function or class you move out, its signature and job. "None" when the code is testable>

| Test | Input | Expected | Catches |
|---|---|---|---|
| <behavior in words> | <literal input> | <literal result or stored state> | <the defect> |

Removed     <weak tests you delete or change, and which new test covers each>
Proof       <how you make each defect, run the tests and restore the code>
Not tested  <what is left out and why, such as "covered by the Go tests in metal/">
```

## Report after the tests

```
| Test | Defect made | On the defect | On the correct code |
|---|---|---|---|
| exactly 15 min silence is lost | >= changed to > | fails on its check | passes |

Command   <the focused test command>, <N> tests, <time>
Restored  git diff shows only the planned files
```

## Example: a mocked method hides a swapped order

`test_restore_marks_the_destination_lost_before_it_restarts_the_source` patches `update` and `settle`, which are methods of the class under test. It checks that the calls happened. If the order of the update and the source restart is swapped, it still passes. A crash between the two then leaves `error_code` empty, and the returned destination can be committed. The VM then runs on 2 hosts.

Plan:

```
Refactor   restore_refusal(facts, now) -> str | None   "finished", "committed", "destination_reporting" or None
           is_destination_lost(last_report_at, now)    true after 15 minutes with no report

| Test | Input | Expected | Catches |
|---|---|---|---|
| committed destination is refused | VM on m2, destination m2 | "committed" | split brain after commit |
| exactly 15 min silence is lost | report 15 min ago | True | > in place of >= |
| 14 min silence is not lost | report 14 min ago | False | the window is too short |
| marked lost before the source restarts (real DB) | fake source client reads the row when called | row is canceling/destination_lost at call time, then failed. active_migration is empty | swapped order, lost commit, lock not released |
```

## Example: a change-detector check

A test checks the timeouts `[3600, 1200, 1200]`, which copy the constants. When someone tunes a timeout, the test fails, but no defect exists. Remove the check. Test the behavior the name promises: start one Metald job, then expect the second one to be refused.

## Example: no test is the right answer

A new settings field only stores a value, and the form already checks its type. A test would repeat the DocType JSON. Say so, and name the test that covers the code that reads the field.
