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
| 2 | Load into Databricks from code | Claude; user creates the access key | not started |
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
- Add the `uv add`, `uv pip install` and `uv tool install` lines to the `ask` list in
  `.claude/settings.json`
- On the other PC: `git pull`, install uv, then `uv sync --locked`

## Tool setup
- uv 0.14.0, Python 3.12, and pytest, ruff and mypy with exact versions in `pyproject.toml` and `uv.lock`.
- All 13 locked packages had no known vulnerabilities in OSV or PyPI on 2026-12-22. uv skips releases
  younger than three days.
- Set up on one of the user's two computers. Docker is missing there; stage 5 needs it.

## Next step for Claude
Stage 2: load a file into Databricks from code. Planned package: `databricks-sdk`. First check that Free
Edition allows an access key and file upload from outside; neither is verified.
