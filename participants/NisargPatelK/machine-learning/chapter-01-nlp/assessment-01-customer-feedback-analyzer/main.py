import re
import matplotlib.pyplot as plt
import pandas as pd
import spacy
from nltk.sentiment import SentimentIntensityAnalyzer


# ==========================================
# 1. Data Loading and Cleaning
# ==========================================
columns_needed = ["Summary", "Text"]
max_rows = 3500  # Limit rows so the full pipeline runs within ~30 seconds
df = pd.read_csv("Reviews.csv", usecols=columns_needed, nrows=max_rows)

# Combine summary and review text into a single feedback column and handle missing values
df["raw_feedback"] = (
    df["Summary"].fillna("") + " " + df["Text"].fillna("")
).str.strip()


# ==========================================
# 2. NLP Preprocessing (Text Normalization)
# ==========================================
def normalize_text(text):
    text = str(text).lower()                     # Convert to lowercase
    text = re.sub(r"http\S+|www\S+", "", text)   # Remove URLs
    text = re.sub(r"[^a-z\s]", "", text)         # Remove punctuation and numbers
    text = re.sub(r"\s+", " ", text).strip()     # Remove extra spaces
    return text


df["feedback"] = df["raw_feedback"].apply(normalize_text)


# ==========================================
# 3. Sentiment Analysis
# ==========================================
analyzer = SentimentIntensityAnalyzer()


def classify_sentiment(text):
    """Classify feedback as Positive, Negative, or Neutral using VADER compound score."""
    compound_score = analyzer.polarity_scores(text)["compound"]

    if compound_score >= 0.05:
        return "Positive"
    elif compound_score <= -0.05:
        return "Negative"
    else:
        return "Neutral"


df["sentiment"] = df["feedback"].apply(classify_sentiment)


# ==========================================
# 4. Entity Extraction
# ==========================================
# Disable unused pipeline components while keeping tok2vec + ner for speed
nlp = spacy.load("en_core_web_sm", disable=["tagger", "parser", "attribute_ruler", "lemmatizer"])


def extract_entities(texts, target_labels=("GPE", "PRODUCT", "ORG"), batch_size=512):
    """Extract target entity types from unnormalized feedback text using spaCy."""
    return [
        [ent.text for ent in doc.ents if ent.label_ in target_labels]
        for doc in nlp.pipe((str(text) for text in texts), batch_size=batch_size)
    ]


df["extracted_entities"] = extract_entities(df["raw_feedback"])


# ==========================================
# 5. Sentiment Distribution and Sample Output
# ==========================================
print(df[["feedback", "sentiment"]].head())
print("\nSentiment Distribution:")
print(df["sentiment"].value_counts())
print("\nSample Extracted Entities:")
print(df[["raw_feedback", "extracted_entities"]].head())


# ==========================================
# 6. Data Visualization
# ==========================================
# Visualization 1: Sentiment Distribution Pie Chart
sentiment_counts = df["sentiment"].value_counts()
sentiment_colors = {
    "Positive": "#2ca02c",
    "Negative": "#d62728",
    "Neutral": "#7f7f7f",
}
colors = [sentiment_colors[label] for label in sentiment_counts.index]

plt.figure(figsize=(7, 7))
plt.pie(
    sentiment_counts.values,
    labels=sentiment_counts.index,
    autopct="%1.1f%%",
    startangle=140,
    colors=colors,
)
plt.title("Sentiment Distribution of Customer Feedback")
plt.tight_layout()

# Visualization 2: Top 10 Extracted Entities Bar Chart
top_entities = (
    df["extracted_entities"]
    .explode()
    .dropna()
    .astype(str)
    .str.strip()
    .loc[lambda s: s != ""]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(10, 6))
plt.barh(top_entities.index[::-1], top_entities.values[::-1], color="#1f77b4")
plt.xlabel("Mention Count")
plt.ylabel("Entity")
plt.title("Top 10 Extracted Entities (GPE / PRODUCT / ORG)")
plt.grid(axis="x", alpha=0.25)
plt.tight_layout()

plt.show()
