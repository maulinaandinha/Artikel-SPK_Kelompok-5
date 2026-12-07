/**
 * Chart.js pastel visualizations using local Chart.js UMD bundle.
 */
(function (global) {
  let weightsChartInstance = null;
  let distChartInstance = null;

  function renderWeightsChart(canvas, criteria) {
    if (!canvas || typeof Chart === "undefined") return;
    if (weightsChartInstance) {
      weightsChartInstance.destroy();
    }

    const sorted = [...criteria].sort((a, b) => b.weight - a.weight);
    const labels = sorted.map((c) => `${c.code} ${c.name}`);
    const values = sorted.map((c) => Number((c.weight * 100).toFixed(2)));
    const bgColors = sorted.map((c) =>
      c.type === "Benefit" ? "rgba(174, 229, 202, 0.85)" : "rgba(147, 178, 245, 0.85)"
    );
    const borderColors = sorted.map((c) =>
      c.type === "Benefit" ? "#56b587" : "#6c8eef"
    );

    weightsChartInstance = new Chart(canvas, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Bobot Kriteria RF (%)",
            data: values,
            backgroundColor: bgColors,
            borderColor: borderColors,
            borderWidth: 2,
            borderRadius: 10,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => ` Bobot: ${ctx.raw}%`,
            },
          },
        },
        scales: {
          x: {
            beginAtZero: true,
            title: { display: true, text: "Kontribusi Bobot (%)", color: "#64748b" },
            grid: { color: "#eef2f8" },
            ticks: { color: "#64748b" },
          },
          y: {
            grid: { display: false },
            ticks: { color: "#2d3748", font: { weight: "600" } },
          },
        },
      },
    });
  }

  function renderVDistributionChart(canvas, records, theta = 0.4126) {
    if (!canvas || typeof Chart === "undefined") return;
    if (distChartInstance) {
      distChartInstance.destroy();
    }

    // Create 18 fixed bins across [0.26, 0.74] so theta = 0.4126 falls clearly between bins
    const binStart = 0.26;
    const binStep = 0.025;
    const binCount = 19;
    const counts = new Array(binCount).fill(0);
    const labels = [];
    const bgColors = [];
    const borderColors = [];

    for (let i = 0; i < binCount; i++) {
      const low = binStart + i * binStep;
      const high = low + binStep;
      const mid = (low + high) / 2;
      labels.push(`${low.toFixed(2)}–${high.toFixed(2)}`);
      const isHighRiskBin = mid < theta;
      bgColors.push(
        isHighRiskBin ? "rgba(255, 184, 193, 0.8)" : "rgba(174, 229, 202, 0.8)"
      );
      borderColors.push(isHighRiskBin ? "#e57382" : "#56b587");
    }

    for (const r of records) {
      const v = Number(r.v_score);
      let idx = Math.floor((v - binStart) / binStep);
      if (idx < 0) idx = 0;
      if (idx >= binCount) idx = binCount - 1;
      counts[idx]++;
    }

    // Inline plugin to draw vertical threshold theta line
    const thetaLinePlugin = {
      id: "thetaLinePlugin",
      afterDatasetsDraw(chart) {
        const { ctx, chartArea, scales } = chart;
        if (!chartArea || !scales.x) return;
        const exactIdx = (theta - binStart) / binStep - 0.5;
        const xPos = scales.x.getPixelForValue(exactIdx);
        if (xPos < chartArea.left || xPos > chartArea.right) return;

        ctx.save();
        ctx.beginPath();
        ctx.setLineDash([6, 5]);
        ctx.lineWidth = 2.5;
        ctx.strokeStyle = "#a61b2b";
        ctx.moveTo(xPos, chartArea.top);
        ctx.lineTo(xPos, chartArea.bottom);
        ctx.stroke();

        ctx.fillStyle = "#a61b2b";
        ctx.font = "700 12px sans-serif";
        ctx.textAlign = "left";
        ctx.fillText(`θ = ${theta}`, xPos + 6, chartArea.top + 14);
        ctx.restore();
      },
    };

    distChartInstance = new Chart(canvas, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Jumlah Lansia",
            data: counts,
            backgroundColor: bgColors,
            borderColor: borderColors,
            borderWidth: 2,
            borderRadius: 8,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ${ctx.raw} lansia`,
            },
          },
        },
        scales: {
          x: {
            title: { display: true, text: "Rentang Skor V (WP + Bobot RF)", color: "#64748b" },
            grid: { display: false },
            ticks: { color: "#64748b", maxRotation: 45, minRotation: 30, font: { size: 10 } },
          },
          y: {
            beginAtZero: true,
            title: { display: true, text: "Frekuensi (Lansia)", color: "#64748b" },
            grid: { color: "#eef2f8" },
            ticks: { color: "#64748b", precision: 0 },
          },
        },
      },
      plugins: [thetaLinePlugin],
    });
  }

  global.SpkCharts = {
    renderWeightsChart,
    renderVDistributionChart,
  };
})(window);
