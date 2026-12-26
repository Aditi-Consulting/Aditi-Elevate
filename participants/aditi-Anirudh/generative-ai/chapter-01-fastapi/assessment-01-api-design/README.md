# Energy Consumption Forecasting using RNN

A time-series forecasting application built using PyTorch and Recurrent Neural Networks (RNN) to predict future household appliance energy consumption based on historical energy readings.

The project includes data preprocessing, model development, training, evaluation, automated testing, and a REST API built using FastAPI.

## 1. Project Overview

- **Project:** Energy Consumption Forecasting
- **Machine Learning Task:** Time-Series Regression
- **Dataset:** Appliances Energy Prediction Dataset
- **Target Variable:** `Appliances`
- **Sampling Interval:** 10 minutes
- **Input Sequence:** Previous 60 readings
- **Prediction Horizon:** Next 10 minutes
- **Deep Learning Framework:** PyTorch
- **API Framework:** FastAPI

The model uses the previous 60 energy consumption readings to predict the next energy consumption value.

This is a univariate time-series forecasting model because it uses only the `Appliances` column.

## 2. Project Structure

```text
api-design/
│
├── artifacts/
│   ├── model.pth
│   └── scaler.pkl
│
├── data/
│   └── energydata_complete.csv
│
├── tests/
│   ├── test_api.py
│   ├── test_evaluation.py
│   ├── test_model.py
│   ├── test_preprocessing.py
│   └── test_training.py
│
├── .gitignore
├── evaluation.py
├── explore.py
├── main.py
├── model.py
├── preprocessing.py
├── requirements.txt
├── train.py
├── training.py
└── visualize.py
```

### File Responsibilities

| File | Responsibility |
|---|---|
| `explore.py` | Explores the dataset |
| `visualize.py` | Visualises energy consumption |
| `preprocessing.py` | Data preprocessing and sequence generation |
| `model.py` | Defines the RNN architecture |
| `training.py` | Contains model training functions |
| `train.py` | Executes the complete training pipeline |
| `evaluation.py` | Evaluates model predictions |
| `main.py` | Implements FastAPI endpoints |
| `tests/` | Contains automated tests |
| `artifacts/` | Stores trained model and scaler |

## 3. Technologies Used

- Python
- PyTorch
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- FastAPI
- Uvicorn
- Pytest

## 4. Dataset Information

The project uses the Appliances Energy Prediction dataset.

Dataset characteristics:

- 19,735 observations.
- 29 columns.
- Measurements recorded every 10 minutes.
- No missing values in the inspected dataset.

The target column is `Appliances`, representing appliance energy consumption in Wh.

Other available features include:

- Temperature measurements.
- Relative humidity.
- Outdoor temperature.
- Atmospheric pressure.
- Windspeed.
- Visibility.
- Dew point.

The current model uses only historical appliance energy consumption.

## 5. Installation and Setup

### Step 1: Create a virtual environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Add the dataset

Place the downloaded dataset inside the `data` directory.

```text
data/energydata_complete.csv
```

## 6. Dataset Exploration and Visualisation

Explore the dataset:

```bash
python explore.py
```

Visualise historical energy consumption:

```bash
python visualize.py
```

The visualisation helps identify consumption fluctuations, sudden spikes, and possible recurring patterns.

## 7. Data Preprocessing

The preprocessing pipeline contains the following operations:

1. Load and sort the dataset chronologically.
2. Extract the `Appliances` column.
3. Split the dataset chronologically.
4. Apply Min-Max normalisation.
5. Generate sliding-window sequences.
6. Convert sequences into PyTorch tensors.

### Dataset splitting

The dataset is divided into:

- 70% Training data.
- 15% Validation data.
- 15% Testing data.

The scaler is fitted only on the training data to prevent data leakage.

### Sliding Window

The model uses a sequence length of 60.

Since each observation represents 10 minutes:

60 observations = 10 hours of historical data.

The model predicts the next 10-minute energy consumption value.

## 8. RNN Model Architecture

The project uses a Simple Recurrent Neural Network implemented using PyTorch.

### Architecture Configuration

| Parameter | Value |
|---|---:|
| Input Size | 1 |
| Hidden Size | 64 |
| Number of RNN Layers | 1 |
| Output Size | 1 |
| Sequence Length | 60 |
| Batch Size | 32 |

### Architecture Flow

```text
Historical Energy Readings
          |
          v
     Input Layer
       (60, 1)
          |
          v
       RNN Layer
     Hidden Size: 64
          |
          v
   Fully Connected Layer
         (64 -> 1)
          |
          v
   Predicted Consumption
```

The RNN processes the historical sequence and maintains a hidden state that carries information from previous time steps.

The final time-step output is passed to a fully connected layer to generate the next prediction.

## 9. Model Training

The training pipeline uses:

| Component | Configuration |
|---|---|
| Optimiser | Adam |
| Loss Function | MSELoss |
| Learning Rate | 0.001 |
| Batch Size | 32 |
| Epochs | 30 |

Run the training pipeline:

```bash
python train.py
```

The training process:

1. Loads the dataset.
2. Preprocesses the observations.
3. Creates training and validation sequences.
4. Initialises the RNN.
5. Trains the model.
6. Monitors training and validation loss.
7. Evaluates the model on the held-out test dataset.
8. Saves the trained model and scaler.

Generated artefacts:

```text
artifacts/
├── model.pth
└── scaler.pkl
```

## 10. Model Evaluation

The model is evaluated using three regression metrics.

### Evaluation Metrics

| Metric | Result |
|---|---:|
| MAE | 29.7297 Wh |
| MSE | 3711.9990 Wh² |
| RMSE | 60.9262 Wh |

### Metric Explanation

**Mean Absolute Error (MAE)**

Measures the average absolute difference between actual and predicted values.

**Mean Squared Error (MSE)**

Measures the average squared difference between actual and predicted values.

**Root Mean Squared Error (RMSE)**

Measures prediction error in the original unit and penalises larger errors more heavily.

### Actual vs Predicted

The evaluation module generates a graph comparing actual energy consumption against the model's predictions.

The model captures many normal consumption patterns but can underestimate sudden consumption spikes.

These results represent the current univariate RNN baseline.

## 11. FastAPI Prediction API

The project provides a REST API using FastAPI.

Start the application:

```bash
uvicorn main:app --reload
```

API base URL:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status |
| GET | `/health` | Checks model and scaler availability |
| POST | `/predict` | Predicts the next energy consumption value |

### Prediction Request

Endpoint:

```text
POST /predict
```

Input:

```json
{
  "history": [
    60, 60, 50, 50
  ]
}
```

The example above is abbreviated. The actual request requires exactly 60 consecutive historical readings in chronological order.

### Example Response

```json
{
  "predicted_consumption": 72.45,
  "unit": "Wh",
  "forecast_horizon": "10 minutes"
}
```

The prediction above is illustrative.

The API applies the saved scaler, passes the input through the trained RNN, and converts the prediction back into the original energy consumption scale.

## 12. Automated Testing

The project uses Pytest for automated testing.

Test coverage includes:

- Dataset loading.
- Target extraction.
- Chronological data splitting.
- Data normalisation.
- Sequence generation.
- RNN output dimensions.
- Model training.
- Model evaluation.
- Prediction generation.
- API endpoint validation.

Run all tests:

```bash
python -m pytest tests/ -v
```

**Current test results:**

```text
20 passed
1 warning
```

All 20 automated tests passed.

## 13. Limitations

- The current model uses only historical appliance energy consumption.
- Sudden energy consumption spikes are difficult to predict accurately.
- The model currently predicts only one future time step.
- The current architecture uses a Simple RNN rather than LSTM or GRU.
- Further hyperparameter tuning and baseline comparisons are required.

## 14. Future Improvements

- Implement multivariate time-series forecasting.
- Experiment with LSTM and GRU architectures.
- Improve prediction accuracy for sudden consumption spikes.
- Compare the model against persistence and other forecasting baselines.
- Add multi-step forecasting.
- Develop a dashboard for monitoring energy consumption.
- Deploy the application to AWS.

## 15. Conclusion

This project demonstrates an end-to-end time-series forecasting workflow using Recurrent Neural Networks.

It covers dataset exploration, preprocessing, sequence generation, neural network development, model training, evaluation, automated testing, and REST API development.

The trained RNN provides a baseline for predicting future household appliance energy consumption using historical observations.

---

**Developed using Python, PyTorch, and FastAPI.**