"""Offline training pipeline for SPK Skrining Risiko Jatuh Lansia DM.

Generates:
- model/rf_model.joblib
- model/model_config.json
- data/spk.db
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split

ROOT_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT_DIR / "data" / "DATA_KUANTITATIF_ACAK_10fitur.csv"
if not CSV_PATH.exists():
    CSV_PATH = ROOT_DIR / "DATA_KUANTITATIF_ACAK_10fitur.csv"

MODEL_DIR = ROOT_DIR / "model"
DB_PATH = ROOT_DIR / "data" / "spk.db"

CRITERIA_META: list[dict[str, Any]] = [
    {
        "code": "C1",
        "name": "Age",
        "label": "Usia",
        "type": "Cost",
        "unit": "tahun",
        "step": "1",
        "valid_min": 60.0,
        "valid_max": 82.0,
        "description": "Usia responden lansia (rentang dataset: 60–82 tahun; rata-rata 65,9; SD 3,7).",
    },
    {
        "code": "C2",
        "name": "FES_I",
        "label": "Skor FES-I (Ketakutan Jatuh)",
        "type": "Cost",
        "unit": "skor",
        "step": "1",
        "valid_min": 7.0,
        "valid_max": 24.0,
        "description": "Falls Efficacy Scale-International (rentang dataset: 7–24; rata-rata 12,4).",
    },
    {
        "code": "C3",
        "name": "Duration_DM",
        "label": "Lama Menderita DM",
        "type": "Cost",
        "unit": "tahun",
        "step": "0.1",
        "valid_min": 5.0,
        "valid_max": 20.0,
        "description": "Durasi menderita diabetes melitus (rentang dataset: 5–20 tahun; rata-rata 8,8).",
    },
    {
        "code": "C4",
        "name": "HBA1C",
        "label": "Kadar HbA1c",
        "type": "Cost",
        "unit": "%",
        "step": "0.01",
        "valid_min": 4.2,
        "valid_max": 12.7,
        "description": "Kontrol gula darah HbA1c (rentang dataset: 4,2–12,7%; rata-rata 7,97%).",
    },
    {
        "code": "C5",
        "name": "Numb_falling",
        "label": "Frekuensi Riwayat Jatuh",
        "type": "Cost",
        "unit": "kali",
        "step": "1",
        "valid_min": 0.0,
        "valid_max": 3.0,
        "description": "Jumlah kejadian jatuh (rentang dataset: 0–3 kali; rata-rata 1,16).",
    },
    {
        "code": "C6",
        "name": "pain_NRS",
        "label": "Tingkat Nyeri (NRS)",
        "type": "Cost",
        "unit": "skor",
        "step": "1",
        "valid_min": 4.0,
        "valid_max": 8.0,
        "description": "Numeric Rating Scale tingkat nyeri (rentang dataset: 4–8; rata-rata 5,7).",
    },
    {
        "code": "C7",
        "name": "DPN_level",
        "label": "Tingkat Neuropati (DPN)",
        "type": "Cost",
        "unit": "skor",
        "step": "0.5",
        "valid_min": 0.0,
        "valid_max": 4.5,
        "description": "Tingkat neuropati perifer diabetik (rentang dataset: 0–4,5; rata-rata 1,8).",
    },
    {
        "code": "C8",
        "name": "Muscle_strength",
        "label": "Kekuatan Otot",
        "type": "Benefit",
        "unit": "skor",
        "step": "0.01",
        "valid_min": 10.1,
        "valid_max": 26.0,
        "description": "Skor kekuatan otot (rentang dataset: 10,1–26,0; rata-rata 15,6).",
    },
    {
        "code": "C9",
        "name": "TUG",
        "label": "Timed Up and Go (TUG)",
        "type": "Cost",
        "unit": "detik",
        "step": "0.01",
        "valid_min": 8.76,
        "valid_max": 24.64,
        "description": "Waktu tes Timed Up and Go (rentang dataset: 8,76–24,64 detik; rata-rata 14,4).",
    },
    {
        "code": "C10",
        "name": "CTSIB_TOT",
        "label": "Skor Keseimbangan (CTSIB)",
        "type": "Benefit",
        "unit": "skor",
        "step": "0.01",
        "valid_min": 51.6,
        "valid_max": 116.62,
        "description": "Skor total tes keseimbangan sensorik (rentang dataset: 51,6–116,62; rata-rata 86,1).",
    },
]

FEATURE_NAMES = [c["name"] for c in CRITERIA_META]
COST_NAMES = [c["name"] for c in CRITERIA_META if c["type"] == "Cost"]
BENEFIT_NAMES = [c["name"] for c in CRITERIA_META if c["type"] == "Benefit"]

THETA_WP_RF = 0.4126
THETA_WP_EQUAL = 0.4016
RF_THRESHOLD = 0.50


def scale_features(
    df: pd.DataFrame, x_min: pd.Series, x_max: pd.Series
) -> pd.DataFrame:
    """Scale features to [1, 5] using training min/max with clipping."""
    scaled = 1.0 + 4.0 * (df - x_min) / (x_max - x_min)
    return scaled.clip(1.0, 5.0)


def compute_wp_scores(
    scaled_df: pd.DataFrame, weights: np.ndarray, signs: np.ndarray, s_max: float
) -> tuple[np.ndarray, np.ndarray]:
    """Compute WP vector S and normalized score V."""
    exponents = signs * weights
    s_scores = np.prod(np.power(scaled_df.values, exponents), axis=1)
    v_scores = s_scores / s_max
    return s_scores, v_scores


def evaluate_predictions(
    y_true: np.ndarray, y_pred: np.ndarray, rank_score: np.ndarray | None = None
) -> dict[str, Any]:
    """Return confusion matrix and percentage metrics matching Tabel 4."""
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    metrics: dict[str, Any] = {
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "accuracy": round(float(accuracy_score(y_true, y_pred) * 100.0), 2),
        "recall": round(float(recall_score(y_true, y_pred) * 100.0), 2),
        "precision": round(float(precision_score(y_true, y_pred) * 100.0), 2),
        "f1_score": round(float(f1_score(y_true, y_pred) * 100.0), 2),
    }
    if rank_score is not None:
        metrics["auc"] = round(float(roc_auc_score(y_true, rank_score)), 3)
    return metrics


def build_sqlite_db(
    df_all: pd.DataFrame,
    z_labels: np.ndarray,
    s_scores: np.ndarray,
    v_scores: np.ndarray,
    p_rf_all: np.ndarray,
) -> None:
    """Persist all 412 records and precomputed scores into data/spk.db."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    # Rank 1 = smallest V
    order = np.argsort(v_scores, kind="mergesort")
    ranks = np.empty(len(v_scores), dtype=int)
    ranks[order] = np.arange(1, len(v_scores) + 1)

    records = []
    for idx in range(len(df_all)):
        row = df_all.iloc[idx]
        v_val = float(v_scores[idx])
        p_val = float(p_rf_all[idx])
        wp_cat = "Risiko Tinggi" if v_val < THETA_WP_RF else "Risiko Rendah"
        rf_cat = "Risiko Tinggi" if p_val >= RF_THRESHOLD else "Risiko Rendah"
        final_cat = (
            "Risiko Tinggi"
            if (v_val < THETA_WP_RF or p_val >= RF_THRESHOLD)
            else "Risiko Rendah"
        )
        records.append(
            (
                idx + 1,
                int(row["Age"]),
                int(row["FES_I"]),
                float(row["Duration_DM"]),
                float(row["HBA1C"]),
                int(row["Numb_falling"]),
                int(row["pain_NRS"]),
                float(row["DPN_level"]),
                float(row["Muscle_strength"]),
                float(row["TUG"]),
                float(row["CTSIB_TOT"]),
                int(z_labels[idx]),
                float(s_scores[idx]),
                v_val,
                p_val,
                wp_cat,
                rf_cat,
                final_cat,
                int(ranks[idx]),
            )
        )

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE elderly (
                id INTEGER PRIMARY KEY,
                Age INTEGER NOT NULL,
                FES_I INTEGER NOT NULL,
                Duration_DM REAL NOT NULL,
                HBA1C REAL NOT NULL,
                Numb_falling INTEGER NOT NULL,
                pain_NRS INTEGER NOT NULL,
                DPN_level REAL NOT NULL,
                Muscle_strength REAL NOT NULL,
                TUG REAL NOT NULL,
                CTSIB_TOT REAL NOT NULL,
                z_label INTEGER NOT NULL,
                s_score REAL NOT NULL,
                v_score REAL NOT NULL,
                p_rf REAL NOT NULL,
                wp_category TEXT NOT NULL,
                rf_category TEXT NOT NULL,
                final_category TEXT NOT NULL,
                rank_wp INTEGER NOT NULL
            )
            """
        )
        conn.executemany(
            """
            INSERT INTO elderly (
                id, Age, FES_I, Duration_DM, HBA1C, Numb_falling,
                pain_NRS, DPN_level, Muscle_strength, TUG, CTSIB_TOT,
                z_label, s_score, v_score, p_rf,
                wp_category, rf_category, final_category, rank_wp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            records,
        )
        conn.commit()
    finally:
        conn.close()


def train_and_export() -> dict[str, Any]:
    """Run full training, evaluation, and export artifacts."""
    df = pd.read_csv(CSV_PATH)
    assert len(df) == 412, f"Expected 412 records, found {len(df)}"
    assert list(df.columns) == FEATURE_NAMES, "CSV columns mismatch"

    # Synthetic composite z-score label: worst 20% (83 records) = Risiko Tinggi (1)
    z_df = (df - df.mean()) / df.std(ddof=0)
    for col in BENEFIT_NAMES:
        z_df[col] = -z_df[col]
    composite_z = z_df.mean(axis=1).values
    cutoff = np.sort(composite_z)[-83]
    y = (composite_z >= cutoff).astype(int)

    # Stratified 80:20 split
    X_train, X_test, y_train, y_test = train_test_split(
        df, y, test_size=0.2, stratify=y, random_state=42
    )

    # Lock scaling parameters from training split only
    x_min_train = X_train.min()
    x_max_train = X_train.max()

    Xs_train = scale_features(X_train, x_min_train, x_max_train)
    Xs_test = scale_features(X_test, x_min_train, x_max_train)
    Xs_all = scale_features(df, x_min_train, x_max_train)

    # Random Forest with article hyperparameters
    rf = RandomForestClassifier(
        n_estimators=50,
        max_depth=None,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_f1 = float(cross_val_score(rf, Xs_train, y_train, cv=cv, scoring="f1").mean())

    rf.fit(Xs_train, y_train)
    raw_imp = rf.feature_importances_
    weights = raw_imp / raw_imp.sum()

    signs = np.array([1.0 if name in BENEFIT_NAMES else -1.0 for name in FEATURE_NAMES])
    benefit_weight_sum = float(
        sum(weights[FEATURE_NAMES.index(name)] for name in BENEFIT_NAMES)
    )
    s_max = float(5.0 ** benefit_weight_sum)

    # Equal weights baseline
    weights_equal = np.full(len(FEATURE_NAMES), 1.0 / len(FEATURE_NAMES))
    s_max_equal = float(5.0 ** (len(BENEFIT_NAMES) / len(FEATURE_NAMES)))

    # Evaluate on 83 test samples
    _, v_test_rf = compute_wp_scores(Xs_test, weights, signs, s_max)
    p_test_rf = rf.predict_proba(Xs_test)[:, 1]
    _, v_test_eq = compute_wp_scores(Xs_test, weights_equal, signs, s_max_equal)

    pred_wp_rf = (v_test_rf < THETA_WP_RF).astype(int)
    pred_rf = (p_test_rf >= RF_THRESHOLD).astype(int)
    pred_wp_eq = (v_test_eq < THETA_WP_EQUAL).astype(int)
    pred_combined = np.logical_or(pred_wp_rf == 1, pred_rf == 1).astype(int)

    # Score all 412 samples
    s_all, v_all = compute_wp_scores(Xs_all, weights, signs, s_max)
    p_all = rf.predict_proba(Xs_all)[:, 1]

    # Build criteria metadata list with stats and weights
    criteria_config = []
    for idx, meta in enumerate(CRITERIA_META):
        name = meta["name"]
        col_series = df[name]
        criteria_config.append(
            {
                **meta,
                "weight": float(weights[idx]),
                "weight_rounded": round(float(weights[idx]), 4),
                "weight_equal": round(float(weights_equal[idx]), 4),
                "scale_min": float(x_min_train[name]),
                "scale_max": float(x_max_train[name]),
                "dataset_min": float(col_series.min()),
                "dataset_median": float(col_series.median()),
                "dataset_max": float(col_series.max()),
                "dataset_mean": round(float(col_series.mean()), 2),
                "dataset_std": round(float(col_series.std(ddof=1)), 2),
            }
        )

    # Preset profiles (Data ke-301, Data ke-397, Median)
    row_301 = {k: float(df.iloc[300][k]) for k in FEATURE_NAMES}
    row_397 = {k: float(df.iloc[396][k]) for k in FEATURE_NAMES}
    row_median = {k: float(df[k].median()) for k in FEATURE_NAMES}

    config = {
        "article": {
            "title": "Sistem Pendukung Keputusan Skrining Risiko Jatuh pada Lansia dengan Diabetes Melitus Menggunakan Metode Weighted Product dan Random Forest",
            "authors": ["Maulina Putri Andinha", "Masyrafiyah", "Nurul Fadhyah"],
            "affiliation": "Teknik Komputer, Universitas Negeri Makassar, Makassar, Indonesia",
        },
        "dataset": {
            "total_records": int(len(df)),
            "train_records": int(len(X_train)),
            "test_records": int(len(X_test)),
            "train_high_risk": int(y_train.sum()),
            "test_high_risk": int(y_test.sum()),
            "test_low_risk": int((y_test == 0).sum()),
            "high_risk_z_count": int(y.sum()),
            "high_risk_wp_count": int((v_all < THETA_WP_RF).sum()),
            "v_min": round(float(v_all.min()), 4),
            "v_max": round(float(v_all.max()), 4),
            "v_mean_high_z": round(float(v_all[y == 1].mean()), 4),
            "v_mean_low_z": round(float(v_all[y == 0].mean()), 4),
        },
        "model_params": {
            "algorithm": "RandomForestClassifier",
            "n_estimators": 50,
            "max_depth": None,
            "min_samples_leaf": 3,
            "class_weight": "balanced",
            "random_state": 42,
            "cv_folds": 5,
            "cv_f1_mean": round(cv_f1, 3),
            "theta_wp_rf": THETA_WP_RF,
            "theta_wp_equal": THETA_WP_EQUAL,
            "rf_threshold": RF_THRESHOLD,
            "s_max": float(s_max),
            "s_max_rounded": round(s_max, 4),
        },
        "criteria": criteria_config,
        "evaluation": [
            {
                "id": "wp_rf",
                "name": "WP + Bobot Random Forest",
                "theta": THETA_WP_RF,
                **evaluate_predictions(y_test, pred_wp_rf, rank_score=-v_test_rf),
            },
            {
                "id": "rf",
                "name": "Random Forest",
                "theta": RF_THRESHOLD,
                **evaluate_predictions(y_test, pred_rf, rank_score=p_test_rf),
            },
            {
                "id": "wp_equal",
                "name": "WP Bobot Sama Rata",
                "theta": THETA_WP_EQUAL,
                **evaluate_predictions(y_test, pred_wp_eq, rank_score=-v_test_eq),
            },
            {
                "id": "combined_or",
                "name": "Gabungan OR (WP + RF)",
                "theta": f"V < {THETA_WP_RF} atau P_RF >= {RF_THRESHOLD}",
                **evaluate_predictions(y_test, pred_combined),
            },
        ],
        "presets": {
            "data_301": {
                "label": "Data ke-301 (Risiko Tinggi)",
                "values": row_301,
            },
            "data_397": {
                "label": "Data ke-397 (Risiko Rendah)",
                "values": row_397,
            },
            "median": {
                "label": "Nilai Median (Tipikal)",
                "values": row_median,
            },
        },
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(rf, MODEL_DIR / "rf_model.joblib")
    with open(MODEL_DIR / "model_config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    build_sqlite_db(df, y, s_all, v_all, p_all)
    return config


if __name__ == "__main__":
    cfg = train_and_export()
    print("Training complete.")
    print("S_max:", cfg["model_params"]["s_max_rounded"])
    print("CV F1:", cfg["model_params"]["cv_f1_mean"])
    for ev in cfg["evaluation"]:
        print(ev["name"], ev)
