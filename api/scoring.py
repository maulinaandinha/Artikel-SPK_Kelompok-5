"""Scoring engine for Min-Max [1, 5] scaling, Weighted Product, and Random Forest."""

from __future__ import annotations

import json
import math
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "model" / "rf_model.joblib"
CONFIG_PATH = ROOT_DIR / "model" / "model_config.json"
DB_PATH = ROOT_DIR / "data" / "spk.db"


class ScoringEngine:
    """Singleton-friendly scoring engine aligned with training/train.py."""

    def __init__(
        self,
        model_path: Path = MODEL_PATH,
        config_path: Path = CONFIG_PATH,
        db_path: Path = DB_PATH,
    ) -> None:
        self.model_path = model_path
        self.config_path = config_path
        self.db_path = db_path

        with open(self.config_path, "r", encoding="utf-8") as f:
            self.config: dict[str, Any] = json.load(f)

        self.rf_model = joblib.load(self.model_path)
        self.criteria: list[dict[str, Any]] = self.config["criteria"]
        self.feature_names: list[str] = [c["name"] for c in self.criteria]
        self.model_params: dict[str, Any] = self.config["model_params"]
        self.theta: float = float(self.model_params["theta_wp_rf"])
        self.rf_threshold: float = float(self.model_params["rf_threshold"])
        self.s_max: float = float(self.model_params["s_max"])

        self.stored_v_scores: list[float] = self._load_stored_v_scores()

    def _load_stored_v_scores(self) -> list[float]:
        conn = sqlite3.connect(self.db_path)
        try:
            rows = conn.execute(
                "SELECT v_score FROM elderly ORDER BY v_score ASC"
            ).fetchall()
            return [float(r[0]) for r in rows]
        finally:
            conn.close()

    def screen(self, values: dict[str, float]) -> dict[str, Any]:
        """Compute scaled values, WP S and V, RF probability, rank, and top 3 risk factors."""
        scaled_dict: dict[str, float] = {}
        breakdown: list[dict[str, Any]] = []
        s_score = 1.0
        total_penalty = 0.0

        for crit in self.criteria:
            name = crit["name"]
            raw = float(values[name])
            x_min = float(crit["scale_min"])
            x_max = float(crit["scale_max"])
            scaled = 1.0 + 4.0 * (raw - x_min) / (x_max - x_min)
            scaled = max(1.0, min(5.0, scaled))
            scaled_dict[name] = scaled

            weight = float(crit["weight"])
            is_benefit = crit["type"] == "Benefit"
            sign = 1.0 if is_benefit else -1.0
            exponent = sign * weight
            wp_factor = scaled ** exponent
            s_score *= wp_factor

            # Risk penalty in log-space relative to ideal state (1 for Cost, 5 for Benefit)
            penalty = (
                weight * math.log(5.0 / scaled)
                if is_benefit
                else weight * math.log(scaled)
            )
            total_penalty += penalty

            breakdown.append(
                {
                    "code": crit["code"],
                    "name": name,
                    "label": crit["label"],
                    "type": crit["type"],
                    "unit": crit["unit"],
                    "raw_value": raw,
                    "scale_min": x_min,
                    "scale_max": x_max,
                    "scaled_value": round(scaled, 4),
                    "weight": round(weight, 4),
                    "exponent": round(exponent, 4),
                    "wp_factor": round(wp_factor, 4),
                    "risk_penalty": round(penalty, 5),
                }
            )

        v_score = s_score / self.s_max

        # Random Forest inference expects DataFrame with exact column names in [1, 5] scale
        scaled_df = pd.DataFrame(
            [[scaled_dict[name] for name in self.feature_names]],
            columns=self.feature_names,
        )
        p_rf = float(self.rf_model.predict_proba(scaled_df)[0, 1])
        p_rf_pct = round(p_rf * 100.0, 1)

        wp_high = v_score < self.theta
        rf_high = p_rf >= self.rf_threshold
        wp_category = "Risiko Tinggi" if wp_high else "Risiko Rendah"
        rf_category = "Risiko Tinggi" if rf_high else "Risiko Rendah"
        final_category = (
            "Risiko Tinggi" if (wp_high or rf_high) else "Risiko Rendah"
        )

        method_conflict = wp_high != rf_high
        conflict_note = (
            "Kategori akhir ditetapkan Risiko Tinggi karena salah satu metode mendeteksi "
            "risiko tinggi (aturan pencegahan false negative)."
            if method_conflict
            else None
        )

        # Rank compared against the 412 dataset rows (1 = lowest V / highest risk)
        rank = 1 + sum(1 for v in self.stored_v_scores if v < v_score)
        total_compared = len(self.stored_v_scores) + 1

        # Top 3 criteria degrading V score
        sorted_by_penalty = sorted(
            breakdown, key=lambda item: item["risk_penalty"], reverse=True
        )
        top_factors: list[dict[str, Any]] = []
        for item in sorted_by_penalty[:3]:
            share_pct = (
                (item["risk_penalty"] / total_penalty * 100.0)
                if total_penalty > 0
                else 0.0
            )
            direction_note = (
                f"Skor skala {item['scaled_value']:.2f}/5 masih jauh dari nilai ideal 5,00"
                if item["type"] == "Benefit"
                else f"Skor skala {item['scaled_value']:.2f}/5 menekan skor V (kriteria Cost)"
            )
            top_factors.append(
                {
                    "code": item["code"],
                    "name": item["name"],
                    "label": item["label"],
                    "type": item["type"],
                    "raw_value": item["raw_value"],
                    "unit": item["unit"],
                    "scaled_value": item["scaled_value"],
                    "weight": item["weight"],
                    "risk_penalty": item["risk_penalty"],
                    "risk_share_pct": round(share_pct, 1),
                    "reason": (
                        f"{item['label']} ({item['raw_value']:g} {item['unit']}) "
                        f"berbobot {item['weight']:.4f}. {direction_note}."
                    ),
                }
            )

        return {
            "s_score": round(s_score, 6),
            "v_score": round(v_score, 6),
            "v_score_rounded": round(v_score, 4),
            "s_max": round(self.s_max, 4),
            "theta": self.theta,
            "p_rf": round(p_rf, 4),
            "p_rf_pct": p_rf_pct,
            "rf_threshold": self.rf_threshold,
            "wp_category": wp_category,
            "rf_category": rf_category,
            "final_category": final_category,
            "method_conflict": method_conflict,
            "conflict_note": conflict_note,
            "rank": rank,
            "total_compared": total_compared,
            "breakdown": breakdown,
            "top_factors": top_factors,
        }

    def list_elderly(self, category: str = "all") -> dict[str, Any]:
        """Fetch 412 elderly records from SQLite, optionally filtered by WP threshold."""
        cat = category.lower().strip()
        where_clause = ""
        params: tuple[Any, ...] = ()
        if cat == "high":
            where_clause = "WHERE v_score < ?"
            params = (self.theta,)
        elif cat == "low":
            where_clause = "WHERE v_score >= ?"
            params = (self.theta,)
        elif cat != "all":
            raise ValueError("Parameter category harus bernilai 'all', 'high', atau 'low'.")

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                f"""
                SELECT
                    id, Age, FES_I, Duration_DM, HBA1C, Numb_falling,
                    pain_NRS, DPN_level, Muscle_strength, TUG, CTSIB_TOT,
                    z_label, s_score, v_score, p_rf,
                    wp_category, rf_category, final_category, rank_wp
                FROM elderly
                {where_clause}
                ORDER BY id ASC
                """,
                params,
            ).fetchall()
        finally:
            conn.close()

        records = []
        for r in rows:
            d = dict(r)
            d["s_score"] = round(float(d["s_score"]), 6)
            d["v_score"] = round(float(d["v_score"]), 6)
            d["p_rf"] = round(float(d["p_rf"]), 4)
            d["p_rf_pct"] = round(float(d["p_rf"]) * 100.0, 1)
            records.append(d)

        return {
            "category": cat,
            "theta": self.theta,
            "total": len(records),
            "records": records,
        }


@lru_cache(maxsize=1)
def get_engine() -> ScoringEngine:
    return ScoringEngine()
