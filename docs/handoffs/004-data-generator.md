# Handoff 004: made-up data generator

**For:** Codex  
**Branch:** `handoff/004-data-generator` (already checked out; do not switch)  
**Type:** edit

Read `AGENTS.md` in the project root first and follow it. You are a worker.

## Goal
One command writes a made-up hourly electricity file in the same format as the real export. The same
settings must always give exactly the same bytes, because later experiments plant faults in these files
and compare the results. The user must be able to explain every line, so choose plain code.

## Context
- Read first: `tests/data/sample_readings.csv` (the exact format), `src/watt_fault_lab/databricks_load.py`
  (it loads the files; see `READABLE_AMOUNT` and `read_local_totals`), `tests/test_databricks_load.py`
  (test style) and "Datahub export format" in `docs/status.md`.
- All data is invented. Never ask for or use real electricity data.
- Python promises the same numbers for a seed only for `random.Random(seed).random()`, not for `randint`,
  `uniform` or `gauss`. Use only `.random()`.

## Task
1. Create `src/watt_fault_lab/make_readings.py` with this function:

   `make_csv(first_day: date, days: int, seed: int) -> bytes`

   - One row per hour: `days * 24` rows, starting at `first_day` 00:00 UTC, in time order, no gaps.
   - The header and the fixed columns match the sample file: metering point `MADE-UP-0001`, product type
     `8716867000030`, `PT1H`, `kWh`, `BN01`, `OK`. Start times look like `2026-01-01T00:00:00Z`.
   - Amounts: a list of 24 typical values, one per hour of the day, between 0.2 and 2.0 kWh and higher in
     the morning and evening. Each amount is the typical value times a random factor from 0.5 up to 1.5.
   - Keep amounts as whole millionths of a kWh, and write them with a decimal comma and exactly six
     decimals, such as `0,125000`.
   - UTF-8 without a byte order mark, `;` between columns, `\n` line endings on every system. Write rows
     with the `csv` module.
   - `days` below 1 raises `ValueError` with a clear message.
2. Add a command line to the same file, with `argparse`. All four values are required:

   `uv run python src/watt_fault_lab/make_readings.py tmp/made_up_1.csv --first-day 2026-01-01 --days 31 --seed 1`

   - Write the bytes from `make_csv` unchanged. Never overwrite: if the file exists, stop with a clear
     message and a non-zero exit code, and leave the file as it was.
   - A wrong date or `days` below 1 also ends with a clear message, not a traceback.
   - On success, print the path, the number of rows and the seed.
3. Create `tests/test_make_readings.py`. Test at least:
   - The same settings give the same bytes; another seed gives different bytes.
   - The header and the fixed columns are the same as in `tests/data/sample_readings.csv`.
   - The start times are every hour of the period, once and in order, across a month change.
   - Every amount has a decimal comma and six decimals and lies between 0.1 and 3.0 kWh.
   - `read_local_totals` from the loader finds `days * 24` rows and 0 unreadable amounts.
   - The total kWh for one day with seed 1 equals a fixed number written in the test. This shows if the
     output ever changes, for example on Linux or with a new Python version.
   - `days=0` raises `ValueError`, and an existing file is not overwritten.

## Boundaries
- **May change or create:** `src/watt_fault_lab/make_readings.py`, `tests/test_make_readings.py`, and
  temporary files in `tmp/` with names that start with `made_up_`
- **Must not touch:** everything else, including the loader, the sample file, `docs/` and `pyproject.toml`.
  Do not open `.env` or call Databricks.
- **Out of scope:** planted faults, seasons, weekends, prices, several metering points, daylight saving
  time, quality rules, and changes to the loader
- **Size:** about 150 changed lines including tests. If it needs more, stop and say so.

## Acceptance criteria
- [ ] Running the command in task 2 creates a file with 744 rows and a header
- [ ] Running it again with the same path is refused, and the file is unchanged
- [ ] Running it with the same settings and the path `tmp/made_up_2.csv` gives a file with the same
      SHA-256 hash
- [ ] Only the standard library is used in `make_readings.py`
- [ ] These commands pass: `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`,
      `uv run mypy`

## Stop and ask if
- Anything above is unclear, contradictory or impossible
- It needs a new dependency or a file outside the list
- `tmp/made_up_1.csv` or `tmp/made_up_2.csv` already exists before you start

## Report back in this format
1. **Files changed**, with one line each
2. **Commands run** and their actual output (shortened if long)
3. **Acceptance criteria:** met or not met, one by one
4. **Choices made** that the handoff did not specify
5. **Unsure about, failed or skipped**

---

## Review (Claude fills in)
The user pasted this handoff to Claude, so Claude wrote the code and Codex reviewed it read-only
(`codex exec --sandbox read-only`, model gpt-6.3-astra, two rounds, 51,351 tokens in total).

**Verdict:** accept. The output is reproducible on Windows; CI has not run it on Linux yet.
- **Fixed after round 1:** `strftime` could write early years with fewer digits on Linux, and the fixed
  total did not notice two swapped hours, so the test now also compares a SHA-256 hash.
- **Added after round 2:** a test for early years. Codex has not seen this test.
- **Left as is:** a huge `--days` can run out of memory, and `a.csv:x` is not refused as a file name.
- **Beyond the handoff:** negative seeds are refused (the user agreed), because Python treats -1 as 1.
- **Size:** about 220 lines instead of 150, mostly tests.
