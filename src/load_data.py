import csv
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CSV_PATH = BASE_DIR / "data" / "source.csv"

INT_FIELDS = (
    "key_id",
    "season",
    "tier",
    "position",
    "played",
    "wins",
    "draws",
    "losses",
    "goals_for",
    "goals_against",
    "goal_difference",
    "points",
    "point_adjustment",
)


def parse_row(raw_row):
    record = {}
    for key, value in raw_row.items():
        cleaned = value.strip()
        if key in INT_FIELDS:
            record[key] = int(cleaned)
        else:
            record[key] = cleaned
    return record


def load_standings(csv_path=DEFAULT_CSV_PATH):
    rows = []
    with open(csv_path, mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for raw_row in reader:
            rows.append(parse_row(raw_row))
    return rows


if __name__ == "__main__":
    data = load_standings()
    print(f"Loaded rows: {len(data)}")
    if data:
        print("First record:", data[0])
