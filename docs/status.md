# Status

Read this first when starting a new session. Claude updates it at the end of each stage.

**Updated:** 2026-12-22

## Done
- Feasibility goal: go. See `docs/decisions/0001-project-choice.md`.
- Handoff 001 (competitor check, Gemini): accepted with corrections.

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
- On the other PC: `git pull`, install uv, then `uv sync --locked`

## Tool setup
- uv 0.14.0, Python 3.12, and pytest, ruff and mypy with exact versions in `pyproject.toml` and `uv.lock`.
- All 13 locked packages had no known vulnerabilities in OSV or PyPI on 2026-12-22. uv skips releases
  younger than three days.
- Set up on one of the user's two computers. Docker is missing there; stage 5 needs it.
- Claude can run Codex reviews directly, tested on 2026-12-22 (CLI 0.179.0): reading worked and a write
  was denied. Use the newest `codex.exe` in the VS Code extension folder `openai.chatgpt-*`:
  `codex exec --sandbox read-only --no-subagents -o tmp/REPORT.md - < docs/handoffs/NNN-title.md`

## Next step for Claude
Finish stage 2. `src/watt_fault_lab/databricks_load.py` uploads one file, copies it into the table
`workspace.watt_fault_lab.readings_raw` and compares row count and kWh total with the local file. The
user ran it on 2026-12-22: 4 rows, 13.875001 kWh and 0 unreadable, the same as the local file. So access
keys and uploads from code work on Free Edition. Claude's attempt to load `.env` was denied, so the user
runs:

`uv run --env-file .env python src/watt_fault_lab/databricks_load.py tests/data/sample_readings.csv`

A second run with the same file was refused, as intended. Not tested against Databricks yet: faulty files.

- Amounts are stored as text and converted in SQL. `read_files` has no decimal-separator option. The docs
  say `locale` affects decimals, but that was not tried: text keeps a faulty value as it was.
- Each file name loads once. If a load fails after the upload, give the file a new name.
- `databricks-sdk` 0.178.0 and the 12 packages it brings in had no known vulnerabilities in OSV or PyPI.
- If the loader hangs without output, check `DATABRICKS_HOST` first. With a wrong address the SDK keeps
  retrying silently.
- Free Edition has one 2X-Small SQL warehouse. Going over the quota stops compute for the rest of the
  day, or in extreme cases the month. Data is kept.
- `.env` names: `DATABRICKS_HOST`, `DATABRICKS_TOKEN` (read by the SDK) and `DATABRICKS_WAREHOUSE_ID`
  (our own). Load it with `uv run --env-file .env`, which needs no extra package.
