# Status

Read this first when starting a new session. Claude updates it at the end of each stage. It holds only
the current state; for what was done before, search `docs/log/INDEX.md`.

**Updated:** 2026-12-22

## Approved goal: walking skeleton
One command takes a made-up file through Python, Databricks and quality checks into PostgreSQL.

| # | Stage | Who | State |
|---|---|---|---|
| 1 | Repository and tools | Claude | done; checks pass, user skipped the Codex review |
| 2 | Load into Databricks from code | Claude; user creates the access key | done; live run passed, repeat run refused, Codex review closed |
| 3 | Made-up data generator in the Datahub format | Codex handoff | not started |
| 4 | Three or four quality rules in SQL | User, guided by Claude | not started |
| 5 | Results and an agent log into PostgreSQL | Claude | not started |

- **Approved:** uv for Python, PostgreSQL in Docker, 0 EUR. Files: `src/`, `tests/`, `sql/`, `docs/`,
  project config. Each package is listed for the user before it is added.
- **Verified when:** tests pass, row counts and totals match at every step, and a file with the
  decimal-comma fault is caught.

## Datahub export format (structure only)
Semicolon-separated, UTF-8, decimal comma. Columns: `Mittauspisteen tunnus`, `Tuotteen tyyppi`,
`Resoluutio` (PT1H), `Yksikkötyyppi` (kWh), `Lukeman tyyppi` (BN01), `Alkuaika` (ISO time, probably
UTC), `Määrä` (six decimals), `Laatu` (OK).

## Roadmap
1. Walking skeleton  2. About ten planted faults and rules  3. AI diagnosis, scored by model and token
cost  4. Contract costs on the user's computer  5. README, video and agent-use results

## Waiting for the user
- Before the first CI push: check GitHub billing. If a payment method is on file, set the Actions budget
  to $0.
- On the other PC: `git pull`, install uv, then `uv sync --locked`

## Tool setup
- uv 0.14.0, Python 3.12, and pytest, ruff and mypy with exact versions in `pyproject.toml` and `uv.lock`.
- uv skips releases younger than three days.
- Set up on one of the user's two computers. Docker is missing there; stage 5 needs it.
- Claude can run Codex reviews directly, tested on 2026-12-22 (CLI 0.179.0): reading worked and a write
  was denied. Use the newest `codex.exe` in the VS Code extension folder `openai.chatgpt-*`:
  `codex exec --sandbox read-only --no-subagents -o tmp/REPORT.md - < docs/handoffs/NNN-title.md`

## CI
- `.github/workflows/ci.yml` runs lint, format check, types and tests on every push, on Linux and without
  a Databricks key. Reviewed in `docs/handoffs/003-review-ci.md`. Not run at GitHub yet.
- Cost: 0 EUR within GitHub Free, which includes $12 a month for private repositories, about 2,000 Linux
  minutes. To stop it, disable the workflow in the Actions tab.
- The version of uv is set in the workflow too. Change it there when uv is updated here.

## Loading a file into Databricks
The user runs this, because it needs `.env`:

`uv run --env-file .env python src/watt_fault_lab/databricks_load.py FILE`

- Each file name loads once. If a load fails after the upload, give the file a new name.
- If it hangs without output, check `DATABRICKS_HOST` first.
- Free Edition has one 2X-Small SQL warehouse. Going over the quota stops compute for the rest of the
  day, or in extreme cases the month. Data is kept.
- Not tested against Databricks yet: files with faults.

## Next step for Claude
1. Finish the approved CI stage: push the `ci` branch and see it turn green, then push a throwaway
   `ci-red-test` branch with a failing test and see it turn red. Ask before merging to `main`.
2. Stage 3: write the handoff for the made-up data generator.

## Open ideas, not approved
- A small Azure stage after the walking skeleton: Azure storage, perhaps Data Factory, and one short
  Databricks test. The main project stays on Free Edition. Azure for Students gives $100 for 12 months, so
  the user activates it only when the stage starts. No confirmation found that Databricks runs on it;
  users report a limit of about 4 cores. Needs a cost check and a budget alert first.
- PostgreSQL in CI, once stage 5 has it running in Docker.
- A small script for Codex reviews: run the tests, send the changes, and fail if files change meanwhile.
  Write it from scratch. The user first checks that the idea may be reused.
