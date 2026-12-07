"""Pydantic schemas and input validation for 10 clinical/physical criteria."""

from __future__ import annotations

import math
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Validation ranges aligned with Artikel SPK.docx and dataset DATA_KUANTITATIF_ACAK_10fitur.csv
CRITERIA_BOUNDS: dict[str, tuple[float, float, str, str]] = {
    "Age": (60.0, 82.0, "Usia (Age)", "tahun"),
    "FES_I": (7.0, 24.0, "Skor FES-I (FES_I)", "skor"),
    "Duration_DM": (5.0, 20.0, "Lama Menderita DM (Duration_DM)", "tahun"),
    "HBA1C": (4.2, 12.7, "Kadar HbA1c (HBA1C)", "%"),
    "Numb_falling": (0.0, 3.0, "Frekuensi Jatuh (Numb_falling)", "kali"),
    "pain_NRS": (4.0, 8.0, "Tingkat Nyeri (pain_NRS)", "skor"),
    "DPN_level": (0.0, 4.5, "Tingkat Neuropati (DPN_level)", "skor"),
    "Muscle_strength": (10.1, 26.0, "Kekuatan Otot (Muscle_strength)", "skor"),
    "TUG": (8.76, 24.64, "Timed Up and Go (TUG)", "detik"),
    "CTSIB_TOT": (51.6, 116.62, "Skor Keseimbangan (CTSIB_TOT)", "skor"),
}


def _parse_numeric(value: Any, field_name: str) -> float:
    """Parse dot or comma decimals and validate finite range."""
    min_v, max_v, label, unit = CRITERIA_BOUNDS[field_name]
    if value is None or isinstance(value, bool):
        raise ValueError(f"{label} wajib diisi.")
    if isinstance(value, str):
        cleaned = value.strip().replace(",", ".")
        if not cleaned:
            raise ValueError(f"{label} wajib diisi.")
        try:
            num = float(cleaned)
        except ValueError as exc:
            raise ValueError(f"{label} harus berupa angka yang valid.") from exc
    elif isinstance(value, (int, float)):
        num = float(value)
    else:
        raise ValueError(f"{label} harus berupa angka yang valid.")

    if not math.isfinite(num):
        raise ValueError(f"{label} harus berupa angka yang valid.")

    if num < min_v or num > max_v:
        raise ValueError(
            f"{label} harus berada dalam rentang {min_v:g}–{max_v:g} {unit}."
        )
    return num


class ScreeningRequest(BaseModel):
    """Input payload containing 10 clinical and physical screening criteria."""

    model_config = ConfigDict(extra="forbid")

    Age: float = Field(..., description="Usia (60–82 tahun)")
    FES_I: float = Field(..., description="Skor FES-I (7–24)")
    Duration_DM: float = Field(..., description="Lama menderita DM (5–20 tahun)")
    HBA1C: float = Field(..., description="Kadar HbA1c (4.2–12.7%)")
    Numb_falling: float = Field(..., description="Frekuensi riwayat jatuh (0–3 kali)")
    pain_NRS: float = Field(..., description="Tingkat nyeri NRS (4–8)")
    DPN_level: float = Field(..., description="Tingkat neuropati DPN (0–4.5)")
    Muscle_strength: float = Field(..., description="Kekuatan otot (10.1–26.0)")
    TUG: float = Field(..., description="Waktu Timed Up and Go (8.76–24.64 detik)")
    CTSIB_TOT: float = Field(..., description="Skor keseimbangan CTSIB_TOT (51.6–116.62)")

    @field_validator("*", mode="before")
    @classmethod
    def validate_criterion(cls, v: Any, info: Any) -> float:
        return _parse_numeric(v, info.field_name)


class CriterionBreakdown(BaseModel):
    code: str
    name: str
    label: str
    type: str
    unit: str
    raw_value: float
    scale_min: float
    scale_max: float
    scaled_value: float
    weight: float
    exponent: float
    wp_factor: float
    risk_penalty: float


class TopFactor(BaseModel):
    code: str
    name: str
    label: str
    type: str
    raw_value: float
    unit: str
    scaled_value: float
    weight: float
    risk_penalty: float
    risk_share_pct: float
    reason: str


class ScreeningResponse(BaseModel):
    s_score: float
    v_score: float
    v_score_rounded: float
    s_max: float
    theta: float
    p_rf: float
    p_rf_pct: float
    rf_threshold: float
    wp_category: str
    rf_category: str
    final_category: str
    method_conflict: bool
    conflict_note: str | None
    rank: int
    total_compared: int
    breakdown: list[CriterionBreakdown]
    top_factors: list[TopFactor]


class ElderlyRecord(BaseModel):
    id: int
    Age: int
    FES_I: int
    Duration_DM: float
    HBA1C: float
    Numb_falling: int
    pain_NRS: int
    DPN_level: float
    Muscle_strength: float
    TUG: float
    CTSIB_TOT: float
    z_label: int
    s_score: float
    v_score: float
    p_rf: float
    p_rf_pct: float
    wp_category: str
    rf_category: str
    final_category: str
    rank_wp: int


class ElderlyListResponse(BaseModel):
    category: str
    theta: float
    total: int
    records: list[ElderlyRecord]
