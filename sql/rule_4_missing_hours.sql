-- Rule 4: no hour is missing between two rows of the same metering point.
-- Returns each row that comes after a gap. No rows means the file passes.
-- Does not notice missing hours at the start or end of the file: no row shows the jump there.
-- Counts minutes, because timestampdiff rounds down: 119 minutes would count as 1 hour.
WITH hours AS (
    SELECT source_file, metering_point,
           try_cast(start_time AS TIMESTAMP) AS hour
    FROM workspace.watt_fault_lab.readings_raw
    WHERE source_file = :source_file
),
steps AS (
    SELECT source_file, metering_point, hour,
           lag(hour) OVER (PARTITION BY metering_point ORDER BY hour) AS previous_hour
    FROM hours
),
gaps AS (
    SELECT source_file, metering_point, previous_hour, hour,
           timestampdiff(MINUTE, previous_hour, hour) AS minutes_since
    FROM steps
)
SELECT source_file, metering_point, previous_hour, hour, minutes_since
FROM gaps
WHERE minutes_since > 60
