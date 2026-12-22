-- PostgreSQL tables for the pipeline's results. The other files in this folder run on Databricks.
-- Safe to run again: a table that exists is kept as it is.

-- One row each time a file is checked. Checking the same file again adds a new row.
CREATE TABLE IF NOT EXISTS runs (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_file text NOT NULL,
    checked_at timestamptz NOT NULL DEFAULT now(),
    row_count bigint NOT NULL CHECK (row_count > 0),
    kwh numeric NOT NULL,
    unreadable_amounts bigint NOT NULL
);

-- One row for each rule in a run. bad_rows = 0 means the file passed that rule.
CREATE TABLE IF NOT EXISTS rule_results (
    run_id bigint NOT NULL REFERENCES runs,
    rule_name text NOT NULL,
    bad_rows bigint NOT NULL CHECK (bad_rows >= 0),
    PRIMARY KEY (run_id, rule_name)
);
