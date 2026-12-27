from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ARTIFACT_DIR = BASE_DIR / "artifacts"

MODEL_PATH = ARTIFACT_DIR / "best_model.joblib"
METADATA_PATH = ARTIFACT_DIR / "model_metadata.json"

# The API accepts the previous seven days of mean temperature.
WINDOW_SIZE = 7
MIN_TEMPERATURE = -20.0
MAX_TEMPERATURE = 60.0
