# Benchmark method

## Plan

Show this before you run. Leave a row out when it has nothing.

```
Question       <what the numbers decide, and the gain that makes the change worth it>
Metric         <name, unit, higher or lower is better, where in the output it comes from>
Scope          <logical CPUs and workers, clients and streams, idle or under load>
Commands       <the exact command on each endpoint, and the tool versions>
Runs           <warm-up, duration of one run, number of measured runs>
Recorded       <the fields below for this kind of test>
Risk           <what the test takes from shared work, for how long, and the stop condition>
Cleanup        <each temporary setting and how you restore it>
Not measured   <what the plan leaves out, and why>
```

## Report

```
Verdict: <gain, loss, no change detected, inconclusive or not comparable>, with the numbers

| Scope | Before median [range] | After median [range] | Difference |
|---|---|---|---|
| 1 logical CPU, idle | 1.25 [1.22-1.26] GB/s, n=5 | 1.60 [1.58-1.61] GB/s, n=5 | +0.35 GB/s (+28%) |

Saved      <record IDs and the topic>
Limits     <what differs between the records, and what was not measured>
```

## Noise rule

Results with a different metric, unit or direction never compare. Convert the samples first. The noise limit is the larger range (maximum minus minimum) of the two records. `dotkit benchmark compare` applies it:

- The difference of the medians is inside the limit: "no change detected". This does not prove that the two are equal.
- The difference is larger, but the ranges overlap: "inconclusive". Plan more runs with a fixed count.
- The ranges do not overlap: a gain or a loss. Do not claim statistical confidence.

Start with 1 warm-up and 5 measured runs, each long enough for a sustained load. Where you can, run the before and after setups in turns, so that drift in heat or load hits both.

## Record

One record holds one metric, one setup and all its samples. Required: `label`, `host`, `metric`, `unit`, `better`, `scope`, `method.commands` and `samples`. Use a host alias, not an address. Keep commands free of secrets.

```json
{"label": "before", "host": "server-a", "metric": "sha256_throughput", "unit": "GB/s", "better": "higher",
 "scope": {"workers": 1, "logical_cpus": [0], "load": "idle"},
 "method": {"commands": ["taskset -c 0 openssl speed -seconds 3 -bytes 16384 -evp sha256"], "tool_version": "3.0.13", "warmup_runs": 1},
 "environment": {"cpu": "EPYC 7B13", "kernel": "6.8.0", "bios_mode": "Efficiency", "governor": "performance"},
 "samples": [1.22, 1.24, 1.25, 1.26, 1.25]}
```

Record these fields when they apply:

| Kind | Fields |
|---|---|
| All | exact commands on each endpoint, tool version, duration, warm-up, unit, where the number comes from in the output |
| CPU | CPU model and topology, SMT, NUMA node, logical CPUs used, governor, turbo, BIOS power mode, clock and temperature under load (`turbostat`) |
| Network | sender and receiver, same host or across hosts, protocol, MTU, packet size and its level (payload, IP or Ethernet frame), streams, received rate, loss |
| VM | hypervisor and version, vCPUs, where the vCPUs and the network backend run, disk cache mode |
| Disk | device, file system, I/O engine, block size, queue depth, direct or cached I/O, data size compared with RAM |
| Object store | software and version, object sizes, read and write mix, clients, replication or erasure coding, where the clients run |

## Mistakes to prevent

| Mistake | Prevention |
|---|---|
| The load generator is the limit | Watch the CPU of the client too. Add clients until the server number stops growing. |
| `taskset` is taken as isolation | `taskset` only limits where a process runs. Record other work on those CPUs, SMT siblings and interrupts. |
| Page cache speed reported as disk speed | Use direct I/O or a data set larger than RAM, and say which. Drop caches on a shared host only with approval. |
| A short turbo burst reported as sustained speed | Run long enough to reach a steady clock. Record clock and temperature. |
| Sent traffic reported as throughput | Report what the receiver got, with the loss. Test bandwidth and packet rate apart. |
| One p99 from medians of p99 | Give the percentile and how you combined the runs. |
| Two products compared on unequal setups | Use the same host, disks, replication and clients. List each difference. |
| Runs repeated until a good result | Fix the run count first. Keep every sample, also from failed runs. |
