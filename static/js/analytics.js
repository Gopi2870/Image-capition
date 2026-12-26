(() => {
  const kpiGrid = document.getElementById("kpi-grid");
  const jsonOut = document.getElementById("analytics-json");

  async function loadAnalytics() {
    const [sumResp, modResp] = await Promise.all([
      fetch("/api/v2/analytics/summary"),
      fetch("/api/v2/analytics/models"),
    ]);
    const summary = await sumResp.json();
    const models = await modResp.json();

    const kpis = [
      ["Total Events", summary.total_events ?? 0],
      ["Success Rate", `${summary.success_rate ?? 100}%`],
      ["Avg Inference (ms)", summary.avg_duration_ms ?? 0],
      ["Failed Jobs", summary.failed_events ?? 0],
    ];
    kpiGrid.innerHTML = kpis
      .map(([label, val]) => `<div class="kpi"><span>${label}</span><strong>${val}</strong></div>`)
      .join("");
    jsonOut.textContent = JSON.stringify({ summary, models }, null, 2);
  }

  document.getElementById("refresh-analytics").addEventListener("click", loadAnalytics);
  loadAnalytics();
})();
