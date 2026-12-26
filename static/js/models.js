(() => {
  const out = document.getElementById("models-output");

  async function loadModels() {
    const resp = await fetch("/api/v2/models");
    const data = await resp.json();
    out.textContent = JSON.stringify(data, null, 2);
  }

  document.getElementById("refresh-models").addEventListener("click", loadModels);
  loadModels();
})();
