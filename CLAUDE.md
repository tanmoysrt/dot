# dot

## Tests

Run `python3 -m unittest discover -s tests` after a change to `lib/dotkit`.

## Release

1. Bump `version` in `.claude-plugin/plugin.json` by one patch, such as 0.5.8 to 0.5.9.
2. Commit it as `chore(plugin): Release <version>`.
3. Run `git push origin develop`.
4. Run `claude plugin marketplace update dot && claude plugin update dot@dot`.
5. Tell the user to restart Claude sessions.
