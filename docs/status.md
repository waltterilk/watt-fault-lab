# Status

Read this first when starting a new session. Claude updates it at the end of each stage. It holds only
the current state; for what was done before, search `docs/log/INDEX.md`.

**Updated:** 2026-12-23

## Approved goal: walking skeleton
One command takes a made-up file through Python, Databricks and quality checks into PostgreSQL.

| # | Stage | Who | State |
|---|---|---|---|
| 1 | Repository and tools | Claude | done; checks pass, user skipped the Codex review |
| 2 | Load into Databricks from code | Claude; user creates the access key | done; live run passed, repeat run refused, Codex review closed |
| 3 | Made-up data generator in the Datahub format | Claude, from handoff 004 | done; checks pass, Codex review closed, CI green on Linux |
| 4 | Three or four quality rules in SQL | User, guided by Claude | done; each rule caught a planted fault on Databricks, Codex review closed with one known gap |
| 5 | Results and an agent log into PostgreSQL | Claude | in progress, see the steps below |

- **Approved:** uv for Python, PostgreSQL in Docker, 0 EUR. Files: `src/`, `tests/`, `sql/`, `docs/`,
  project config. Each package is listed for the user before it is added.
- **Verified when:** tests pass, row counts and totals match at every step, and a file with the
  decimal-comma fault is caught.

### Stage 5 steps (plan approved 2026-12-22)
1. Done: `src/watt_fault_lab/quality_checks.py` runs the rules from Python. Codex review closed (handoff
   006), and the user's run on Databricks gave the expected result for all three files and a wrong name.
2. Done: Docker Desktop 4.103.0 on the D drive (an HDD, with more free space than C), and `compose.yaml`
   for PostgreSQL 18.7. The user's database is running.
3. Done: `pipeline.py --loaded FILE_NAME` checks a loaded file and saves the result in the tables `runs` and
   `rule_results` (`sql/results_tables.sql`), with `psycopg[binary]` 3.3.10. The user ran it on the three
   loaded files: runs 1 to 3 are saved with the expected rows, kWh and bad rows. Not yet reviewed by Codex;
   the review after step 5 covers steps 3 to 5.
4. One command for the whole path. It connects to PostgreSQL before the upload, because a file name loads
   only once.
5. Agent log: one row per task given to an AI (time, agent, model, task, tokens, result, run). It never
   holds the planted fault. A second and last Codex review for the stage comes after this step.

## Datahub export format (structure only)
Semicolon-separated, UTF-8, decimal comma. Columns: `Mittauspisteen tunnus`, `Tuotteen tyyppi`,
`Resoluutio` (PT1H), `Yksikkötyyppi` (kWh), `Lukeman tyyppi` (BN01), `Alkuaika` (ISO time, probably
UTC), `Määrä` (six decimals), `Laatu` (OK).

## Roadmap
1. Walking skeleton  2. About ten planted faults and rules  3. AI diagnosis, scored by model and token
cost  4. Contract costs on the user's computer  5. README, video and agent-use results

## Waiting for the user
- On the other PC: clone the repository again, then install uv and run `uv sync --locked`. Do not use
  `git pull` there: the history was rewritten on 2026-12-23, and it could bring the old commits back.

## Tool setup
- uv 0.14.0, Python 3.12, and pytest, ruff and mypy with exact versions in `pyproject.toml` and `uv.lock`.
- uv skips releases younger than three days.
- Set up on one of the user's two computers. Docker Desktop is there too: program in `D:\Docker\app`, data
  in `D:\Docker\data`.
- PostgreSQL, run by the user because it reads `.env`: `docker compose up -d --wait` starts it and
  `docker compose down` stops it and keeps the data. **`down -v` deletes every saved result.**
- Claude can run Codex reviews directly, tested on 2026-12-22 (CLI 0.179.0): reading worked and a write
  was denied. Use the newest `codex.exe` in the VS Code extension folder `openai.chatgpt-*`:
  `codex exec --sandbox read-only --no-subagents -o tmp/REPORT.md - < docs/handoffs/NNN-title.md`

## Agent usage, temporary (noted 2026-12-22)
Claude has 2x usage until 2027-01-04 02:00 Finnish time, so Codex runs out first. Remove this note after
that. Source: https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion
- **Claude** builds, including tasks that would normally be handed to Codex.
- **Codex** only does the independent reviews, kept small. Two rounds for stage 3 took about 51,000 tokens.
- **Gemini** takes over reviews when Codex runs out, and gets research or documentation handoffs.

## CI
- `.github/workflows/ci.yml` runs lint, format check, types and tests on every push, on Linux and without
  a Databricks key. Reviewed in `docs/handoffs/003-review-ci.md`.
- Tested on 2026-12-22: the `ci` branch turned green in 26 seconds with 23 tests passed. A throwaway
  branch with one failing test turned red at the test step.
- Cost: 0 EUR within GitHub Free, which includes $12 a month for private repositories, about 2,000 Linux
  minutes. The user saw no payment card on file on 2026-12-22, so GitHub blocks extra use instead of
  billing it. If a card is added, set the Actions budget to $0. To stop CI, disable the workflow in the
  Actions tab.
- The version of uv is set in the workflow too. Change it there when uv is updated here.

## Loading a file into Databricks
The user runs this, because it needs `.env`:

`uv run --env-file .env python src/watt_fault_lab/databricks_load.py FILE`

- Each file name loads once. If a load fails after the upload, give the file a new name.
- If it hangs without output, check `DATABRICKS_HOST` first.
- Free Edition has one 2X-Small SQL warehouse. Going over the quota stops compute for the rest of the
  day, or in extreme cases the month. Data is kept.

## Saving results in PostgreSQL
- The user runs `uv run --env-file .env python src/watt_fault_lab/pipeline.py --loaded FILE_NAME`. Each run
  adds a new row and keeps the older ones.
- Six tests need a real PostgreSQL and are skipped without one, also in CI. To run them:
  `uv run --env-file .env pytest tests/test_results_store.py`. They undo everything they do.

## Quality rules
- To run all four on a loaded file (the user runs this, and `.env` needs the line `PYTHONPATH=src`):
  `uv run --env-file .env python src/watt_fault_lab/quality_checks.py FILE_NAME`
- Each file in `sql/` returns the bad rows of one loaded file. No rows means it passes. To run one, paste
  it into the Databricks SQL editor and fill in `source_file` in the parameters panel.
- **An empty or mistyped `source_file` also returns no rows** in the SQL editor. `quality_checks.py` checks
  that the file has rows first, and stops with an error if it has none.
- Tested by the user on 2026-12-22, before the review changes: `made_up_1.csv` passed all four. With every
  comma lost, rules 1 and 2 returned 744 rows each, rules 3 and 4 none.
- Bad rows after the changes, run from Python on 2026-12-22, for rules 1, 2, 3 and 4. Each file has 744 rows:
  `made_up_1.csv` 0, 0, 0, 0; `made_up_1_lost_commas.csv` 744, 744, 0, 0;
  `made_up_1_mixed_faults.csv` 1, 0, 1, 1.
- Known gaps, left for the ten-fault milestone: no rule checks that times are whole hours, or that the
  first and last hour are there. See
  `docs/handoffs/005-review-quality-rules.md`.

## Next step for Claude
1. Stage 5, step 4: one command that takes a new file from Python through Databricks to PostgreSQL. Extend
   `pipeline.py` and keep `--loaded`, which is the way to continue if the rules fail after a load.

## Open ideas, not approved
- Ask before `docker compose down -v` in `.claude/settings.json`, because it deletes every saved result. The
  user makes settings changes.
- Neutral file names for the AI diagnosis milestone: `made_up_1_lost_commas.csv` gives the answer away.
- A small Azure stage after the walking skeleton: Azure storage, perhaps Data Factory, and one short
  Databricks test. The main project stays on Free Edition. Azure for Students gives $100 for 12 months, so
  the user activates it only when the stage starts. No confirmation found that Databricks runs on it;
  users report a limit of about 4 cores. Needs a cost check and a budget alert first.
- PostgreSQL in CI, once stage 5 has it running in Docker.
- A small script for Codex reviews: run the tests, send the changes, and fail if files change meanwhile.
  Write it from scratch. The user first checks that the idea may be reused.
