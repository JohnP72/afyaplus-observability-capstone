import csv
from pathlib import Path
from random import Random

COST_DIR = Path(__file__).resolve().parent
SOURCE = COST_DIR.parent / "drift" / "data" / "month_03.csv"
OUTPUT = COST_DIR / "traffic_30_days.csv"

DAYS = 30
REQUESTS_PER_FEATURE_PER_DAY = 400
FEATURE_OUTPUT_TOKEN_RANGES = {
    "Triage": (100, 200),
    "Scheduling": (40, 100),
    "Records Access": (60, 140),
}


def main():
    rng = Random(42)
    with SOURCE.open(newline="", encoding="utf-8") as file:
        input_lengths = [
            int(row["input_token_length"]) for row in csv.DictReader(file)
        ]
    if not input_lengths or min(input_lengths) < 1:
        raise ValueError("Month 3 must contain positive input token lengths.")

    fields = ["day", "feature", "model", "input_tokens", "output_tokens"]
    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for day in range(1, DAYS + 1):
            for feature, output_range in FEATURE_OUTPUT_TOKEN_RANGES.items():
                canary_count = REQUESTS_PER_FEATURE_PER_DAY // 4
                models = (
                    ["gpt-4o-mini"] * (REQUESTS_PER_FEATURE_PER_DAY - canary_count)
                    + ["gpt-4o"] * canary_count
                )
                rng.shuffle(models)

                for model in models:
                    writer.writerow({
                        "day": day,
                        "feature": feature,
                        "model": model,
                        "input_tokens": rng.choice(input_lengths),
                        "output_tokens": rng.randint(*output_range),
                    })

    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
