# Titanic Survival Classification

A Jupyter Notebook project that loads the Titanic dataset from a CSV file, cleans and preprocesses tabular features using Pandas, trains a `RandomForestClassifier` to predict passenger survival, evaluates model performance, and visualizes key insights.

## What It Does

* **Data Loading:** Reads `Titanic-Dataset.csv` into a Pandas `DataFrame` (`pd.read_csv()`).
* **Data Cleaning & Preprocessing:** Drops duplicate rows and non-informative identifier/text columns (`PassengerId`, `Name`, `Ticket`, `Cabin`), imputes missing values (`Age` and `Fare` with median; `Embarked` with mode), and encodes categorical columns (`Sex`, `Embarked`) using `pd.get_dummies()`.
* **Train/Test Split:** Separates features (`X`) and target (`Survived`), then splits the data 80/20 using `train_test_split()` with stratification.
* **Model Training:** Trains a `RandomForestClassifier` (`n_estimators=100`, `random_state=42`) on the training set.
* **Evaluation:** Computes test set accuracy, a classification report (precision, recall, F1-score), and a confusion matrix.
* **Visualization:** Generates two side-by-side charts using `matplotlib` and `seaborn`—a **Confusion Matrix Heatmap** and a **Feature Importance Bar Chart**.

## Project Structure

```text
Coding_Question/
├── src/
│   ├── main.ipynb               # Jupyter Notebook containing the classification pipeline
│   └── Titanic-Dataset.csv      # Dataset containing Titanic passenger records
└── README.md                    # Project documentation
```

## Prerequisites

* Python 3.10 or higher
* `pandas`, `scikit-learn`, `matplotlib`, `seaborn`, and `ipykernel` installed:

```bash
pip install pandas scikit-learn matplotlib seaborn ipykernel
```

## How to Execute

1. Open `src/main.ipynb` in VS Code (or Jupyter Notebook).
2. Click **Select Kernel** in the top-right corner and choose your Python environment.
3. Ensure `Titanic-Dataset.csv` is located in the same `src/` folder as `main.ipynb`.
4. Click **Run All** at the top of the notebook to execute all cells sequentially.

## Example Output

**Model Evaluation:**
* Prints overall **Accuracy**, a **Classification Report** for `Did Not Survive` (`0`) vs. `Survived` (`1`), and the **Confusion Matrix**.

**Visualizations:**
* **Confusion Matrix Heatmap:** Highlights true positives, true negatives, false positives, and false negatives on the test split.
* **Feature Importance Bar Chart:** Ranks input features (`Sex_male`, `Fare`, `Age`, `Pclass`, etc.) by their contribution to the Random Forest predictions.

## Assumptions and Limitations

### Key Assumptions
* **Input Schema:** `Titanic-Dataset.csv` is a valid CSV containing the expected columns (`Survived`, `Pclass`, `Sex`, `Age`, `SibSp`, `Parch`, `Fare`, `Embarked`, `PassengerId`, `Name`, `Ticket`, `Cabin`).
* **Imputation Strategy:** Missing numerical values (`Age`, `Fare`) are reasonably represented by the dataset median, and missing `Embarked` entries by the mode.