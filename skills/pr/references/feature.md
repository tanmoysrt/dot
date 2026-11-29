# Feature description

```
Closes #<issue>

## Summary
<what the feature does for the user, 1 to 2 lines>

## Why
<the reason: less manual work, more stability, a request, a limit it removes>

## Implementation
- <change, one line each>

<state chart, if the change adds or changes states. Mark the new and changed states.>

<pseudocode of the main flow, if the code is hard to follow from the diff>

## Screenshots
<before and after, for each UI change>
```

- Put `Closes #<issue>` on the first line only when an issue exists.
- Add the state chart when the change adds or changes states. Mark new and changed states with `class <ids> changed`, run `dotkit chart`, and put the output in a code block. The legend explains the `*` border.
- Add pseudocode only when the main flow is hard to follow from the diff.
- Screenshots are required for each frontend change. Leave the section out when there is none.
