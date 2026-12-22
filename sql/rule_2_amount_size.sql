-- Rule 2: no amount is above 20 kWh for one hour.
-- Returns the bad rows. No rows means the file passes.
-- The limit fits a 3 x 25 A main fuse: 3 x 25 A x 230 V is about 17 kWh in an hour.
-- Amounts that are not numbers become NULL and are skipped here. Rule 1 catches them.
WITH numbers AS (
    SELECT source_file, start_time, amount,
           try_cast(replace(amount, ',', '.') AS DECIMAL(18, 6)) AS kwh
    FROM workspace.watt_fault_lab.readings_raw
    WHERE source_file = :source_file
)
SELECT source_file, start_time, amount, kwh
FROM numbers
WHERE kwh > 20
