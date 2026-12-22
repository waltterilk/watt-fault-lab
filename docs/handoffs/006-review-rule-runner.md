# Handoff 006: review the rule runner

**For:** Codex  
**Branch:** `main`, with uncommitted changes (do not switch)  
**Type:** read-only

Read `AGENTS.md` in the project root first and follow it. You are a worker. Change nothing.
Keep usage low: read only the files named here, and keep the report short.

## Goal
Find real defects in the code that runs the four quality rules from Python. The worst defect is a file
that looks like it passed when it was not really checked.

## Context
- Read `src/watt_fault_lab/quality_checks.py`, `tests/test_quality_checks.py` and
  `src/watt_fault_lab/databricks_load.py` (the new part is `read_loaded_totals`).
- The rules are in `sql/`. Each returns the bad rows of one file, chosen with `:source_file`.
- The user runs the command with `uv run --env-file .env python src/watt_fault_lab/quality_checks.py
  FILE_NAME`. `PYTHONPATH=src` in the env file lets one module import another.
- The next step stores the result in PostgreSQL. It is not built yet.

Known and accepted:
- The rules have gaps for times that are not whole hours and for a missing first or last hour.
- The new command has not been run on Databricks yet. The user does that after this review.

## Task
1. Look for ways a file can be reported as passed without all four rules having run on it.
2. Look for wrong counts, or counts stored under the wrong rule.
3. Look for tests that would still pass if the code they protect were broken.

## Boundaries
- **May change or create:** nothing
- **Must not touch:** everything. Do not open `.env`, call Databricks or install anything.
- **Out of scope:** style, the SQL inside the rules, new features

## Acceptance criteria
- [ ] Each finding has a file and line, a concrete example, and the wrong result it causes
- [ ] Each finding is marked as confirmed or suspected
- [ ] If there are no findings, the report says so

## Report back in this format
1. **Findings**, most serious first
2. **Acceptance criteria:** met or not met, one by one
3. **Unsure about, failed or skipped**

---

## Review (Claude fills in)
Claude ran Codex directly (`codex exec --sandbox read-only`, model gpt-6.3-astra). Both rounds changed no
files and used 34,198 tokens in total.

**Round 1:** five findings, all real and all fixed.
- A missing rule file was skipped and the file could still pass. The four rules are now listed by name.
- Four tests would have missed broken code: swapped rules, a wrong counting query, a fixed file name, and
  a fault found only by an early rule. Each break was then made on purpose in a copy, and a test failed.

**Round 2:** all five fixed, nothing new found.

**After the review:** the user ran the command on Databricks. All three files gave the expected counts, and
a file name that does not exist gave an error.

**Verdict:** accept, review closed.
