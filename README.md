<div align="center">

# ⚙️ AI4I Predictive Maintenance Dashboard

**Predict machine failures before they happen, from raw sensor data to a technician-ready dashboard.**

![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-337AB7)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

</div>

---

## 📌 Overview

This project covers the full machine learning lifecycle on the **AI4I 2020 Predictive Maintenance dataset**: exploratory analysis, preprocessing, model comparison and tuning, and deployment as a working application.

A trained classifier estimates the **probability of machine failure** from sensor readings such as temperature, rotational speed, torque and tool wear. Predictions are served through a **FastAPI** backend and displayed in a **React** dashboard, where technicians can assess a machine, see its risk level and recommended action, and raise **work orders** that are tracked to completion.

> Built as a group project. See the [Team](#-team) section.

## ✨ Features

**Data science**
- Exploratory data analysis with saved plots and failure-class breakdowns
- Preprocessing and feature engineering, product-type encoding, stratified train/test split
- Baseline model comparison, cross-validation, hyperparameter tuning and final model export

**Application**
- 🔮 **Prediction API:** validated sensor input returns failure probability, risk category and recommended action
- 📊 **Overview dashboard:** dataset failure rates, failure modes, feature importance and model metrics
- 🩺 **Machine Health:** enter sensor readings and get an instant risk assessment
- 🛠️ **Work Orders:** create, assign, set due dates, track status and delete, stored in SQLite
- 🌗 Responsive UI with light and dark themes
- 🧪 Legacy Streamlit interface for quick testing

## 🧰 Tech Stack

| Layer | Technologies |
|---|---|
| Data and ML | pandas, NumPy, scikit-learn, XGBoost, imbalanced-learn, joblib |
| Notebooks | Jupyter, IPykernel |
| Backend | FastAPI, Pydantic, Uvicorn, SQLite |
| Frontend | React, Vite, lucide-react |
| Legacy UI | Streamlit |

## 🗂️ Project Structure

```text
ai4i-predictive-maintenance-dashboard/
├── backend/          # FastAPI service (routes, schemas, SQLite storage)
├── data/
│   ├── raw/          # Original AI4I 2020 dataset
│   └── processed/    # Processed train/test CSVs
├── frontend/         # React + Vite dashboard (and legacy Streamlit app.py)
├── models/           # Trained model and metadata
├── notebooks/        # EDA, preprocessing, modeling, tuning, demo
├── reports/          # Result tables and generated figures
├── src/              # Shared preprocessing and risk logic
├── requirements.txt  # Python dependencies
└── README.md
```

## 🚀 Getting Started

**Prerequisites:** Python 3.13 or newer, and Node.js 22 or newer with npm.

### 1. Clone the repository

```bash
git clone https://github.com/pimashi22/ai4i-predictive-maintenance-dashboard.git
cd ai4i-predictive-maintenance-dashboard
```

### 2. Set up the Python environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Start the backend

From the project root:

```bash
uvicorn backend.main:app --reload
```

API docs are available at http://127.0.0.1:8000/docs

### 4. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

> The trained model is included in `models/`, so the app runs without retraining.

### Optional: legacy Streamlit app

```bash
streamlit run frontend/app.py
```

## 📓 Notebooks

The `notebooks/` folder contains five notebooks covering EDA, preprocessing, modeling, tuning and an end-to-end system demo. Run them in numeric order (`01` to `05`) to reproduce the processed data, figures and model.

To use them in VS Code or Jupyter, register the kernel first:

```bash
python -m ipykernel install --user --name ai4i-project --display-name "AI4I Project (.venv)"
```

## ⚙️ Configuration

Copy `frontend/.env.example` to `frontend/.env.local` to customise the dashboard:

| Variable | Description |
|---|---|
| `VITE_API_URL` | Backend URL |
| `VITE_PLANT_NAME` | Plant name shown in the dashboard |
| `VITE_SITE_LABEL` | Site label shown in the dashboard |
| `VITE_TECHNICIAN_NAME` | Display name for the technician |

The Streamlit app reads the `BACKEND_URL` environment variable.

## ⚠️ Limitations

- Local pilot: work orders are stored in a local SQLite database on the API host
- The technician name shown in the UI is not authenticated
- The dataset is synthetic, so the model should not be treated as production-ready

## 👥 Team

| Name | GitHub | Contribution |
|---|---|---|
| Pimashi | [@pimashi22](https://github.com/pimashi22) | Add your part here |
| Member 2 | [@username](https://github.com/username) | Add their part here |
| Member 3 | [@username](https://github.com/username) | Add their part here |
| Member 4 | [@username](https://github.com/username) | Add their part here |

## 📚 Dataset

[AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset), UCI Machine Learning Repository.

> S. Matzka, "Explainable Artificial Intelligence for Predictive Maintenance Applications," 2020 Third International Conference on Artificial Intelligence for Industries (AI4I), 2020.
