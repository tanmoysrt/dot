# Naming

A good name says what a thing is or does. Repo rules take priority, so read the agent file and nearby code.

## Every language

- Use full words. Write `memory_mib`, not `mem_mib`.
- Use one name for each concept in code, file names, APIs, UI, DocTypes and docs.
- Give an action a verb and a value a noun.
- Name what happens: `stream_output`, not `pump_output`.
- Start a boolean with `is_` or `has_`.
- Include the unit in the name: `disk_mib`, `throughput_mibps`, `hourly_price_usd_cents`.
- Do not repeat context. In the project, write `get_config`, without the project prefix. Do not repeat the folder name in a file name.
- Do not put the type in the name: `users`, not `user_list`.
- Use a more exact name for a wider scope.
- Name peers the same way: `attach_public_ipv6` and `detach_public_ipv6`, `VirtualMachineReconciler` and `ImageReconciler`.
- Do not create `utils`, `helpers`, `common`, `misc` or `interfaces` modules.
- Do not use only generic words in a name, such as `data`, `info` or `handle`.

## Python

- Use `snake_case` for functions, variables and modules, `CapWords` for classes and `UPPER_CASE` for constants.
- Use `@property` for a cheap value with no arguments or side effects.
- For a method with arguments or real work, use a domain verb. Use `get_<what it returns>` only if no verb is clearer.
- Start a name with `_` only for an implementation detail.
- End the name of an error class with `Error`.

## Go

- Use `MixedCaps`. Keep one casing style for initialisms: `URL`, `appID`.
- Do not use a `Get` prefix. Name a constructor `NewType`.
- Keep package names short and lowercase. Do not repeat the package name: `widget.New`, not `widget.NewWidget`.
- Use the same short receiver name in every method, such as `m` for `*Manager`.
- `ctx` and `err` are allowed. Use full words for all other names, even in a small scope.

## JavaScript and TypeScript

- Use `camelCase` for values and functions and `PascalCase` for classes and types. Do not prefix an interface with `I`.
- Match the codebase's acronym style.

## Frappe

- Name a DocType in Title Case with full words. Name fields in `snake_case`.
- Make the label, field name and API name refer to the same thing.

## Rename

- Change every use in code, tests, test file names, docs and clients. Use `git mv` for a file.
- Do not rename a public field, route, status or error code that clients use. Ask first.
- Keep the old name if the new one is not clearly better.

## Sources

[PEP 8](https://peps.python.org/pep-0008/), [Google Go style](https://google.github.io/styleguide/go/decisions), [Go code review comments](https://go.dev/wiki/CodeReviewComments), [Google TypeScript style](https://google.github.io/styleguide/tsguide.html). The full word rule is stricter than the Go guides.
