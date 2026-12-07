/**
 * Client-side criteria specification, validation (dot & comma decimals), and presets.
 * Aligned with Artikel SPK.docx and DATA_KUANTITATIF_ACAK_10fitur.csv.
 */
(function (global) {
  const CRITERIA_SPECS = [
    {
      code: "C1",
      name: "Age",
      label: "Usia",
      type: "Cost",
      unit: "tahun",
      min: 60,
      max: 82,
      hint: "Rentang: 60 – 82 tahun",
    },
    {
      code: "C2",
      name: "FES_I",
      label: "Skor FES-I (Ketakutan Jatuh)",
      type: "Cost",
      unit: "skor",
      min: 7,
      max: 24,
      hint: "Rentang: 7 – 24 skor",
    },
    {
      code: "C3",
      name: "Duration_DM",
      label: "Lama Menderita DM",
      type: "Cost",
      unit: "tahun",
      min: 5,
      max: 20,
      hint: "Rentang: 5 – 20 tahun",
    },
    {
      code: "C4",
      name: "HBA1C",
      label: "Kadar HbA1c",
      type: "Cost",
      unit: "%",
      min: 4.2,
      max: 12.7,
      hint: "Rentang: 4,2 – 12,7 %",
    },
    {
      code: "C5",
      name: "Numb_falling",
      label: "Frekuensi Riwayat Jatuh",
      type: "Cost",
      unit: "kali",
      min: 0,
      max: 3,
      hint: "Rentang: 0 – 3 kali",
    },
    {
      code: "C6",
      name: "pain_NRS",
      label: "Tingkat Nyeri (NRS)",
      type: "Cost",
      unit: "skor",
      min: 4,
      max: 8,
      hint: "Rentang: 4 – 8 skor",
    },
    {
      code: "C7",
      name: "DPN_level",
      label: "Tingkat Neuropati (DPN)",
      type: "Cost",
      unit: "skor",
      min: 0,
      max: 4.5,
      hint: "Rentang: 0 – 4,5 skor",
    },
    {
      code: "C8",
      name: "Muscle_strength",
      label: "Kekuatan Otot",
      type: "Benefit",
      unit: "skor",
      min: 10.1,
      max: 26,
      hint: "Rentang: 10,1 – 26,0 skor",
    },
    {
      code: "C9",
      name: "TUG",
      label: "Timed Up and Go (TUG)",
      type: "Cost",
      unit: "detik",
      min: 8.76,
      max: 24.64,
      hint: "Rentang: 8,76 – 24,64 detik",
    },
    {
      code: "C10",
      name: "CTSIB_TOT",
      label: "Skor Keseimbangan (CTSIB)",
      type: "Benefit",
      unit: "skor",
      min: 51.6,
      max: 116.62,
      hint: "Rentang: 51,6 – 116,62 skor",
    },
  ];

  // Fallback presets matching CSV & model_config.json (also refreshed from /api/model)
  const DEFAULT_PRESETS = {
    data_301: {
      Age: 72,
      FES_I: 17,
      Duration_DM: 15,
      HBA1C: 11.4,
      Numb_falling: 3,
      pain_NRS: 7,
      DPN_level: 4,
      Muscle_strength: 20.15,
      TUG: 19.54,
      CTSIB_TOT: 61.2,
    },
    data_397: {
      Age: 61,
      FES_I: 7,
      Duration_DM: 5,
      HBA1C: 6.2,
      Numb_falling: 1,
      pain_NRS: 6,
      DPN_level: 0,
      Muscle_strength: 12.19,
      TUG: 11.33,
      CTSIB_TOT: 105,
    },
    median: {
      Age: 66,
      FES_I: 11,
      Duration_DM: 8,
      HBA1C: 7.7,
      Numb_falling: 1,
      pain_NRS: 6,
      DPN_level: 2,
      Muscle_strength: 15.28,
      TUG: 14.39,
      CTSIB_TOT: 85.2,
    },
  };

  function parseDecimal(raw) {
    if (raw === null || raw === undefined) return NaN;
    const str = String(raw).trim().replace(",", ".");
    if (!str) return NaN;
    if (!/^[-+]?\d*(\.\d+)?$/.test(str)) return NaN;
    return Number(str);
  }

  function validateField(spec, rawValue) {
    const str = String(rawValue ?? "").trim();
    if (!str) {
      return {
        valid: false,
        error: `${spec.label} (${spec.name}) wajib diisi.`,
      };
    }
    const num = parseDecimal(str);
    if (!Number.isFinite(num)) {
      return {
        valid: false,
        error: `${spec.label} (${spec.name}) harus berupa angka valid.`,
      };
    }
    if (num < spec.min || num > spec.max) {
      return {
        valid: false,
        error: `${spec.label} (${spec.name}) harus di antara ${String(spec.min).replace(".", ",")}–${String(spec.max).replace(".", ",")} ${spec.unit}.`,
      };
    }
    return { valid: true, value: num, error: "" };
  }

  function validateAll(formValues) {
    const values = {};
    const errors = {};
    let isValid = true;

    for (const spec of CRITERIA_SPECS) {
      const res = validateField(spec, formValues[spec.name]);
      if (!res.valid) {
        isValid = false;
        errors[spec.name] = res.error;
      } else {
        values[spec.name] = res.value;
      }
    }

    return { isValid, values, errors };
  }

  global.SpkValidate = {
    CRITERIA_SPECS,
    DEFAULT_PRESETS,
    parseDecimal,
    validateField,
    validateAll,
  };
})(window);
