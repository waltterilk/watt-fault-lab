# Handoff 005: review the four quality rules

**For:** Codex  
**Branch:** `main`, with uncommitted changes (do not switch)  
**Type:** read-only

Read `AGENTS.md` in the project root first and follow it. You are a worker. Change nothing.
Keep usage low: read only the files named here, and keep the report short.

## Goal
Find real defects in four SQL rules before they are committed. Each rule returns the bad rows of one
loaded file, so a rule that misses a fault looks the same as a file that passes.

## Context
- Read the four files in `sql/`, and `src/watt_fault_lab/databricks_load.py` for the table: every column
  is text, and empty fields become NULL.
- The "Datahub export format" section of `docs/status.md` describes the data.
- They run on a Databricks SQL warehouse. `:source_file` is a named parameter.
- The user wrote the conditions while learning SQL. Plain queries are preferred over clever ones.

Known and accepted:
- Rule 2 skips amounts that are not numbers, because rule 1 returns them.
- Rule 4 does not see missing hours at the start or end of a file.
- A wrong or empty `source_file` returns no rows in every rule. The step that will run the rules from
  code has to check that the file has rows.
- There are no automated tests for the SQL. The user ran each rule on Databricks by hand.

## Task
1. Look for rows that break what a rule's first comment promises but are not returned by any rule.
2. Look for good rows that a rule would return.
3. Look for places where Databricks SQL would behave differently from what the comments say. Check the
   public documentation.

## Boundaries
- **May change or create:** nothing
- **Must not touch:** everything. Do not open `.env`, call Databricks or install anything.
- **Out of scope:** style, new rules, the loader, automated tests

## Acceptance criteria
- [ ] Each finding has a file and line, a concrete example row, and the wrong result it causes
- [ ] Each finding is marked as confirmed or suspected
- [ ] If there are no findings, the report says so

## Report back in this format
1. **Findings**, most serious first
2. **Acceptance criteria:** met or not met, one by one
3. **Unsure about, failed or skipped**

---

## Review (Claude fills in)
Claude ran Codex directly (`codex exec --sandbox read-only`, model gpt-6.3-astra). Both rounds changed no
files and used about 75,000 tokens in total.

**Round 1:** four findings, no good rows wrongly returned.
- Fixed: an amount with 13 or more digits passed rule 1 and was skipped by rule 2. Rule 1 now allows 12.
- Fixed: rule 3 compared times as text, so `Z` and `+00:00` counted as different hours.
- Fixed: rule 4 rounded a gap of 119 minutes down to 1 hour. It now counts minutes.
- Not fixed: a line break after the amount may pass rule 1. Rare, and the fix makes the pattern harder to
  read.

**Round 2**, in two parallel halves: the fixes hold. Two findings are left, both about times that are not
whole hours, such as `10:59:59` or `10:30:00`. The cause is that no rule checks the format of the time.

**After the fixes:** the user ran rules 1, 3 and 4 on Databricks on a file with one planted fault for each.
Each returned exactly that row.

**Verdict:** accept, review closed. A rule for the time format is left for the ten-fault milestone: the
generator only makes whole hours, and the four planned rules are done.
