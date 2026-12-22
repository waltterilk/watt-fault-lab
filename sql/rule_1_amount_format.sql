-- Rule 1: every amount has the export's format: 1 to 12 digits, a comma, then exactly six digits.
-- Returns the bad rows. No rows means the file passes.
-- NULL needs its own check: NULL NOT RLIKE '...' is NULL, and WHERE only keeps true.
-- At most 12 digits, because a longer number does not fit DECIMAL(18, 6) and rule 2 would skip it.
SELECT source_file, start_time, amount
FROM workspace.watt_fault_lab.readings_raw
WHERE source_file = :source_file
  AND (amount NOT RLIKE '^[0-9]{1,12},[0-9]{6}$' OR amount IS NULL)
