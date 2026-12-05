# Performance description

A performance change has the sections of a bug fix, plus Benchmark. When it adds a feature, use the feature sections, plus Benchmark.

```
Fixes #<issue>

## Problem
<what was slow, with the number>

## Cause
<where the time or memory went, from the profile>

## Fix
<what the change does>

## Benchmark
| Case | Before | After |
|---|---|---|
| <command or endpoint, input size> | 840 ms | 190 ms |
| memory, same case | 120 MB | 135 MB |

<how it was measured: machine, runs, tool, such as `dotkit bench`>
```

- Put `Fixes #<issue>` or `Closes #<issue>` on the first line only when an issue exists.
- Use the same input and machine for before and after.
- Give each number its scope: for one request or in total, idle or under load, for one core or all cores.
- Add a row, with both values, for each metric that got worse.
