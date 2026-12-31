"""Customer Feedback Analyzer.

Loads customer feedback from a CSV file, cleans the text, classifies it as
positive / negative / neutral with VADER, extracts product and location
entities, prints the sentiment distribution and saves two charts.

Run it with:  python customer_feedback_analyzer.py
"""

import csv
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save PNG files instead of opening a window

import matplotlib.pyplot as plt
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

CSV_PATH = Path(__file__).parent / "sentiment-analysis.csv"
OUTPUT_DIR = Path(__file__).parent / "output"

CATEGORIES = ["Positive", "Neutral", "Negative"]
COLORS = ["#0ca30c", "#898781", "#d03b3b"]

# PRODUCT entity: a word in the feedback -> the product or service it names.
PRODUCTS = {
    "product": "Product", "order": "Product", "ordered": "Product",
    "purchased": "Product", "packaging": "Product",
    "headphones": "Headphones", "delivery": "Delivery", "flight": "Airline",
    "hotel": "Hotel", "cruise": "Cruise", "vacation": "Travel",
    "restaurant": "Restaurant", "cafe": "Restaurant", "food": "Restaurant",
    "meal": "Restaurant", "website": "Website", "navigation": "Website",
    "app": "Mobile App", "support": "Customer Support",
    "service": "Customer Support", "staff": "Customer Support",
    "store": "Retail Store", "movie": "Movie", "show": "TV Show",
    "book": "Book", "song": "Music", "album": "Music", "playlist": "Music",
    "band": "Music", "music": "Music", "concert": "Concert",
    "performance": "Concert", "game": "Game", "park": "Theme Park",
    "coaster": "Theme Park", "ride": "Theme Park",
}

vader = SentimentIntensityAnalyzer()


def split_row(line):
    """Split one line of the CSV.

    Every line in this file is wrapped in an extra pair of quotes, so it is
    unquoted once and then split into fields.
    """
    inner = next(csv.reader([line]))[0]
    return next(csv.reader([inner], skipinitialspace=True))


def load_feedback(path):
    """Read the CSV file into a DataFrame."""
    lines = [line for line in path.read_text(encoding="utf-8").splitlines()
             if line.strip()]
    rows = [split_row(line) for line in lines]
    header = [name.strip() for name in rows[0]]
    return pd.DataFrame([row for row in rows[1:] if len(row) == len(header)],
                        columns=header)


def clean_text(text):
    """Lowercase the text and drop URLs and @handles.

    Punctuation stays, because VADER reads '!' and '?' as intensity.
    """
    text = text.lower()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[@#]\w+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def classify(text):
    """Classify cleaned text using VADER's compound score."""
    score = vader.polarity_scores(text)["compound"]
    if score >= 0.05:
        return "Positive"
    if score <= -0.05:
        return "Negative"
    return "Neutral"


def find_products(text):
    """PRODUCT entity: the products and services named in the feedback."""
    return sorted({PRODUCTS[word] for word in re.findall(r"[a-z]+", text)
                   if word in PRODUCTS})


def bar_chart(counts, title, label, colors, path):
    """Save a labelled bar chart of a Series."""
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(counts.index, counts, width=0.6, color=colors)
    ax.bar_label(bars, padding=3)

    ax.set_title(title, loc="left")
    ax.set_ylabel(label)
    ax.set_ylim(0, counts.max() * 1.15)
    ax.spines[["top", "right"]].set_visible(False)
    if len(counts) > 3:
        plt.xticks(rotation=30, ha="right")

    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


ASSUMPTIONS = """
Assumptions
  1. The CSV has 'Text', 'Sentiment' and 'Location' columns.
  2. The feedback is short English text, which is what VADER is tuned for.
  3. Cleaning keeps punctuation, because VADER reads '!' and '?' as intensity.
  4. The 'Location' column is already a clean place name, so it is used as the
     LOCATION entity as-is.
  5. Only the products listed in PRODUCTS can be recognised.

Limitations
  1. VADER is a lexicon, not a trained model: it misses sarcasm and jargon.
  2. Lowercasing removes the ALL-CAPS emphasis VADER would score higher.
  3. This dataset has no neutral rows, so the accuracy figure says nothing
     about how well the neutral band is calibrated.
  4. Entity extraction is dictionary-based, so unlisted products are missed and
     one keyword stands for many real ones ('food' -> 'Restaurant').
  5. The sample is under 100 rows, so the percentages are not market findings.
"""


def main():
    try:
        df = load_feedback(CSV_PATH)
    except FileNotFoundError:
        print("File not found")
        return

    df["clean_text"] = df["Text"].apply(clean_text)
    df["predicted"] = df["clean_text"].apply(classify)

    print(f"Loaded {len(df)} rows of feedback\n")
    print("Sample of cleaned text:")
    print(df[["clean_text", "predicted"]].head().to_string(index=False), "\n")

    sentiment = df["predicted"].value_counts().reindex(CATEGORIES, fill_value=0)
    percent = (sentiment / len(df) * 100).round(1)
    print("Sentiment distribution:")
    print(pd.DataFrame({"count": sentiment, "percent": percent}).to_string(), "\n")

    actual = df["Sentiment"].str.title()
    print(f"Agreement with the Sentiment column: "
          f"{(actual == df['predicted']).mean() * 100:.1f}%\n")

    products = pd.Series(dict(Counter(
        name for text in df["clean_text"] for name in find_products(text)
    ).most_common(10)))
    print("Top PRODUCT entities:")
    print(products.to_string(), "\n")

    print("Top LOCATION entities:")
    print(df["Location"].value_counts().head(10).to_string(), "\n")

    OUTPUT_DIR.mkdir(exist_ok=True)
    bar_chart(sentiment, "Customer feedback by sentiment category",
              "Pieces of feedback", COLORS,
              OUTPUT_DIR / "sentiment_distribution.png")
    bar_chart(products, "Most mentioned products and services",
              "Mentions", "#2a78d6", OUTPUT_DIR / "product_mentions.png")
    print(f"Charts saved to {OUTPUT_DIR}")

    print(ASSUMPTIONS)


if __name__ == "__main__":
    main()
