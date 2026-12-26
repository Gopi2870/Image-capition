(() => {
  const listEl = document.getElementById("ds-list");

  async function loadDatasets() {
    const resp = await fetch("/api/v2/datasets/persistent");
    const data = await resp.json();
    listEl.textContent = JSON.stringify(data.datasets || [], null, 2);
  }

  document.getElementById("create-ds").addEventListener("click", async () => {
    const name = document.getElementById("ds-name").value.trim();
    const description = document.getElementById("ds-desc").value.trim();
    if (!name) return;
    await fetch("/api/v2/datasets/persistent", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, description }),
    });
    document.getElementById("ds-name").value = "";
    document.getElementById("ds-desc").value = "";
    loadDatasets();
  });

  document.getElementById("refresh-ds").addEventListener("click", loadDatasets);
  loadDatasets();
})();
