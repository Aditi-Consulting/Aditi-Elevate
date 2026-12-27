from pathlib import Path
import shutil

import kagglehub

from app.config import DATA_DIR

DATASET_SLUG = "sumanthvrao/daily-climate-time-series-data"


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print("Downloading Kaggle dataset:", DATASET_SLUG)
    print("If prompted, configure Kaggle credentials as described in README.md.")

    downloaded_dir = Path(kagglehub.dataset_download(DATASET_SLUG))
    matches = list(downloaded_dir.rglob("DailyDelhiClimateTrain.csv"))

    if not matches:
        raise FileNotFoundError(
            "DailyDelhiClimateTrain.csv was not found in the downloaded dataset."
        )

    destination = DATA_DIR / "DailyDelhiClimateTrain.csv"
    shutil.copy2(matches[0], destination)
    print("Dataset ready:", destination)


if __name__ == "__main__":
    main()
