# Perf

For a benchmark of a machine, a network or a store, not of one code path, use [benchmark](../../benchmark/SKILL.md).

Measure each change. Give the user before and after results and skipped ideas.

## Non-negotiables

- Do not guess where time or memory goes. Profile it.
- Use the same input and machine for each run.

## Steps

1. Name the metric and target, such as "p95 of `/api/x` under 200 ms". Ask if it is unclear.
2. Measure the baseline before changing anything:
   ```
   dotkit bench <slug> --label baseline --runs 10 -- <command>
   ```
   For code that is not a command, use the language tool:
   - Python: `python -m cProfile -s cumtime`, `py-spy top`
   - Go: `go test -bench . -benchmem -count 10`, `go tool pprof`
   - SQL: `EXPLAIN ANALYZE`, the slow query log
3. Profile where time or memory goes.
4. List each idea with effort (lines added and removed) and expected gain. Sort low effort and high gain first.
5. Make one change at a time. Run `dotkit bench <slug> --label "<change>" -- <command>`. It compares the result with the baseline. Log each result.
6. Revert a change if its gain is not larger than the noise.
7. Stop when the target is met or only high-effort, low-gain ideas remain. List those ideas.

## Reply

```
Change            Before    After    Lines (+/-)
baseline          840 ms
cache plan        840 ms    310 ms   +6
batch query       310 ms    190 ms   +12 -9
Skipped: rewrite serializer (high effort, about 5% gain)
```
