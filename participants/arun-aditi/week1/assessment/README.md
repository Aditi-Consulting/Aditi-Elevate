# Customer Churn Prediction – Week 1 Assessment

Dataset URL - https://www.kaggle.com/datasets/deaneshtakkallapati/customer-churn-prediction?resource=download

## Problem Statement

Build a Python-based machine learning prototype that predicts whether a customer is likely to churn.

The solution must:

- Load data from a CSV file.
- Perform basic data-quality checks.
- Handle missing values.
- Separate features and target.
- Split the data into training and testing sets.
- Train at least two classification models.
- Compare the models using at least three relevant metrics.
- Explain the selected model.
- Include unit tests for at least three utility functions.
- Include a README file with setup and execution instructions.

---

## Project Structure

```
assessment/
├── Customer-Churn.csv        # input data (7,043 customers, 21 columns)
├── requirements.txt          # Python dependencies
├── README.md                 # this file
├── src/
│   ├── churn_utils.py        # reusable utility functions (load, check, clean, split, evaluate)
│   └── train.py              # end-to-end pipeline: runs every step and prints results
├── tests/
│   └── test_churn_utils.py   # unit tests for the utility functions (pytest)
└── outputs/                  # created when train.py runs
    ├── model_comparison.csv  # metrics for every model
    ├── feature_importance.csv# top features of the selected model
    ├── summary.json          # data-quality report + metrics + selected model
    └── best_model.joblib     # trained pipeline (not committed to git)
```

## Setup

Requires Python 3.10 or newer. Run these commands from the `assessment` folder.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 2. Install the dependencies
pip install -r requirements.txt
```

## How to Run

```bash
# Train and compare the models (uses Customer-Churn.csv by default)
python src/train.py

# Optional: point to another CSV file or output folder
python src/train.py --data path/to/file.csv --output path/to/outputs

# Run the unit tests
python -m pytest tests -v
```

---

## Approach

| Step | Where | What is done |
|---|---|---|
| Load data | `load_data` | Reads the CSV; raises a clear error if the file is missing or empty. |
| Data-quality checks | `data_quality_report` | Row/column counts, missing values (including blank strings), duplicate rows, duplicate customer IDs, churn class balance. |
| Cleaning | `clean_data` | Drops duplicates and `customerID`; converts `TotalCharges` from text to a number. |
| Missing values | `handle_missing_values` | `TotalCharges` is blank for 11 customers with `tenure = 0`; they have not been billed yet, so it is set to 0. Any other missing value is filled with the median (numeric) or mode (categorical). |
| Features / target | `split_features_target` | `X` = 19 feature columns, `y` = `Churn` encoded as 1 (Yes) / 0 (No). |
| Train / test split | `split_train_test` | 80 / 20 split, stratified so both sets keep the 26.5 % churn rate. |
| Preprocessing | `build_preprocessor` | Numeric columns are scaled; categorical columns are one-hot encoded. It runs inside a scikit-learn `Pipeline`, so it is fitted on the training data only (no data leakage). |
| Models | `train.py` | **Logistic Regression** and **Random Forest**, both with `class_weight="balanced"` to handle the class imbalance. |
| Evaluation | `evaluate_model` | Accuracy, Precision, Recall, F1 and ROC-AUC on the held-out test set. |
| Selection | `select_best_model` | Picks the model with the highest **F1 score**. |

### Data-quality findings

- 7,043 rows, 21 columns, no duplicate rows or customer IDs.
- 11 blank values in `TotalCharges`, all for customers with `tenure = 0`.
- The target is imbalanced: 73.5 % "No", 26.5 % "Yes". This is why accuracy alone is not a good metric here.

## Results (test set, 1,409 customers)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 0.7381 | 0.5043 | 0.7834 | 0.6136 | 0.8416 |
| **Random Forest** | **0.7551** | **0.5262** | 0.7781 | **0.6278** | 0.8416 |

### Why these metrics?

- **Recall**: the share of real churners the model catches. Missing a churner means losing a customer, so this matters most to the business.
- **Precision**: the share of flagged customers who really churn. Low precision wastes retention budget (for example, discounts offered to customers who would have stayed anyway).
- **F1**: balances precision and recall in one number. It is used to **select** the model.
- **ROC-AUC**: how well the model ranks risky customers above safe ones, at any threshold.
- **Accuracy** is reported for reference only. A model that always predicts "No churn" would already score 73.5 %.

## Selected Model: Random Forest

**Why it was chosen:** It has the best F1 score (0.628) and also has higher accuracy and precision than Logistic Regression. Its recall is almost the same (0.778 vs 0.783), and both models have the same ROC-AUC (0.84).

**How it works:** A Random Forest trains 300 decision trees, each on a random sample of customers and features, and combines their votes. Several settings limit overfitting: each tree is at most 10 levels deep (`max_depth=10`), and each leaf must hold at least 5 customers (`min_samples_leaf=5`). `class_weight="balanced"` makes a missed churner cost more during training, which is why recall is high (78 % of churners are caught).

**Confusion matrix (test set):**

|  | Predicted: No churn | Predicted: Churn |
|---|---|---|
| **Actual: No churn** | 773 | 262 |
| **Actual: Churn** | 83 | 291 |

**What drives the predictions (top features by importance):**

1. **Contract = Month-to-month**: the strongest signal. Customers without a long-term contract leave most often.
2. **Tenure**: new customers are much more likely to churn than long-standing ones.
3. **TotalCharges / MonthlyCharges**: higher monthly bills increase churn risk.
4. **Contract = Two year**: strongly linked to staying.
5. **No OnlineSecurity / No TechSupport**: customers without these add-on services churn more.
6. **InternetService = Fiber optic**: fiber customers churn more, possibly because of price or service quality.
7. **PaymentMethod = Electronic check**: churn more often than customers on automatic payments.

**Business takeaway:** Focus retention on new, month-to-month, fiber-optic customers without security or support add-ons. Good actions include offering discounted 1- or 2-year contracts, bundling Tech Support or Online Security, and encouraging automatic payment.

## Assumptions and Limitations

- Missing `TotalCharges` is set to 0 only for `tenure = 0` customers, as explained above.
- Hyperparameters were chosen by hand, not tuned with cross-validation. A grid search could improve the results.
- The model uses the default 0.5 decision threshold. Changing the threshold trades precision for recall, depending on the cost of a retention offer.
- Random Forest feature importance shows which features matter, not whether they increase or decrease churn. The direction described above comes from domain knowledge and the data.
