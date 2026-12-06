"""
Shared preprocessing logic for a SINGLE prediction request (used by the backend).

It repeats exactly the steps done in notebooks/02_preprocessing.ipynb:
    1. engineer temp_diff and power
    2. one-hot encode Type (Type_L, Type_M)
    3. rename columns (no brackets, because XGBoost rejects them)
    4. keep only the approved feature columns, in the same order as training

Keeping this in one module means a live prediction goes through the same
transformations the model was trained on (no train/serve mismatch).
"""

import numpy as np
import pandas as pd

# Columns that must NEVER be model inputs
IDENTIFIER_COLUMNS = ["UDI", "Product ID"]
LEAKAGE_COLUMNS = ["TWF", "HDF", "PWF", "OSF", "RNF"]

RENAME_MAP = {
    "Air temperature [K]": "air_temp_K",
    "Process temperature [K]": "process_temp_K",
    "Rotational speed [rpm]": "rotational_speed_rpm",
    "Torque [Nm]": "torque_Nm",
    "Tool wear [min]": "tool_wear_min",
}

# Final feature list and order (must match the notebooks exactly)
FEATURE_COLUMNS = [
    "air_temp_K", "process_temp_K", "rotational_speed_rpm", "torque_Nm",
    "tool_wear_min", "temp_diff", "power", "Type_L", "Type_M",
]


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["temp_diff"] = df["Process temperature [K]"] - df["Air temperature [K]"]
    # rpm -> rad/s (x 2*pi/60); Torque (Nm) x rad/s = Power (Watts)
    df["power"] = df["Torque [Nm]"] * df["Rotational speed [rpm]"] * (2 * np.pi / 60)
    return df


def encode_type(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = pd.get_dummies(df, columns=["Type"], prefix="Type")
    for col in ["Type_L", "Type_M"]:
        if col not in df.columns:      # e.g. a single row of type H has no L/M column
            df[col] = 0
    df[["Type_L", "Type_M"]] = df[["Type_L", "Type_M"]].astype(int)
    return df


def build_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=RENAME_MAP)
    return df[FEATURE_COLUMNS]


def prepare_single_input(record: dict) -> pd.DataFrame:
    """
    Turn one prediction request into a one-row feature table.

    record keys: type ('L'|'M'|'H'), air_temp, process_temp,
                 rotational_speed, torque, tool_wear
    """
    df = pd.DataFrame([{
        "Type": record["type"],
        "Air temperature [K]": record["air_temp"],
        "Process temperature [K]": record["process_temp"],
        "Rotational speed [rpm]": record["rotational_speed"],
        "Torque [Nm]": record["torque"],
        "Tool wear [min]": record["tool_wear"],
    }])
    df = engineer_features(df)
    df = encode_type(df)
    return build_feature_matrix(df)
