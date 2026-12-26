import csv
from pathlib import Path
from random import Random

DATA_DIR = Path(__file__).resolve().parent / "data"
ROWS_PER_DATASET = 500
RANDOM_SEED = 42

# Each tuple gives the target means for ROUGE-L, latency in milliseconds,
# and input length in tokens.
TRAFFIC_PROFILES = {
    "baseline": (0.48, 900, 180),
    "month_01": (0.48, 900, 180),
    "month_02": (0.48, 900, 260),
    "month_03": (0.33, 1_350, 260),
}


def simulate_traffic():
    rng = Random(RANDOM_SEED)
    DATA_DIR.mkdir(exist_ok=True)

    for dataset, (rouge_mean, latency_mean, token_mean) in TRAFFIC_PROFILES.items():
        path = DATA_DIR / f"{dataset}.csv"

        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file, fieldnames=["rouge_l", "latency_ms", "input_token_length"]
            )
            writer.writeheader()

            for _ in range(ROWS_PER_DATASET):
                writer.writerow({
                    "rouge_l": round(
                        min(1.0, max(0.0, rng.gauss(rouge_mean, 0.04))), 4
                    ),
                    "latency_ms": round(max(1, rng.gauss(latency_mean, 90)), 1),
                    "input_token_length": max(1, round(rng.gauss(token_mean, 25))),
                })

        print(f"Created drift/data/{path.name} with {ROWS_PER_DATASET} rows.")


if __name__ == "__main__":
    simulate_traffic()
