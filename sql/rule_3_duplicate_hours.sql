-- Rule 3: each metering point has each hour only once.
-- Returns the bad hours and how many copies there are. No rows means the file passes.
-- Only reports: when the copies have different amounts, the file does not say which one is true.
-- Compares times, not text, because 10:00:00Z and 10:00:00+00:00 are the same hour.
-- Unreadable times become NULL and are counted together as one group.
WITH hours AS (
    SELECT source_file, metering_point,
           try_cast(start_time AS TIMESTAMP) AS hour
    FROM workspace.watt_fault_lab.readings_raw
    WHERE source_file = :source_file
)
SELECT source_file, metering_point, hour, count(*) AS copies
FROM hours
GROUP BY source_file, metering_point, hour
HAVING count(*) > 1
