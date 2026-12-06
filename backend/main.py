"""
Stage 9 - Backend (FastAPI)

Run from the project root folder:
    uvicorn backend.main:app --reload
Interactive test page: http://127.0.0.1:8000/docs
"""

import sys
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))

import joblib
import json
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import MachineInput, PredictionResponse, WorkOrderCreate, WorkOrderUpdate
from backend.storage import initialize, serialize, session
from src.preprocessing import prepare_single_input
from src.risk import risk_from_probability

MODEL_PATH = ROOT / "models" / "final_model.pkl"
DATA_PATH = ROOT / "data" / "raw" / "ai4i2020.csv"
MODEL_INFO_PATH = ROOT / "models" / "model_info.json"
DATABASE_PATH = ROOT / "data" / "work_orders.sqlite3"
state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize(DATABASE_PATH)
    # The model is loaded ONCE at start-up, not on every request
    if not MODEL_PATH.exists():
        raise RuntimeError(
            f"{MODEL_PATH} not found. Run notebooks/04_tuning_and_final_model.ipynb first."
        )
    model = joblib.load(MODEL_PATH)
    # Keep single-row API inference portable in restricted Windows environments
    # where a RandomForest's default parallel worker pool may not be available.
    if "n_jobs" in model.get_params(deep=False):
        model.set_params(n_jobs=1)
    state["model"] = model
    yield
    state.clear()


app = FastAPI(title="AI4I 2020 Predictive Maintenance API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {"status": "AI4I 2020 Predictive Maintenance API is running"}


@app.get("/dashboard")
def dashboard():
    """Aggregated dataset and model context used by the technician dashboard."""
    if not DATA_PATH.exists() or not MODEL_INFO_PATH.exists():
        raise HTTPException(status_code=503, detail="Dashboard data is unavailable")
    frame = pd.read_csv(DATA_PATH)
    failure = frame["Machine failure"] == 1
    by_type = frame.groupby("Type")["Machine failure"].agg(["count", "sum"]).reset_index()
    features = [
        ("Air temperature [K]", "Air temperature"),
        ("Process temperature [K]", "Process temperature"),
        ("Rotational speed [rpm]", "Rotational speed"),
        ("Torque [Nm]", "Torque"),
        ("Tool wear [min]", "Tool wear"),
    ]
    sensors = [
        {"name": label, "healthy": round(float(frame.loc[~failure, column].mean()), 1),
         "failed": round(float(frame.loc[failure, column].mean()), 1)}
        for column, label in features
    ]
    modes = [("TWF", "Tool wear"), ("HDF", "Heat dissipation"), ("PWF", "Power"),
             ("OSF", "Overstrain"), ("RNF", "Random")]
    failure_modes = [{"code": c, "name": n, "count": int(frame[c].sum())} for c, n in modes if c in frame]
    importances = getattr(state.get("model"), "feature_importances_", None)
    feature_importance = sorted(
        [{"feature": f, "importance": round(float(v), 4)}
         for f, v in zip(json.loads(MODEL_INFO_PATH.read_text(encoding="utf-8"))["feature_columns"], importances)],
        key=lambda x: -x["importance"]) if importances is not None else []
    return {
        "failure_modes": failure_modes, "feature_importance": feature_importance,
        "total_machines": int(len(frame)), "failures": int(failure.sum()),
        "failure_rate": round(float(failure.mean() * 100), 2),
        "by_type": [{"type": row["Type"], "machines": int(row["count"]), "failures": int(row["sum"]),
                     "rate": round(float(row["sum"] / row["count"] * 100), 2)} for _, row in by_type.iterrows()],
        "sensors": sensors,
        "model": json.loads(MODEL_INFO_PATH.read_text(encoding="utf-8")),
    }


@app.get("/work-orders")
def list_work_orders(status: str | None = None):
    """List persisted technician work orders, optionally filtered by status."""
    with session(DATABASE_PATH) as db:
        if status:
            if status not in {"Open", "In progress", "Completed"}:
                raise HTTPException(status_code=400, detail="Unknown work order status")
            rows = db.execute(
                "SELECT * FROM work_orders WHERE status = ? ORDER BY created_at DESC, id DESC", (status,)
            ).fetchall()
        else:
            rows = db.execute("SELECT * FROM work_orders ORDER BY created_at DESC, id DESC").fetchall()
    return [serialize(row) for row in rows]


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": "model" in state}


@app.get("/work-orders/summary")
def work_order_summary():
    """Counts used by the dashboard header and work-order board."""
    with session(DATABASE_PATH) as db:
        by_status = {r["status"]: r["n"] for r in db.execute("SELECT status, COUNT(*) n FROM work_orders GROUP BY status")}
        by_risk = {r["risk_level"]: r["n"] for r in db.execute(
            "SELECT risk_level, COUNT(*) n FROM work_orders WHERE status != 'Completed' GROUP BY risk_level")}
    return {"total": sum(by_status.values()),
            "by_status": {k: by_status.get(k, 0) for k in ("Open", "In progress", "Completed")},
            "active_by_risk": {k: by_risk.get(k, 0) for k in ("High", "Medium", "Low")}}


@app.delete("/work-orders/{order_id}", status_code=204)
def delete_work_order(order_id: int):
    with session(DATABASE_PATH) as db:
        if db.execute("DELETE FROM work_orders WHERE id = ?", (order_id,)).rowcount == 0:
            raise HTTPException(status_code=404, detail="Work order not found")


@app.post("/work-orders", status_code=201)
def create_work_order(order: WorkOrderCreate):
    values = order.model_dump()
    with session(DATABASE_PATH) as db:
        cursor = db.execute(
            """INSERT INTO work_orders
               (machine_id, risk_level, failure_probability, recommended_action, assigned_to, due_date, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (values["machine_id"].strip(), values["risk_level"], values["failure_probability"],
             values["recommended_action"].strip(), values["assigned_to"], values["due_date"],
             datetime.now(timezone.utc).isoformat()),
        )
        row = db.execute("SELECT * FROM work_orders WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return serialize(row)


@app.patch("/work-orders/{order_id}")
def update_work_order(order_id: int, update: WorkOrderUpdate):
    changes = update.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No work order fields were provided")
    assignments = ", ".join(f"{field} = ?" for field in changes)
    with session(DATABASE_PATH) as db:
        cursor = db.execute(
            f"UPDATE work_orders SET {assignments} WHERE id = ?",
            (*changes.values(), order_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Work order not found")
        row = db.execute("SELECT * FROM work_orders WHERE id = ?", (order_id,)).fetchone()
    return serialize(row)


@app.post("/predict", response_model=PredictionResponse)
def predict(data: MachineInput):
    model = state.get("model")
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Same preprocessing as training (engineer features, encode Type, order columns)
        X = prepare_single_input(data.model_dump())
        probability = float(model.predict_proba(X)[0][1])
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction failed: {e}")

    risk_level, action = risk_from_probability(probability)
    return PredictionResponse(
        failure_probability=round(probability, 3),
        risk_level=risk_level,
        recommended_action=action,
    )
