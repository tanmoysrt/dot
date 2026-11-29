# Perf

Measure first. Do cheap changes with a large gain first. Measure after each change.

1. **Goal.** Name the metric and the target, such as "p95 of `/api/x` under 200 ms". Ask if it is not clear.
2. **Baseline.** Measure before you change anything:
   ```
   dotkit bench <slug> --label baseline --runs 10 -- <command>
   ```
   Use the same input and the same machine for each run. For code that is not a command, use the language tool:
   - Python: `python -m cProfile -s cumtime`, `py-spy top`
   - Go: `go test -bench . -benchmem -count 10`, `go tool pprof`
   - SQL: `EXPLAIN ANALYZE`, the slow query log
3. **Profile.** Find where the time or memory goes. Do not guess.
4. **Ideas.** List each idea with its effort (lines added and removed) and its expected gain. Sort: low effort and high gain first.
5. **One change at a time.** Make the change. Run `dotkit bench <slug> --label "<change>" -- <command>`. It compares the result with the baseline. Keep the change if the gain is larger than the noise. Otherwise revert it. Log each result.
6. **Stop** when the target is met, or when only high-effort, low-gain ideas remain. Do not do those. List them.

## Reply

```
Change            Before    After    Lines (+/-)
baseline          840 ms
cache plan        840 ms    310 ms   +6
batch query       310 ms    190 ms   +12 -9
Skipped: rewrite serializer (high effort, about 5% gain)
```
