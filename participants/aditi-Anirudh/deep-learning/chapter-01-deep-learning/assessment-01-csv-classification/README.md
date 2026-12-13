# Assessment 01 - CSV Classification

## Objective

Train a binary or multiclass Recurrent Neural Network (RNN) classifier from a
CSV dataset.

The included `datasets/sales.csv` dataset has 6,008 sales records and uses
`return_status` as the target (`Returned` or `Not Returned`).

## Setup

From the repository root:

```powershell
python -m pip install -r participants\aditi-Anirudh\deep-learning\chapter-01-deep-learning\assessment-01-csv-classification\requirements.txt
```

## Run

```powershell
python participants\aditi-Anirudh\deep-learning\chapter-01-deep-learning\assessment-01-csv-classification\src\app.py --csv path\to\data.csv --target target_column
```

To use the included sales dataset and its default target:

```powershell
python participants\aditi-Anirudh\deep-learning\chapter-01-deep-learning\assessment-01-csv-classification\src\app.py
```

Optional arguments:

- `--epochs`: number of training epochs (default: 20).
- `--batch-size`: training batch size (default: 32).
- `--model-output`: optional path for saving the trained Keras model.

The script drops the target column, converts categorical features into numeric
columns, scales the features, encodes class labels, reshapes each row into an
RNN sequence, trains a SimpleRNN model, and reports test-set accuracy.

See [classification.md](classification.md) for the full classification process
and RNN steps.

