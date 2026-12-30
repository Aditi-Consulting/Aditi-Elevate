# Customer Feedback Analyzer

## Assessment details

- **Participant:** Swara
- **GitHub username:** `Swara-Aditi`
- **Learning area:** Machine Learning
- **Chapter:** Chapter 02
- **Assessment:** Customer Feedback Analyzer
- **Submission folder:** `participants/Swara-Aditi/ML/chapter-02-ml/Assignment/`

## Objective

Analyze customer feedback from a CSV file, classify its sentiment, extract
entities, summarize sentiment counts, and create visualizations.

## Approach

The script combines the `Review` and `Summary` fields, lowercases the text,
removes URLs and HTML tags, and normalizes whitespace. It classifies sentiment
with the pretrained Hugging Face model
`cardiffnlp/twitter-roberta-base-sentiment-latest`. spaCy's
`en_core_web_sm` model extracts product, organization, and location entities;
a case-insensitive full product-name match supplements product extraction.
The script prints sentiment counts, creates three charts, and writes an
analyzed CSV.

More detail about preprocessing, entity extraction, assumptions, and
limitations is in [`src/README.md`](src/README.md).

## Setup

- Python 3.9 or later
- Install Python packages from this folder:

  ```bash
  python -m pip install -r requirements.txt
  python -m spacy download en_core_web_sm
  ```

- Place the course-provided `flipkart_product.csv` at
  `src/dataset/flipkart_product.csv`. The dataset is not committed because it
  is a large input file; use the approved course source.
- On first run, the Hugging Face sentiment model is downloaded and requires
  network access.

## How to run

From this assessment folder, run:

```bash
python src/customer_feedback_analyzer.py
```

The script creates `src/output/` if needed. It saves sentiment, top-product,
and entity-distribution charts there, along with `analyzed_feedback.csv`.
The generated CSV is excluded from git because it is a large derived file.

## Validation and results

The script checks that the input contains `Review`, `Summary`, and
`ProductName` columns. It was run successfully against a 100-row sample of the
course dataset: all three sentiment labels were produced, entity extraction
completed, and all three charts were generated. The full dataset has 189,874
reviews and takes substantially longer to process on CPU. The included charts
show the 100-row validation sample. The expected sentiment labels are
positive, neutral, and negative.

## References and limitations

- Sentiment model: `cardiffnlp/twitter-roberta-base-sentiment-latest`.
- Entity model: spaCy `en_core_web_sm`.
- Reviews are assumed to be primarily in English. The sentiment model was
  trained primarily on Twitter text, and the general-purpose NER model can
  miss or misclassify entities in product reviews.
- Long sentiment inputs are truncated at 512 tokens. Sarcasm, mixed sentiment,
  and spelling variations can reduce accuracy.
- Product-name matching only recognizes a full case-insensitive substring.
- Preprocessing does not include stop-word removal, stemming, or lemmatization.
