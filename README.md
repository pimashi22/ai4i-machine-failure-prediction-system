# AI4I 2020 Predictive Maintenance

This project trains a machine failure classifier from the AI4I 2020 dataset, demonstrates predictions in Jupyter, and provides an optional FastAPI + Streamlit interface.

## 1. Prepare the project environment (Windows PowerShell)

Install Python 3.14.3, then open a terminal in the project root (the folder containing this README) and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m ipykernel install --user --name ai4i-project --display-name "AI4I Project (.venv)"
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

`requirements.txt` lists and pins the Python packages used by the working project environment, including the direct `pydantic` dependency used by the API. Keeping scikit-learn and NumPy versions aligned matters when loading the saved `final_model.pkl`.

The project kernel is registered as **AI4I Project (.venv)**. In VS Code, install the Python and Jupyter extensions, open this project folder, open a notebook, click **Select Kernel** in the top right, and choose that kernel. In JupyterLab, choose the same kernel from the notebook kernel menu. If it does not appear, restart VS Code/Jupyter after running the `ipykernel install` command.

To confirm the selected kernel, run this in a notebook cell:

```python
import sys
print(sys.executable)
```

The path should point inside this project’s `.venv` folder.

## 2. Check the dataset

The CSV must be at:

```text
data/raw/ai4i2020.csv
```

The project includes the provided dataset at this location. If setting up a fresh copy, download the AI4I 2020 Predictive Maintenance dataset from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset) and save the CSV with that exact filename.

## 3. Run the notebooks in order

Run each notebook from top to bottom using **Restart Kernel and Run All**. Do not skip ahead: later notebooks read files created by earlier notebooks.

| Order | Notebook | Output / purpose |
|---|---|---|
| 1 | `notebooks/01_eda.ipynb` | Explore the data and save figures. |
| 2 | `notebooks/02_preprocessing.ipynb` | Create `data/processed/train.csv` and `test.csv`. |
| 3 | `notebooks/03_model_development.ipynb` | Compare four baseline models and save results. |
| 4 | `notebooks/04_tuning_and_final_model.ipynb` | Tune models and save `models/final_model.pkl` and `models/model_info.json`. This step takes the longest. |
| 5 | `notebooks/05_system_demo.ipynb` | Load the trained model and demonstrate predictions. |

Open notebooks with the project root as the VS Code workspace. The notebooks also handle the common case where the working directory is `notebooks/`.

## 4. Run the React technician dashboard

Complete notebook 04 first. Open two terminals in the project root and activate `.venv` in each.

Terminal 1:

```powershell
uvicorn backend.main:app --reload
```

Terminal 2 (React frontend):

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The dashboard has separate Overview, Machine Health, and Work Orders pages. Technicians can assess a named machine, create an order from the recommendation, assign it, and track it as Open, In progress, or Completed. Work orders persist in `data/work_orders.sqlite3`; fleet charts, sensor comparisons, and model metrics use the included AI4I dataset. The API documentation is at `http://127.0.0.1:8000/docs`.

This is a locally hosted pilot workflow. Its SQLite database is on the API host and is not a shared corporate database. Before company-wide deployment, connect the API to the organization’s approved database and identity provider, configure access roles and backups, and replace the sample dataset with approved machine telemetry. The predictor is decision support; technicians should follow plant safety and maintenance procedures.

Set `VITE_API_URL` before starting Vite if the API is hosted somewhere other than `http://127.0.0.1:8000`.
Copy `frontend/.env.example` to `frontend/.env.local` to set the plant, site, and displayed technician name for a local deployment. The displayed name is not an authenticated account.

The previous Streamlit interface remains available with `streamlit run frontend/app.py` if needed.

## Troubleshooting

- **The project kernel is missing:** activate `.venv`, run `python -m ipykernel install --user --name ai4i-project --display-name "AI4I Project (.venv)"`, then restart VS Code/Jupyter and select **AI4I Project (.venv)**.
- **`ModuleNotFoundError`:** make sure `.venv` is active in the terminal and selected as the notebook kernel, then run `python -m pip install -r requirements.txt` again.
- **Dataset `FileNotFoundError`:** check that `data/raw/ai4i2020.csv` exists and that the notebook is opened from this project folder.
- **Processed CSV or model missing:** run the notebooks in order from 01; notebook 02 creates the processed data and notebook 04 creates the model.
- **API cannot find the model:** run notebook 04 and check for `models/final_model.pkl` before starting Uvicorn.
- **Notebook 05 says the backend is not running:** this is expected if you only want its in-notebook prediction demo. Start Uvicorn in a separate terminal to try its optional API request cell.
- **The dashboard cannot reach the API:** start Uvicorn first and keep that terminal open while Vite is running.

## Project layout

```text
data/raw/                 original CSV
data/processed/           train.csv and test.csv (created by notebook 02)
notebooks/                EDA, preprocessing, modeling, tuning, and demo
src/                      shared preprocessing and risk logic
models/                   trained model and model information (created by notebook 04)
backend/                  FastAPI service
frontend/                 React technician dashboard (Vite) and legacy Streamlit app
reports/figures/          saved plots
```

## Share with teammates

Share the whole project folder, including `data/raw/ai4i2020.csv`. The processed CSVs, model, result tables, and figures are already generated, but a teammate can recreate them by running the notebooks in order. Do not include the `.venv` folder when zipping or copying the project; each teammate should create their own environment using the setup steps above. If the Python or package versions change, rerun notebooks 02–05 to regenerate the processed data and saved model in that environment.
