/**
 * API client helpers for SPK Skrining Risiko Jatuh Lansia DM.
 * Works both when served by FastAPI directly and cross-origin if needed.
 */
(function (global) {
  const API_BASE =
    window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

  async function requestJson(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
      ...options,
    });

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const err = new Error(
        data.message || data.detail || `Permintaan gagal (HTTP ${response.status})`
      );
      err.status = response.status;
      err.payload = data;
      throw err;
    }
    return data;
  }

  global.SpkApi = {
    getModelConfig() {
      return requestJson("/api/model");
    },
    screenElderly(payload) {
      return requestJson("/api/screen", {
        method: "POST",
        body: JSON.stringify(payload),
      });
    },
    getElderly(category = "all") {
      const q = encodeURIComponent(category);
      return requestJson(`/api/elderly?category=${q}`);
    },
    downloadCsv(filename, headers, rows) {
      const escapeCell = (val) => {
        const s = String(val ?? "");
        return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
      };
      const lines = [
        headers.map(escapeCell).join(","),
        ...rows.map((r) => r.map(escapeCell).join(",")),
      ];
      const blob = new Blob([lines.join("\n")], {
        type: "text/csv;charset=utf-8;",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    },
  };
})(window);
