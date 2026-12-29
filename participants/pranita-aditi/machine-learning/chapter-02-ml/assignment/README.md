# Customer Feedback Analyzer

## Assigned Question

> **Practical Assignment**
>
> Build a Python application that analyzes a dataset containing customer feedback.
>
> The application must:
>
> - Load feedback data from a CSV file.
> - Clean and normalize the text.
> - Classify feedback as positive, negative, or neutral.
> - Extract at least one entity type, such as product or location.
> - Display the distribution of sentiment categories.
> - Create at least two visualizations.
> - Document assumptions and limitations.

### Requirements derived from the question

| Item | Value |
| --- | --- |
| Input | A CSV file of customer feedback. This submission supplies `src/sentiment-analysis.csv` (96 rows). |
| Output | Cleaned text samples, the sentiment distribution, extracted entities, and two PNG charts in `src/output/`. |
| Classification | VADER compound score mapped to `Positive`, `Neutral`, `Negative`. |
| Entities | Two types extracted: `PRODUCT` (keyword dictionary) and `LOCATION` (the `Location` column). |
| Visualizations | Two charts: sentiment distribution and product mentions. |
| Constraint | A missing CSV must be handled, not crash. The program prints `File not found`. |

## Project Description

This Python application reads customer feedback from a CSV file and runs it
through a short pipeline:

1. **Load** — every line of the supplied dataset is wrapped in an extra pair of
   double quotes, so `split_row()` unquotes each line with the `csv` module and
   then splits it into fields; the rows become a DataFrame.
2. **Clean and normalize** — text is lowercased, URLs and `@handles`/`#hashtags`
   are removed, curly apostrophes are normalized, and whitespace is collapsed.
   Punctuation is deliberately kept, because VADER uses `!` and `?` as intensity
   signals.
3. **Classify** — `vaderSentiment` scores each piece of feedback. VADER is a
   rule-based sentiment model built for short social-media style text, so it
   needs no training data. Its `compound` score is mapped with the standard
   thresholds: `>= 0.05` is `Positive`, `<= -0.05` is `Negative`, anything in
   between is `Neutral`.
4. **Extract entities** — `PRODUCT` entities come from a keyword dictionary that
   maps words such as `headphones`, `website`, or `flight` onto canonical
   categories; `LOCATION` entities are taken from the dataset's `Location`
   column.
5. **Report** — the sentiment distribution is printed with counts and
   percentages, along with the top products and locations and the agreement
   between VADER and the dataset's own `Sentiment` column.
6. **Visualize** — two charts are saved to `src/output/`.

## Project Structure

```text
assignment/
│
├── README.md
└── src/
    ├── customer_feedback_analyzer.py
    ├── sentiment-analysis.csv
    └── output/
        ├── sentiment_distribution.png
        └── product_mentions.png
```

The `output/` directory is created by the program on its first run.

## Sample Input (`sentiment-analysis.csv`)

```text
"Text, Sentiment, Source, Date/Time, User ID, Location, Confidence Score"
"""I love this product!"", Positive, Twitter, 2023-06-15 09:23:14, @user123, New York, 0.85"
"""The service was terrible."", Negative, Yelp Reviews, 2023-06-15 11:45:32, user456, Los Angeles, 0.65"
"""This movie is amazing!"", Positive, IMDb, 2023-06-15 14:10:22, moviefan789, London, 0.92"
...
```

Only the `Text` column is required. `Sentiment` and `Location` are used when
present: `Sentiment` as ground truth for the accuracy figure, `Location` as the
LOCATION entity.

## How to Run the Program

1. Make sure Python is installed on your system.
2. Install the dependencies:

```bash
pip install pandas matplotlib vaderSentiment
```

3. Run the script from any directory, since it locates `sentiment-analysis.csv`
   relative to itself:

```bash
python chapter-02-ml/assignment/src/customer_feedback_analyzer.py
```

## Expected Output

```text
Loaded 96 rows of feedback

Sample of cleaned text:
                                      clean_text predicted
                            i love this product!  Positive
                       the service was terrible.  Negative
                          this movie is amazing!  Positive
i'm so disappointed with their customer support.  Negative
              just had the best meal of my life!  Positive

Sentiment distribution:
           count  percent
predicted
Positive      48     50.0
Neutral       10     10.4
Negative      38     39.6

Agreement with the Sentiment column: 86.5%

Top PRODUCT entities:
Customer Support    22
Music               14
Product             13
Restaurant          12
Website             11
Movie                6
Book                 6
Theme Park           6
Hotel                4
Concert              3

Top LOCATION entities:
Location
Sydney           12
London           11
Toronto          10
Paris            10
Berlin           10
Los Angeles       9
New York          8
San Francisco     8
Mumbai            8
Orlando           5

Charts saved to .../assignment/src/output
```

The assumptions and limitations below are also printed at the end of every run.

### Why the agreement is 86.5%

The dataset labels every row either `Positive` or `Negative`, with no neutral
rows at all. VADER finds 10 rows genuinely neutral in wording — for example
*"The food at this restaurant was mediocre. Nothing special."* — and those count
as mismatches even though the classification is defensible. The disagreement is
therefore mostly about where the neutral band sits, not about polarity.

## Visualizations

| File | Chart | What it shows |
| --- | --- | --- |
| `sentiment_distribution.png` | Vertical bar chart | How many pieces of feedback fall into each sentiment category, labelled with counts and percentages. |
| `product_mentions.png` | Vertical bar chart | The ten most frequently mentioned products and services. |

Sentiment is a polarity scale, so the first chart uses green for positive, grey
for neutral, and red for negative. Every bar is also labelled with its value, so
no reading depends on colour alone.

## Exception Handling

If the CSV file is missing, the program displays:

```text
File not found
```

instead of raising a traceback. This is handled using the `FileNotFoundError`
exception.

## Assumptions

1. The CSV has `Text`, `Sentiment` and `Location` columns.
2. The feedback is short English text, which is what VADER is tuned for.
3. Cleaning keeps punctuation, because VADER reads `!` and `?` as intensity.
4. The `Location` column is already a clean place name, so it is used as the
   LOCATION entity as-is.
5. PRODUCT entities come from a keyword dictionary, so only the products listed
   in `PRODUCTS` can be recognised.
6. Each row is one independent piece of feedback; duplicate rows are counted
   separately rather than de-duplicated.

## Limitations

1. VADER is a lexicon, not a trained model: it misses sarcasm, irony and domain
   jargon.
2. Lowercasing the text removes the ALL-CAPS emphasis VADER would otherwise
   score higher.
3. This dataset has no neutral rows, so the accuracy figure says nothing about
   how well the neutral band is calibrated.
4. Entity extraction is dictionary-based, not a trained NER model: unlisted
   products are missed, and one keyword can stand for many real products (every
   `food` mention maps to `Restaurant`).
5. The sample is under 100 rows and skewed toward strongly worded feedback, so
   the percentages are not market-level findings.
6. VADER's thresholds are the published defaults; a different business might
   want a wider neutral band before acting on feedback.

## Python Concepts Used

- `vaderSentiment` `SentimentIntensityAnalyzer` and its `compound` score
- Pandas `DataFrame`, `apply()`, `value_counts()`, `reindex()`
- Matplotlib `bar()`, `bar_label()` and `savefig()` with the `Agg` backend
- Regular expressions (`re`) for text cleaning
- The `csv` module for splitting the double-quoted rows
- `collections.Counter` for entity frequency counts
- `pathlib.Path` for script-relative file locations
- `try-except` and `FileNotFoundError`

## Conclusion

This program demonstrates an end-to-end text analytics pipeline: loading
customer feedback from a CSV, normalising the text, classifying it into three
sentiment categories with VADER, extracting product and location entities,
reporting the sentiment distribution, and visualising the results in two charts
— with the assumptions and limitations of that approach stated openly.
