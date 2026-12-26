(() => {
  let selectedFile = null;
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("file-input");
  const previewImg = document.getElementById("preview-img");
  const toast = document.getElementById("toast");

  function showToast(msg) {
    toast.textContent = msg;
    toast.style.display = "block";
    setTimeout(() => { toast.style.display = "none"; }, 3000);
  }

  function handleFile(file) {
    if (!file) return;
    selectedFile = file;
    previewImg.src = URL.createObjectURL(file);
    previewImg.style.display = "inline-block";
    showToast(`Loaded: ${file.name}`);
  }

  dropzone.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", (e) => handleFile(e.target.files[0]));
  dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    handleFile(e.dataTransfer.files[0]);
  });

  document.getElementById("theme-toggle").addEventListener("click", () => {
    const root = document.documentElement;
    root.setAttribute("data-theme", root.getAttribute("data-theme") === "dark" ? "light" : "dark");
  });

  document.querySelectorAll(".nav-btn[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-btn[data-tab]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const target = btn.getAttribute("data-tab");
      document.getElementById("page-title").textContent = btn.textContent;
      document.querySelectorAll(".tab-panel").forEach((p) => { p.hidden = p.id !== `tab-${target}`; });
    });
  });

  async function postImage(url, outId, extraFields = {}) {
    if (!selectedFile) { showToast("Please select an image first."); return; }
    const out = document.getElementById(outId);
    out.textContent = "Processing...";
    const form = new FormData();
    form.append("image", selectedFile);
    Object.entries(extraFields).forEach(([k, v]) => form.append(k, v));
    const resp = await fetch(url, { method: "POST", body: form });
    const data = await resp.json();
    out.textContent = JSON.stringify(data, null, 2);
  }

  document.getElementById("run-caption").addEventListener("click", () => {
    postImage("/api/v2/captions/generate", "out-caption", {
      mode: document.getElementById("caption-mode").value,
      length: document.getElementById("caption-length").value,
    });
  });
  document.getElementById("run-detect").addEventListener("click", () => {
    postImage("/api/v2/detect", "out-detect", { min_confidence: document.getElementById("detect-conf").value });
  });
  document.getElementById("run-ocr").addEventListener("click", () => {
    postImage("/api/v2/ocr", "out-ocr", {
      language: document.getElementById("ocr-lang").value,
      mode: document.getElementById("ocr-mode").value,
    });
  });
  document.getElementById("run-classify").addEventListener("click", () => {
    postImage("/api/v2/classify", "out-classify", { top_k: document.getElementById("classify-k").value });
  });
  document.getElementById("run-quality").addEventListener("click", () => {
    postImage("/api/v2/quality", "out-quality");
  });
  document.getElementById("run-analytics").addEventListener("click", async () => {
    const resp = await fetch("/api/v2/analytics");
    document.getElementById("out-analytics").textContent = JSON.stringify(await resp.json(), null, 2);
  });
})();
