---
name: naming
description: Choose clear names with full words and one name for each concept. Use for "better name", "naming", "rename", "no abbreviation", "weird name", or when adding functions, fields, files or DocTypes.
---

# Naming

Choose names that say what a thing is or does. The user gets names that match across the code and product.

## Non-negotiables

- Use full words and no abbreviations, except language idioms such as `ctx` and `err` in Go.
- Do not use generic names such as `data`, `info`, `handle` or `set_record`.
- Use one name for each concept in code, API, docs and UI.
- Put the unit in a name when the value has one, such as `memory_mib`.
- A rename changes every use: code, tests, docs and API clients.
- Propose renames of public APIs, fields and DocTypes before changing them.

## Steps

1. Run `dotkit lint names`. Use `--allow <name>` for a correct name.
2. Read each new name. Search the code for the same concept. Use its existing name.
3. Propose the renames in a table. Wait for approval for public names.
4. Rename each use. Search again for the old name.

## Reply

```
Old              New                 Reason
mem_mib          memory_mib          abbreviation
process_data     apply_placement     says what it does
```
