# PlusCal

PlusCal looks like code. Its translator writes TLA+ in the same file, then TLC checks every order in which processes can run their steps.

## Non-negotiables

- A label (`Acquire:`) starts one atomic step. Everything up to the next label happens at once. Put a label where real code can be interrupted: a database write, network call or lock.
- `await <condition>;` blocks a process until the condition is true.
- `either ... or ... end either;` gives the system a choice, such as whether a call succeeds or fails.
- `with x \in S do ... end with;` picks any value from a set.
- Use `fair process` when a process must not stop forever. Add a liveness property, such as `<>[](holder = "none")`, to the config with `PROPERTY`.
- Model a crash or retry as an `either` branch.
- An invariant is a TLA+ expression over the variables. Define it after the algorithm.

## Steps

1. Write the PlusCal algorithm in this module format:

   ```
   ---- MODULE Lease ----
   EXTENDS Naturals, TLC
   CONSTANT Workers

   (* --algorithm lease
   variables holder = "none", writes = 0;

   process worker \in Workers
   begin
     Acquire:
       if holder = "none" then
         holder := self;
       end if;
     Write:
       if holder = self then
         writes := writes + 1;
       end if;
     Release:
       if holder = self then
         holder := "none";
       end if;
   end process;
   end algorithm; *)

   OneWriter == writes <= 1
   ====
   ```
2. Write `Lease.cfg` with the constants and invariant:

   ```
   CONSTANT Workers = {"a", "b"}
   INVARIANT OneWriter
   ```

   `dotkit tla check` adds `SPECIFICATION Spec` when the config does not name one.

## Reply

Show the `.tla` module and `.cfg` config.
