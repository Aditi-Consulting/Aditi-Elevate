# Customer Feedback Analyzer

## Participant

- **Name:** Nisarg Patel
- **GitHub username:** `NisargPatelK`

## Assessment

- **Learning area:** Machine Learning (`machine-learning`)
- **Chapter:** Chapter 01 — NLP
- **Assessment:** Assessment 01 — Customer Feedback Analyzer

## Objective

Build a Python application that analyzes a dataset containing customer feedback. The application must:

1. Load feedback data from a CSV file.
2. Clean and normalize the text.
3. Classify feedback as positive, negative, or neutral.
4. Extract at least one entity type, such as product or location.
5. Display the distribution of sentiment categories.
6. Create at least two visualizations.
7. Document assumptions and limitations.

## Approach

`main.py` is structured into six clearly segmented stages:

1. **Data Loading & Cleaning** — Reads `Summary` and `Text` from `Reviews.csv` (capped at `max_rows = 3500` so the pipeline finishes in ~20–30s on CPU), fills missing values with `""`, and combines them into `raw_feedback`.
2. **NLP Preprocessing** — Applies `normalize_text` to lowercase text, strip URLs, remove punctuation/numbers, and collapse extra whitespace into `feedback`.
3. **Sentiment Analysis** — Classifies each review as `Positive`, `Negative`, or `Neutral` using NLTK VADER (`SentimentIntensityAnalyzer`) compound scores (`>= 0.05` Positive, `<= -0.05` Negative, otherwise Neutral).
4. **Entity Extraction** — Extracts `GPE`, `PRODUCT`, and `ORG` entities from unnormalized `raw_feedback` (preserving capitalization cues) using spaCy `en_core_web_sm` via batched `nlp.pipe` with unused pipeline components (`tagger`, `parser`, `attribute_ruler`, `lemmatizer`) disabled for speed.
5. **Sentiment Distribution Output** — Prints sample classified feedback, sentiment counts, and sample extracted entities.
6. **Data Visualization** — Displays two Matplotlib charts:
   - **Sentiment Distribution Pie Chart** (`Positive`, `Negative`, `Neutral` percentages).
   - **Top 10 Extracted Entities Bar Chart** (horizontal bar chart of the most-mentioned entities).

## Files

- `main.py` — Full customer feedback analysis pipeline and visualizations.
- `requirements.txt` — Python package dependencies.
- `.gitignore` — Excludes the local `Reviews.csv` dataset and Python cache files.
- `README.md` — Assessment documentation, setup instructions, results, assumptions, and limitations.

## Setup

- Python 3.10 or later (tested on Python 3.14)
- Install dependencies and required NLP resources:

```bash
pip install -r requirements.txt
python -m nltk.downloader vader_lexicon
python -m spacy download en_core_web_sm
```

- **Dataset:** Place the Amazon Fine Food Reviews `Reviews.csv` dataset in this assessment folder (`participants/NisargPatelK/machine-learning/chapter-01-nlp/assessment-01-customer-feedback-analyzer/Reviews.csv`). It is excluded from Git via `.gitignore` because the file (~287 MB) exceeds GitHub's 100 MB limit.

## How to run

From this assessment folder, run:

```bash
python main.py
```

## Validation and results

Verified end-to-end execution of `main.py` on the first `3,500` rows of `Reviews.csv` (`MPLBACKEND=Agg`):

- **Runtime:** ~20–34 seconds on CPU
- **Sentiment Distribution (`3,500` reviews):**
  - `Positive`: `3069`
  - `Negative`: `372`
  - `Neutral`: `59`
- **Top 10 Extracted Entities (`GPE` / `PRODUCT` / `ORG`):** `Amazon` (`374`), `BBQ` (`41`), `Kettle` (`34`), `China` (`32`), `Oreos` (`28`), `Amazon.com` (`26`), `Kettle Brand` (`26`), `MSG` (`25`), `Harmony Farms` (`19`), `K-Cups` (`18`).
- **Visualizations:** Renders both the Sentiment Distribution pie chart and Top 10 Extracted Entities horizontal bar chart via `plt.show()`.

## References and limitations

### References
- Dataset: Amazon Fine Food Reviews (`Reviews.csv`)
- Sentiment model: NLTK VADER (`SentimentIntensityAnalyzer`)
- NER model: spaCy (`en_core_web_sm`)

### Assumptions
- **Relevant text columns:** Assumes `Summary` and `Text` contain all meaningful customer feedback, and missing values can safely be replaced with `""`.
- **Representative subset (`max_rows = 3500`):** Assumes the first 3,500 rows of `Reviews.csv` provide a representative sample while keeping end-to-end CPU runtime under ~30 seconds (the full file contains 568,454 rows).
- **VADER thresholds:** Uses standard VADER compound thresholds (`>= 0.05` Positive, `<= -0.05` Negative, otherwise Neutral).

### Limitations
- **Partial dataset coverage:** Capping `pd.read_csv` with `nrows=3500` avoids long CPU runtimes (~40+ minutes for spaCy NER across all 568,454 rows) but omits later rows in `Reviews.csv`.
- **Normalization reduces VADER emphasis signals:** Lowercasing and stripping punctuation before VADER removes capitalization and exclamation marks that VADER normally uses to amplify sentiment intensity.
- **Rule-based sentiment constraints:** VADER is lexicon-based and can struggle with sarcasm, subtle phrasing, or domain-specific food/product terms.
- **Pre-trained NER domain mismatch:** spaCy's `en_core_web_sm` is trained on general web/news text rather than food/e-commerce reviews, so it can misclassify abbreviations/food terms (e.g., `BBQ`, `MSG`), miss lowercase brand mentions, and split surface variants (e.g., `Amazon` vs. `Amazon.com`, `Kettle` vs. `Kettle Brand`).
- **No duplicate deduplication:** Repeated reviews for product variants in `Reviews.csv` are counted each time they appear in the sampled rows.
