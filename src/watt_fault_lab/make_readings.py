"""Write a made-up hourly electricity file in the Datahub export format.

The same settings always give the same bytes, so files with planted faults can be compared.

Run:
uv run python src/watt_fault_lab/make_readings.py FILE --first-day 2026-01-01 --days 31 --seed 1
"""

import argparse
import csv
import io
import random
import sys
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

HEADER = [
    "Mittauspisteen tunnus",
    "Tuotteen tyyppi",
    "Resoluutio",
    "Yksikkötyyppi",
    "Lukeman tyyppi",
    "Alkuaika",
    "Määrä",
    "Laatu",
]

# One typical amount for each hour of the day (UTC), in millionths of a kWh.
# Whole numbers avoid rounding surprises when the amounts are written or added up.
TYPICAL_AMOUNTS = [
    *[300_000, 250_000, 200_000, 200_000, 250_000, 500_000],  # 00-05, night
    *[1_200_000, 1_500_000, 1_100_000, 700_000, 600_000, 600_000],  # 06-11, morning peak
    *[600_000, 500_000, 500_000, 700_000, 1_100_000, 1_600_000],  # 12-17, afternoon
    *[2_000_000, 1_900_000, 1_500_000, 1_000_000, 600_000, 400_000],  # 18-23, evening peak
]


def make_csv(first_day: date, days: int, seed: int) -> bytes:
    """Return the whole file: a header and one row per hour, starting at 00:00 UTC."""
    if days < 1:
        raise ValueError(f"days must be at least 1, got {days}")
    if seed < 0:
        # Python treats seed -1 the same as 1, so two seeds would give the same file.
        raise ValueError(f"seed must be 0 or higher, got {seed}")

    # Python promises the same numbers for a seed only for random(), so nothing else is used.
    generator = random.Random(seed)
    first_hour = datetime.combine(first_day, time(0), tzinfo=UTC)

    text = io.StringIO(newline="")  # newline="" keeps \n as it is on every system
    writer = csv.writer(text, delimiter=";", lineterminator="\n")
    writer.writerow(HEADER)
    for hour in range(days * 24):
        start = first_hour + timedelta(hours=hour)
        factor = 0.5 + generator.random()  # random() is from 0 up to 1, so this is 0.5 up to 1.5
        millionths = int(TYPICAL_AMOUNTS[start.hour] * factor)
        amount = f"{millionths // 1_000_000},{millionths % 1_000_000:06}"
        # Not strftime: on Linux it can write years before 1000 with fewer digits.
        start_time = start.isoformat().replace("+00:00", "Z")
        writer.writerow(
            ["MADE-UP-0001", "8716867000030", "PT1H", "kWh", "BN01", start_time, amount, "OK"]
        )
    return text.getvalue().encode("utf-8")


def read_date(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"not a date like 2026-01-31: {text}") from error


def main(arguments: list[str]) -> None:
    parser = argparse.ArgumentParser(description="Write a made-up hourly electricity file.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--first-day", type=read_date, required=True)
    parser.add_argument("--days", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    options = parser.parse_args(arguments)

    try:
        content = make_csv(options.first_day, options.days, options.seed)
    except (ValueError, OverflowError) as error:  # OverflowError: the period goes past year 9999
        parser.error(str(error))

    try:
        with options.file.open("xb") as file:  # x: fail if the file exists, b: write bytes as is
            file.write(content)
    except FileExistsError:
        sys.exit(f"{options.file} already exists and was not changed. Give a new file name.")
    except OSError as error:
        sys.exit(f"Could not write the file: {error}")
    print(f"Wrote {options.file}: {options.days * 24} rows, seed {options.seed}")


if __name__ == "__main__":
    main(sys.argv[1:])
