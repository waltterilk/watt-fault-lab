# Handoff 003: review the CI workflow

**For:** Codex  
**Branch:** `main`, with uncommitted changes (do not switch)  
**Type:** read-only

Read `AGENTS.md` in the project root first and follow it. You are a worker.

## Goal
Find real defects in the GitHub Actions workflow before it is pushed. A green mark must mean that the
lint, format, type and test checks all ran and passed.

## Context
- Read `.github/workflows/ci.yml`, `pyproject.toml`, `.python-version` and `tests/`.
- The repository is private and on a free plan. The budget is 0 EUR.
- The checks have passed on Windows. CI is the first known run on Linux.
- Caching is off and there is one job on purpose, to keep the file easy to explain.

## Task
1. Look for ways the run could be green although a check failed or did not run.
2. Look for things that work on Windows but would fail on Linux, in the workflow, code or tests.
3. Check the syntax and the action inputs against the public documentation.
4. Look for security problems: permissions, credentials, action pins, secrets.
5. Look for ways the run could cost more than expected.

## Boundaries
- **May change or create:** nothing
- **Must not touch:** everything. Do not open `.env`, call Databricks or install anything.
- **Out of scope:** style, new features, caching, extra jobs and deployment

## Acceptance criteria
- [ ] Each finding has a file and line, a concrete situation, and the wrong result it causes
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
Claude ran Codex directly (`codex exec --sandbox read-only`, CLI 0.179.0, model gpt-6.3-astra).

**Round 1 verdict:** accept, review closed. Codex found no defects in the workflow and changed no files.
- **One finding, about the account:** extra use could be billed if a payment method is on file without a
  blocking budget. The user checks this before the first push.
- **Not proven by the review:** that the checks pass on Linux. The first run shows that.
