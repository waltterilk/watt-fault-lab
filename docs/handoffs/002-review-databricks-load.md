# Handoff 002: review the Databricks loader

**For:** Codex  
**Branch:** `main`, with uncommitted changes (do not switch)  
**Type:** read-only

Read `AGENTS.md` in the project root first and follow it. You are a worker.

## Goal
Find real defects in the code that loads one made-up file into Databricks, before it is committed.
Later experiments compare row counts and totals, so a wrong count or a silent loss would spoil them.

## Context
- Read `src/watt_fault_lab/databricks_load.py`, `tests/test_databricks_load.py`,
  `tests/data/sample_readings.csv`, `.env.example`, and the format section in `docs/status.md`.
- Every column is stored as text on purpose, so that a faulty value is kept as it was.
- Each file name can be loaded only once on purpose. After a failure, the file needs a new name.
- The tests use a fake client, so the SQL itself is not proven by them.

## Task
1. Look for wrong results: row counts, decimal commas, empty or odd values, and cases where the local
   and Databricks totals would treat the same value differently.
2. Check the SQL against the public Databricks documentation, above all `read_files` and its options,
   `try_cast`, `count_if` and the `:source_file` parameter.
3. Check the SDK calls against `databricks-sdk` 0.178.0, including timeouts and failed statements.
4. Look for ways to upload a file from outside the repository, leak the access key or change the SQL
   through a file name.
5. Say which tests would still pass if the code were wrong.

## Boundaries
- **May change or create:** nothing
- **Must not touch:** everything. Do not open `.env`, call Databricks or install anything.
- **Out of scope:** style, new features, quality rules (stage 4) and the data generator (stage 3)

## Acceptance criteria
- [ ] Each finding has a file and line, a concrete input or state, and the wrong result it causes
- [ ] Each finding is marked as confirmed or suspected
- [ ] If there are no findings, the report says so

## Stop and ask if
- Anything above is unclear, contradictory or impossible

## Report back in this format
1. **Findings**, most serious first
2. **Commands run** and their actual output (shortened if long)
3. **Acceptance criteria:** met or not met, one by one
4. **Unsure about, failed or skipped**

---

## Review (Claude fills in)
Claude ran Codex directly (`codex exec --sandbox read-only`, CLI 0.179.0, model gpt-6.3-astra) instead
of the user pasting this text.

**Round 1 verdict:** accept. Six findings, all checked against the code.
- **Fixed:** Python and SQL disagreed on odd numbers, and a huge one crashed the loader (1, 4). The
  repository guard could be bypassed and the file was read twice (3). Tests missed a wrong `overwrite`
  and missing SQL parameters.
- **Comment corrected:** empty fields become NULL (2).
- **Not changed:** a quoted newline (5) and a repeated insert after a lost connection (6). Neither is
  proven, and both would be reported as "Totals differ".

**Round 2 verdict:** accept, review closed. Codex saw the fixes for 1, 3 and 4 as working and reported
two new findings. Neither was changed:
- An amount of more than 131,072 digits stops the loader with an error, before anything is uploaded.
- A space after a closing quote may be read differently by Databricks (suspected). It would be reported
  as "Totals differ", and the export format has no quotes.
