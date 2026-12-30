# Practical Data Question: Read a Sales CSV

## Assessment details

- **Participant:** Swara
- **GitHub username:** `Swara-Aditi`
- **Learning area:** Machine Learning
- **Chapter:** Chapter 02
- **Assessment:** Practical Data Question
- **Submission folder:** `participants/Swara-Aditi/ML/chapter-02-ml/practical-data-question/`

## Objective and approach

Use pandas to load `src/sales.csv`, display the first five rows, and report
missing-value counts for each column. The CSV is included with the submission.

## Setup and run

- Python 3
- Install the dependency with `python -m pip install pandas`.
- From this folder, run:

  ```bash
  python src/read_csv.py
  ```

## Validation and results

The script prints a five-row preview and a missing-value count for every
column. Expected columns are `Order_ID`, `Date`, `Product`, `Quantity`,
`Unit_Price`, and `Region`.

## Assumptions and limitations

The script expects `src/sales.csv` to be present and readable. It reports
missing values but does not clean or transform the data.
