# Assessment 01 - Superstore Segment Classification

## Objective

Build an end-to-end machine-learning project that predicts the customer
`Segment` (Consumer, Corporate, or Home Office) from sales-order information.

## Included dataset

`datasets/sales.csv` is the Kaggle [Superstore Dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final).
It contains 9,994 order-line records and uses `Segment` as the classification
target.

## Setup

From the repository root:

```powershell
python -m pip install -r participants\aditi-Anirudh\deep-learning\chapter-02-machine-learning\assessment-01-svm-classification\requirements.txt
```

## Run

```powershell
python participants\aditi-Anirudh\deep-learning\chapter-02-machine-learning\assessment-01-svm-classification\src\app.py
```

The executable script performs cleaning, exploratory analysis, feature
preparation, customer-grouped model validation, Logistic Regression and Linear
SVM comparison, evaluation, and recommendation. Customer identifiers and names
are excluded from the model features. Preprocessing is fitted on training
folds only.

See [svm-project.md](svm-project.md) for the complete assignment report.
