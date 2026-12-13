# End-to-End SVM Classification Project

## 1. Problem Statement

Predict whether a sales order is `Returned` or `Not Returned`.

This binary classification project can help a business identify orders that may
need a review or customer follow-up.

## 2. Dataset Description

The source is `datasets/sales.csv`. It contains 6,008 sales records with
customer, product, region, payment, sales, cost, profit, and return fields.

The target column is `return_status`. Identifier columns are excluded because
they do not provide generalizable predictive information.

## 3. Data-Cleaning Process

The program:

1. Loads the CSV with Pandas.
2. Removes duplicate records.
3. Removes rows with no target label.
4. Converts invalid quantities, prices, discounts, and costs to missing values.
5. Median-imputes missing numerical values.
6. Most-frequent-imputes missing categorical values.

## 4. Exploratory Data Analysis

The program prints:

- Dataset dimensions.
- First five records.
- Target-class counts.
- Numerical descriptive statistics.
- Missing-value counts.

Target counts should be reviewed because the `Returned` class is much smaller
than `Not Returned`.

## 5. Feature Preparation

- Numerical features are median-imputed and standardized.
- Categorical features are most-frequent-imputed and one-hot encoded.
- Identifier columns are removed.
- The data is split 80% for training and 20% for testing.
- Stratification preserves class proportions.
- Class weights handle target imbalance.

## 6. Candidate Models

### Logistic Regression

Used as an interpretable baseline. It provides a linear decision boundary.

### Support Vector Machine

The primary model uses an RBF kernel. The RBF kernel can learn nonlinear
decision boundaries. Feature scaling is required because SVM uses distances.

## 7. Evaluation Metrics

The project reports:

- Accuracy
- Weighted precision
- Weighted recall
- Weighted F1-score
- 5-fold cross-validation F1-score
- Confusion matrix
- Classification report

Weighted F1 is the main comparison metric because the target is imbalanced.

## 8. Model Comparison

The script trains both candidates through a Scikit-learn pipeline and prints a
side-by-side metric table. This ensures preprocessing is fitted only on
training data and avoids data leakage.

## 9. Final Recommendation

The script recommends the model with the highest weighted test F1-score.
Cross-validation results and minority-class recall should also be considered
before final deployment.

## 10. SVM Algorithm Steps

1. Load and clean the CSV.
2. Separate features and target.
3. Remove identifier columns.
4. Encode categorical features.
5. Impute and scale numerical features.
6. Split and stratify the data.
7. Fit the RBF SVM using the training set.
8. Predict test-set labels.
9. Calculate accuracy, precision, recall, F1-score, and the confusion matrix.
10. Compare SVM against Logistic Regression.
11. Recommend the stronger model.
