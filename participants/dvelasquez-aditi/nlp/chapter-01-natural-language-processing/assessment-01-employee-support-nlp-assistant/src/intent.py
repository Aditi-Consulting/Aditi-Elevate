"""TF-IDF + logistic regression intent classifier."""
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

from preprocess import normalize

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_rows(name):
    with open(DATA_DIR / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def train_model(rows=None):
    rows = rows or load_rows("train.csv")
    features = make_union(
        TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True))
    model = make_pipeline(features, LogisticRegression(C=10, max_iter=2000))
    model.fit([normalize(r["text"]) for r in rows], [r["intent"] for r in rows])
    return model


def predict(model, text):
    """Return (intent, probability) for the most likely intent."""
    probabilities = model.predict_proba([normalize(text)])[0]
    best = probabilities.argmax()
    return str(model.classes_[best]), float(probabilities[best])
