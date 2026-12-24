
import re
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import spacy

from transformers import pipeline


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset" / "flipkart_product.csv"

OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. LOAD PRETRAINED SENTIMENT MODEL
# ==========================================

print("Loading pretrained sentiment model...")

sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
)

print("Sentiment model loaded successfully!")


# ==========================================
# 3. LOAD PRETRAINED NER MODEL
# ==========================================

print("\nLoading pretrained NER model...")

nlp = spacy.load("en_core_web_sm")

print("NER model loaded successfully!")


# ==========================================
# 4. LOAD DATASET
# ==========================================

print("\nLoading customer feedback dataset...")

df = pd.read_csv(DATASET_PATH, encoding="latin1")

print("Dataset loaded successfully!")

print("\nDataset Preview:")
print(df.head())


required_columns = ["Review", "Summary", "ProductName"]

for column in required_columns:

    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")


# ==========================================
# 5. COMBINE CUSTOMER FEEDBACK
# ==========================================

df["Feedback"] = (
    df["Review"].fillna("").astype(str)
    + " "
    + df["Summary"].fillna("").astype(str)
)

print("\nCustomer feedback combined successfully!")


# ==========================================
# 6. TEXT CLEANING
# ==========================================

def clean_text(text):

    text = str(text).lower()

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Remove HTML tags
    text = re.sub(r"<[^>]*>", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


df["Cleaned_Feedback"] = df["Feedback"].apply(clean_text)

print("Text cleaning completed!")


# ==========================================
# 7. SENTIMENT CLASSIFICATION
# ==========================================

print("\nClassifying customer feedback...")

feedback_list = df["Cleaned_Feedback"].tolist()

sentiments = []

batch_size = 16

for i in range(0, len(feedback_list), batch_size):

    batch = feedback_list[i:i + batch_size]

    valid_texts = [
        text if text.strip() else " "
        for text in batch
    ]

    results = sentiment_analyzer(
        valid_texts,
        batch_size=batch_size,
        truncation=True,
        max_length=512
    )

    for text, result in zip(batch, results):

        if not text.strip():
            sentiments.append("neutral")
        else:
            sentiments.append(result["label"].lower())

    print(
        f"Processed {min(i + batch_size, len(feedback_list))}"
        f" / {len(feedback_list)} reviews"
    )


df["Sentiment"] = sentiments

print("\nSentiment classification completed!")


# ==========================================
# 8. ENTITY EXTRACTION USING NER
# ==========================================

print("\nExtracting entities from customer reviews...")


# Map spaCy labels to readable entity categories

ENTITY_LABELS = {
    "PRODUCT": "PRODUCT",
    "ORG": "ORGANIZATION",
    "GPE": "LOCATION",
    "LOC": "LOCATION",
    "FAC": "LOCATION"
}


def extract_entities(review, product_name):

    if not isinstance(review, str) or not review.strip():
        return [], [], [], []

    # Process review using pretrained NER model
    doc = nlp(review)

    extracted_entities = []
    products = []
    organizations = []
    locations = []

    # Extract entities recognized by the NER model
    for ent in doc.ents:

        if ent.label_ in ENTITY_LABELS:

            entity_type = ENTITY_LABELS[ent.label_]

            entity = {
                "entity": ent.text,
                "type": entity_type
            }

            extracted_entities.append(entity)

            if entity_type == "PRODUCT":
                products.append(ent.text)

            elif entity_type == "ORGANIZATION":
                organizations.append(ent.text)

            elif entity_type == "LOCATION":
                locations.append(ent.text)

    # Also check whether the dataset's product name
    # is explicitly mentioned in the review.
    # This is a metadata-based supplement, not NER.

    if isinstance(product_name, str):

        product_name = product_name.strip()

        if product_name and product_name.lower() in review.lower():

            if not any(
                p.lower() == product_name.lower()
                for p in products
            ):

                products.append(product_name)

                extracted_entities.append({
                    "entity": product_name,
                    "type": "PRODUCT"
                })

    # Remove duplicates while preserving order

    products = list(dict.fromkeys(products))
    organizations = list(dict.fromkeys(organizations))
    locations = list(dict.fromkeys(locations))

    return (
        extracted_entities,
        products,
        organizations,
        locations
    )


# Apply entity extraction to each review

entity_results = df.apply(
    lambda row: extract_entities(
        row["Cleaned_Feedback"],
        row["ProductName"]
    ),
    axis=1
)


# Create separate columns

df["Extracted_Entities"] = entity_results.apply(
    lambda x: x[0]
)

df["Product_Entities"] = entity_results.apply(
    lambda x: ", ".join(x[1])
)

df["Organization_Entities"] = entity_results.apply(
    lambda x: ", ".join(x[2])
)

df["Location_Entities"] = entity_results.apply(
    lambda x: ", ".join(x[3])
)


print("\nEntity extraction completed!")


# ==========================================
# 9. PRODUCT ENTITY FROM DATASET
# ==========================================

# Retain the original dataset product name separately

df["Product_Entity"] = (
    df["ProductName"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
    .replace("", "Unknown")
)


# ==========================================
# 10. SENTIMENT DISTRIBUTION
# ==========================================

sentiment_counts = (
    df["Sentiment"]
    .value_counts()
    .reindex(["positive", "neutral", "negative"], fill_value=0)
)

print("\n================================")
print("SENTIMENT DISTRIBUTION")
print("================================")

print(sentiment_counts)


# ==========================================
# 11. ENTITY DISTRIBUTION
# ==========================================

print("\n================================")
print("ENTITY EXTRACTION RESULTS")
print("================================")

print("\nExtracted Products:")
print(df["Product_Entities"].value_counts().head(10))

print("\nExtracted Organizations:")
print(df["Organization_Entities"].value_counts().head(10))

print("\nExtracted Locations:")
print(df["Location_Entities"].value_counts().head(10))


# ==========================================
# 12. VISUALIZATION 1
# SENTIMENT DISTRIBUTION
# ==========================================

plt.figure(figsize=(8, 5))

sentiment_counts.plot(
    kind="bar",
    color=["green", "gray", "red"]
)

plt.title("Customer Feedback Sentiment Distribution")

plt.xlabel("Sentiment")

plt.ylabel("Number of Reviews")

plt.xticks(rotation=0)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "sentiment_distribution.png",
    dpi=150
)

plt.close()


# ==========================================
# 13. VISUALIZATION 2
# TOP 10 PRODUCTS
# ==========================================

top_products = (
    df[df["Product_Entity"] != "Unknown"]
    ["Product_Entity"]
    .value_counts()
    .head(10)
)

plt.figure(figsize=(10, 6))

top_products.sort_values().plot(
    kind="barh",
    color="skyblue"
)

plt.title("Top 10 Products by Number of Reviews")

plt.xlabel("Number of Reviews")

plt.ylabel("Product Name")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_products.png",
    dpi=150
)

plt.close()


# ==========================================
# 14. VISUALIZATION 3
# EXTRACTED ENTITY TYPES
# ==========================================

entity_counts = pd.Series({
    "Products": sum(
        len(x.split(", ")) for x in df["Product_Entities"] if x
    ),
    "Organizations": sum(
        len(x.split(", ")) for x in df["Organization_Entities"] if x
    ),
    "Locations": sum(
        len(x.split(", ")) for x in df["Location_Entities"] if x
    )
})

plt.figure(figsize=(8, 5))

entity_counts.plot(
    kind="bar",
    color=["skyblue", "orange", "purple"]
)

plt.title("Extracted Entity Distribution")

plt.xlabel("Entity Type")

plt.ylabel("Number of Extracted Entities")

plt.xticks(rotation=0)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "entity_distribution.png",
    dpi=150
)

plt.close()


# ==========================================
# 15. SAVE ANALYZED DATASET
# ==========================================

output_file = OUTPUT_DIR / "analyzed_feedback.csv"

df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 16. FINAL OUTPUT
# ==========================================

print("\n================================")
print("ANALYSIS COMPLETED SUCCESSFULLY")
print("================================")

print("\nTotal Reviews:", len(df))

print("\nSentiment Distribution:")
print(sentiment_counts)

print("\nTotal Extracted Products:",
      sum(bool(x) for x in df["Product_Entities"]))

print("\nTotal Reviews with Extracted Organizations:",
      sum(bool(x) for x in df["Organization_Entities"]))

print("\nTotal Reviews with Extracted Locations:",
      sum(bool(x) for x in df["Location_Entities"]))

print("\nGenerated Files:")

print("1. analyzed_feedback.csv")
print("2. sentiment_distribution.png")
print("3. top_products.png")
print("4. entity_distribution.png")

print("\nOutput Directory:", OUTPUT_DIR)
