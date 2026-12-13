# CSV RNN Classification

## 1. Dataset

This assessment uses `datasets/sales.csv`, a dataset with 6,008 sales records.
The target column is `return_status`, with two classes:

- `Returned`
- `Not Returned`

The other columns are used as input features.

## 2. Data Loading

The script reads the CSV with pandas and:

1. Checks that the target column exists.
2. Removes rows with a missing target value.
3. Separates features from the target column.

## 3. Feature Preparation

1. Convert categorical columns into numeric columns using one-hot encoding.
2. Fill missing numeric values with the median of each column.
3. Standardize features with `StandardScaler`.
4. Encode text class labels into integers with `LabelEncoder`.

Scaling prevents large values from dominating small values and keeps RNN
training stable.

## 4. Train-Test Split

The prepared rows are split into:

- 80% training data
- 20% test data

`stratify=target` keeps the class proportions similar in both sets.
`random_state=42` makes the split reproducible.

## 5. Convert Rows into RNN Input

An RNN expects a 3-dimensional input:

`(number of rows, number of features, 1)`

Each row is reshaped so that every scaled feature becomes one recurrent time
step. The value `1` represents one scalar value per step.

## 6. RNN Architecture

The Keras model contains:

1. An input layer with shape `(number of features, 1)`.
2. A `SimpleRNN` layer with 32 recurrent units and a tanh activation.
3. A dropout layer with a 0.2 rate to reduce overfitting.
4. A dense layer with 16 ReLU units.
5. An output layer:
   - One sigmoid unit for binary classification.
   - One softmax unit per class for multiclass classification.

## 7. Loss and Training

The model uses:

- `binary_crossentropy` for two target classes.
- `sparse_categorical_crossentropy` for more than two classes.
- Adam as the optimizer.
- Accuracy as the reported metric.

Training sends shuffled batches through the RNN for the configured number of
epochs. During training, the model updates weights to reduce the loss.

## 8. Evaluation

The trained model is evaluated on the 20% test set without changing its
weights. The script prints test loss and test accuracy. Accuracy is the
percentage of test records classified correctly.

## 9. Run the Algorithm

Install the requirements:

```powershell
python -m pip install -r participants\aditi-Anirudh\deep-learning\chapter-01-deep-learning\assessment-01-csv-classification\requirements.txt
```

Run with the included dataset:

```powershell
python participants\aditi-Anirudh\deep-learning\chapter-01-deep-learning\assessment-01-csv-classification\src\app.py
```

Run with a custom dataset:

```powershell
python participants\aditi-Anirudh\deep-learning\chapter-01-deep-learning\assessment-01-csv-classification\src\app.py --csv path\to\data.csv --target target_column
```

Optional commands:

- `--epochs 30` changes the number of training epochs.
- `--batch-size 64` changes the batch size.
- `--model-output models/rnn.keras` saves the trained model.
