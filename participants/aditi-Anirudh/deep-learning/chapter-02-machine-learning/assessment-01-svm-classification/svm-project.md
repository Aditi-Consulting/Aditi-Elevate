# End-to-End Superstore Segment Classification Project

## 1. Problem Statement

Predict a customer's `Segment`: `Consumer`, `Corporate`, or `Home Office`,
using sales-order characteristics.

## 2. Dataset Description

The source is Kaggle's
[Superstore Dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final),
stored locally as `datasets/sales.csv`. The supplied file has 9,994 order-line
records and 21 columns covering orders, shipping, customers, products,
geography, sales, discounts, and profit.

The target is `Segment`. There are 793 unique customers; each customer belongs
to one segment. Customer ID is retained only to create customer-separated
training and test sets, never as a model feature.

## 3. Data Cleaning

The program:

1. Reads UTF-8 CSVs, falling back to Windows-1252 for the supplied Kaggle file.
2. Verifies that required columns exist and that at least two target classes
   are present.
3. Removes duplicate rows and records missing the target.
4. Parses order and shipping dates and extracts order month, order weekday, and
   shipping duration.
5. Imputes any missing numeric and categorical features inside the model
   pipeline, fitted on training data only.

## 4. Exploratory Data Analysis

The script reports the dataset shape, number of customers, target counts,
missing values, numeric descriptive statistics, and sales summaries by
customer segment.

For the supplied file, the target counts are:

- Consumer: 5,191
- Corporate: 3,020
- Home Office: 1,783

## 5. Feature Preparation

- Uses sales, quantity, discount, profit, shipping mode, city, state, region,
  category, and sub-category, plus engineered date features.
- Excludes customer names, customer IDs, product identifiers/names, row/order
  IDs, and postal code from model features.
- Median-imputes and standardizes numeric columns.
- Most-frequent-imputes and one-hot encodes categorical columns.
- Keeps all records for each customer on the same side of each validation
  split to reduce customer-level data leakage.

## 6. Candidate Models

### Logistic Regression

An interpretable linear baseline with balanced class weights.

### Linear SVM

The SVM candidate is `LinearSVC`, which is computationally practical for this
dataset and one-hot encoded features. Numeric inputs are standardized because
SVM is sensitive to feature scale.

## 7. Evaluation

The project reports accuracy, macro precision/recall/F1, weighted F1,
classification reports, and confusion matrices. It also computes 5-fold
stratified customer-grouped cross-validation using macro F1.

Macro F1 is used for model selection so each of the three segments contributes
equally. The test metrics are kept separate from cross-validation for an
unbiased final check.

## 8. Comparison and Recommendation

The script prints a side-by-side comparison of both candidates. It recommends
the candidate with the highest mean customer-grouped cross-validation macro
F1, then provides held-out test results and per-class metrics for review.

On the current dataset run, Linear SVM had a mean grouped cross-validation
macro F1 of 0.3282 and a held-out test macro F1 of 0.3365 (accuracy 0.4347).
Logistic Regression had a mean grouped cross-validation macro F1 of 0.3181.
Linear SVM is the better of these two candidates, but its results are weak;
its performance should not be presented as production-ready. Additional
customer-level feature engineering and model evaluation would be needed.

## 9. Run the Project

Install dependencies from the repository root:

```powershell
python -m pip install -r participants\aditi-Anirudh\deep-learning\chapter-02-machine-learning\assessment-01-svm-classification\requirements.txt
```

Run the model:

```powershell
python participants\aditi-Anirudh\deep-learning\chapter-02-machine-learning\assessment-01-svm-classification\src\app.py
```

## 10. Algorithm Steps

1. Load and validate the Kaggle Superstore CSV.
2. Remove duplicates and rows without target labels.
3. Set `Segment` as the target and retain customer ID only for group splitting.
4. Remove personal and identifier fields from features.
5. Extract month, weekday, and shipping duration from dates.
6. Split customers into training and test folds while preserving class ratios.
7. Fit preprocessing and train Logistic Regression and Linear SVM candidates.
8. Evaluate using grouped cross-validation and held-out test metrics.
9. Compare results and recommend the model with the best cross-validation
   macro F1.
