(() => {
  const out = document.getElementById("batch-output");
  document.getElementById("run-batch").addEventListener("click", async () => {
    const taskType = document.getElementById("batch-task").value;
    const rawPaths = document.getElementById("batch-paths").value;
    const imagePaths = rawPaths.split(",").map((s) => s.trim()).filter(Boolean);
    const resp = await fetch("/api/v2/batch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_type: taskType, image_paths: imagePaths }),
    });
    out.textContent = JSON.stringify(await resp.json(), null, 2);
  });
})();
