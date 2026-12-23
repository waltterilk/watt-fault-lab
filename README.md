# watt-fault-lab

[![CI](https://github.com/waltterilk/watt-fault-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/waltterilk/watt-fault-lab/actions/workflows/ci.yml)

A data pipeline for household electricity readings that I break on purpose, to measure how often an AI
finds the cause and how many tokens it needs.

Because the faults are planted, the right answer is known and the AI can be scored exactly. Tools that
diagnose data pipelines with AI already exist, so the experiment is the point here: known faults, scored
answers and the cost of each model. It is also how I am learning data engineering.

**Status, December 2026:** in progress. The pipeline loads files, checks them and saves the results. The
AI part has not started, so there are no AI results yet.

## How it works

1. **Generate:** Python writes a made-up file of hourly readings in the format of Datahub, Finland's
   electricity data exchange. The same seed always gives the same file.
2. **Load:** the file goes into Databricks as text, so a faulty value is kept as it was. The row count and
   the total kWh must match the local file.
3. **Check:** four SQL rules return the bad rows: wrong amount format, amount too large, repeated hours
   and missing hours.
4. **Save:** the result of every check is stored in PostgreSQL, so runs can be compared later.

All data in this repository is made up.

## What the checks catch

Three made-up files of 744 rows each, checked on Databricks on 2026-12-22. The numbers are the bad rows
each rule found.

| File | Amount format | Amount too large | Repeated hours | Missing hours |
|---|---|---|---|---|
| No faults | 0 | 0 | 0 | 0 |
| Every decimal comma lost | 744 | 744 | 0 | 0 |
| One amount too long, one hour repeated, one hour missing | 1 | 0 | 1 | 1 |

The second file shows why the rules are needed. It loads without an error and its totals match the local
file, because both sides read the same wrong number: 617,574,882 kWh instead of 617.574882 kWh.

## Run it

This part needs only [uv](https://docs.astral.sh/uv/getting-started/installation/), and no accounts:

```
git clone https://github.com/waltterilk/watt-fault-lab.git
cd watt-fault-lab
uv sync --locked
uv run pytest
mkdir tmp
uv run python src/watt_fault_lab/make_readings.py tmp/made_up_1.csv --first-day 2026-01-01 --days 31 --seed 1
```

The whole path also needs Docker and a free
[Databricks Free Edition](https://www.databricks.com/learn/free-edition) account. Copy `.env.example` to
`.env`, fill in your workspace address, access token and SQL warehouse ID, and choose a PostgreSQL
password. Then start PostgreSQL, load the file and check it:

```
docker compose up -d --wait
uv run --env-file .env python src/watt_fault_lab/databricks_load.py tmp/made_up_1.csv
uv run --env-file .env python src/watt_fault_lab/pipeline.py --loaded made_up_1.csv
```

Each file name can be loaded only once, so give a changed file a new name. `docker compose down` stops
PostgreSQL and keeps the results.

## How it is built

- **Stack:** Python 3.12, SQL, Databricks Free Edition, PostgreSQL 18 in Docker, and uv for packages.
- **Checks:** GitHub Actions runs the tests, linter and type checker on every push. The tests use a
  stand-in for Databricks, so they need no key.
- **AI agents:** I decide what gets built, approve each goal and run everything that touches the live
  databases. I wrote the conditions in the four SQL rules with Claude's guidance. Claude Code wrote the
  Python code, and Codex has reviewed most of it separately. Their instructions are in
  [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md), and the reviews are in
  [docs/handoffs](docs/handoffs).
- **Why this project:** the options and reasons are in
  [the first decision record](docs/decisions/0001-project-choice.md).

## Lessons so far

- **Matching totals do not mean correct data.** The file without decimal commas passed the load check.
- **An empty result can mean two things.** A rule returns bad rows, so a mistyped file name looked like a
  pass. The code now checks first that the file has rows.
- **Passing tests did not mean the command worked.** The tests found the code folder through their own
  settings, but the real command did not and stopped with an error.

## Known limitations

- Loading and checking are two separate commands.
- The rules do not notice hours missing at the start or end of a file, or times that are not whole hours.
- The SQL rules have no automated tests. They were checked by running them on files with known faults.
- The scripts that planted the faults in the table above are not in the repository yet.
- The made-up data is simple: one metering point, with the same daily pattern all year.

## What is next

1. One command for the whole path, and a log of the tasks given to AI agents.
2. About ten planted faults, with rules to catch them.
3. AI diagnosis, scored by model and token cost.
4. Electricity contract costs from my own usage. That data stays on my computer.
5. A video demo.
