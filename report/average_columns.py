import csv
import sys


def read_rows(path):
    with open(path) as f:
        reader = csv.DictReader(f)
        return list(reader)


def column_averages(rows):
    totals = {}
    counts = {}
    for row in rows:
        for name, value in row.items():
            try:
                number = float(value)
            except ValueError:
                continue
            totals[name] = totals.get(name, 0) + number
            counts[name] = counts.get(name, 0) + 1
    return {name: totals[name] / counts[name] for name in totals}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python3 average_columns.py data.csv")
        sys.exit(1)
    averages = column_averages(read_rows(sys.argv[1]))
    for name, average in averages.items():
        print(name, round(average, 2))
