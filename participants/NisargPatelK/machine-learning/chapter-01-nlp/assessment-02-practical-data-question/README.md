# Practical Data Question — Sales Data Inspection

## Participant

- **Name:** Nisarg Patel
- **GitHub username:** `NisargPatelK`

## Assessment

- **Learning area:** Machine Learning (`machine-learning`)
- **Chapter:** Chapter 01 — NLP
- **Assessment:** Assessment 02 — Practical Data Question

## Objective

Load a sales CSV dataset (`sales.csv`) using `pandas`, display the first five rows, and report the number of missing values in each column.

## Approach

- Reads `./sales.csv` into a `pandas.DataFrame` with `pd.read_csv("./sales.csv")`.
- Prints the first 5 rows via `df.head()`.
- Prints the missing-value count per column via `df.isna().sum()`.

## Files

- `main.py` — Loads and inspects the dataset.
- `sales.csv` — Input sales dataset (`10` records across `Order_ID`, `Date`, `Product`, `Quantity`, `Unit_Price`, `Region`).
- `requirements.txt` — Python dependency (`pandas`).
- `README.md` — Assessment documentation, setup, run steps, and validation results.

## Setup

- Python 3.8 or later (tested on Python 3.14)
- Install dependencies:

```bash
pip install -r requirements.txt
```

## How to run

From this assessment folder, run:

```bash
python main.py
```

## Validation and results

Verified running `python main.py` from this folder:
- Displays the first 5 rows (`Order_ID` `1001`–`1005`) via `df.head()`.
- Reports missing-value counts per column via `df.isna().sum()`:
  - `Order_ID`: `0`
  - `Date`: `0`
  - `Product`: `1`
  - `Quantity`: `2`
  - `Unit_Price`: `1`
  - `Region`: `2`

## References and limitations

- Uses the sample `sales.csv` dataset (`10` rows) included in this folder.
- Inspects and reports missing values without imputing or dropping rows.
