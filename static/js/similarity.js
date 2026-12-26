(() => {
  const out = document.getElementById("sim-output");
  document.getElementById("run-sim-search").addEventListener("click", async () => {
    const query = document.getElementById("sim-query").value.trim();
    const resp = await fetch("/api/v2/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    out.textContent = JSON.stringify(await resp.json(), null, 2);
  });
})();
