# Plan: Clear the security alerts in the Bruno CLI's dependencies (issue #79)

Risk tier: Medium. No forced-High area and a small diff, raised one tier because the change runs packages in versions Bruno was not tested with, and neither the unit tests nor the sandbox check exercises all of them.

Domain skills: none applies. Django, Ninja, Celery, allauth, React, Expo, FastAPI, Brevo and frontend design cover stacks or visual work this change does not touch.

## Acceptance criteria

1. `package.json` overrides `axios` to 1.22.0, `csv-parse` to 7.0.2, `uuid` to 11.1.1 and `ws` to 8.23.0, each an exact version. The first three fix alerts #15, #3 and #1. `ws` fixes a high finding that `npm audit` lists and Dependabot does not; the owner added it when approving this plan. The plan first had a fifth override, `@faker-js/faker` 10.5.0. Review found that it fixes nothing, and the owner approved dropping it.
2. In `package-lock.json`, every copy of those four is at that version. Nothing else changes, except that `proxy-from-env` goes, which `axios` 1.22.0 no longer needs.
3. `@usebruno/cli` stays at 4.4.0, and `npm ci --ignore-scripts` accepts the lockfile.
4. `uv run python -m collection_check sandbox` passes 16 of 16 requests and 41 of 41 assertions, in both runs.
5. A script that calls `uuid`, and a run driven by a CSV file, pass as they did before.
6. `@faker-js/faker`, `domutils`, `css-what` and `minimatch` are not overridden, and `CONTRIBUTING.md` says why.
7. `CONTRIBUTING.md` says to review the overrides whenever `@usebruno/cli` is updated, because an override also holds a package back.
8. The pull request says "Refs #79", not "Closes #79". Seven alerts (#2, #4, #6, #11, #13, #16, #19) stay open until Bruno updates or the owner dismisses them. This change dismisses none.

## Files that change

- `package.json`: an `overrides` block with the four exact versions.
- `package-lock.json`: written by `npm install --ignore-scripts`, never by hand.
- `tests/test_packages.py` (new, SPDX line): the test below.
- `CONTRIBUTING.md`, "The request collection": one short paragraph for criteria 6 and 7.

## Order of work

1. Write `tests/test_packages.py`. It reads `package.json` and `package-lock.json`, and checks that `overrides` is not empty, that each value is an exact `X.Y.Z` version, and that every locked copy of the package, nested copies included, is at that version. It fails now, because there is no `overrides` block. Commit it red and freeze it.
2. Add the overrides, run `npm install --ignore-scripts`, read the lockfile diff against criterion 2, and run `npm ci --ignore-scripts`.
3. Update `CONTRIBUTING.md`.

## Risks

- An override outlives its reason. When Bruno moves to a newer `axios`, ours would hold it back. Dependabot will not remove it. `CONTRIBUTING.md` says to check.
- `csv-parse` (5 to 7) and `uuid` (10 to 11) are major updates. The live drive runs both through Bruno.
- The sandbox check alone does not prove an override is safe. It passed with `cheerio` and `glob` broken (see Proof), so each override was also checked through the calls Bruno makes.

## Not done

- `@faker-js/faker` 10 (alert #2). `@usebruno/requests` and `@usebruno/common` ship `faker` 9 bundled in `dist/cjs/index.js`, and Bruno's modules never load `node_modules/@faker-js/faker`. An override would close the alert while the affected code still runs. `faker` 10 is also ES modules only, so `require('@faker-js/faker')` in a script in the `developer` sandbox fails with "Cannot use import statement outside a module". It works with 9.9.0.
- `domutils` 4 and `css-what` 8 (alerts #11, #13, #16, #19). Bruno's script loader cannot read them ("Unexpected token 'export'"), and `domutils` 4 breaks `cheerio` in plain Node too. Only `cheerio` uses them. Bruno 4.4.0 cannot load `cheerio` in a script even with today's lockfile, and our collection does not use it. Requests 01, 05, 09 and 12 have short scripts. None loads a package or uses Bruno's random data.
- `minimatch` 11 (alerts #4, #6). `glob` 10 then finds no files and reports no error. Only `glob` uses `minimatch`, only `rimraf` uses `glob`, and no installed code loads `rimraf`.
- `parse5` and `glob`, which `npm audit` lists but Dependabot does not.

## Proof

- Criteria 1 and 2: `tests/test_packages.py`, and the lockfile diff.
- Criteria 3 and 4: `npm ci --ignore-scripts`, then `collection_check sandbox`.
- Criterion 5: the live drive runs a scratch collection with `--csv-file-path` and a `uuid` script, in the `developer` and `safe` sandboxes, against a local test server.

Measured on 2026-12-29, in copies of the default branch's `package.json` and `package-lock.json`, except the final four, which were measured in this branch's worktree:

| Install | Sandbox check | `uuid` and CSV run | `cheerio` in plain Node | `glob` `**/*.{js,ts}` |
| --- | --- | --- | --- | --- |
| Today's lockfile | 41 of 41 | pass | works | finds both files |
| The final four: `axios`, `csv-parse`, `uuid`, `ws` | 41 of 41, twice | pass | works | finds both files |
| Those four and `@faker-js/faker` 10.5.0 | 41 of 41, twice | pass | works | finds both files |
| All seven from the issue | 41 of 41, twice | not run | fails: `adapter.isTag is not a function` | finds nothing |
| `minimatch` 11.0.10, with those four and `@faker-js/faker` 10.5.0 | not run | pass | works | finds nothing |

With the final four, loading Bruno's modules loads `axios`, `csv-parse`, `uuid` and `ws` from `node_modules`, so those overrides reach the code that runs. It loads no `@faker-js/faker` from there. A script in the `developer` sandbox can load `@faker-js/faker` 9.9.0.

The full gate in `CLAUDE.md` runs on the finished change.
