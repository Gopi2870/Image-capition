(() => {
  const canvas = document.getElementById("annotation-canvas");
  const ctx = canvas.getContext("2d");
  const output = document.getElementById("annotations-output");
  const labelInput = document.getElementById("box-label");
  let img = null;
  let selectedFile = null;
  let boxes = [];
  let drawing = false;
  let startX = 0;
  let startY = 0;

  function render() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (img) ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    boxes.forEach((b) => {
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2;
      ctx.strokeRect(b.x, b.y, b.w, b.h);
      ctx.fillStyle = "#38bdf8";
      ctx.fillText(b.label, b.x + 4, b.y + 14);
    });
    output.textContent = JSON.stringify(boxes, null, 2);
  }

  document.getElementById("studio-file").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    selectedFile = file;
    const reader = new FileReader();
    reader.onload = (ev) => {
      img = new Image();
      img.onload = render;
      img.src = ev.target.result;
    };
    reader.readAsDataURL(file);
  });

  canvas.addEventListener("mousedown", (e) => {
    const rect = canvas.getBoundingClientRect();
    startX = e.clientX - rect.left;
    startY = e.clientY - rect.top;
    drawing = true;
  });

  canvas.addEventListener("mouseup", (e) => {
    if (!drawing) return;
    drawing = false;
    const rect = canvas.getBoundingClientRect();
    const w = (e.clientX - rect.left) - startX;
    const h = (e.clientY - rect.top) - startY;
    if (Math.abs(w) > 5 && Math.abs(h) > 5) {
      boxes.push({ label: labelInput.value || "object", x: startX, y: startY, w, h });
      render();
    }
  });

  document.getElementById("undo-box").addEventListener("click", () => { boxes.pop(); render(); });
  document.getElementById("clear-boxes").addEventListener("click", () => { boxes = []; render(); });

  document.getElementById("auto-detect").addEventListener("click", async () => {
    if (!selectedFile) return;
    const form = new FormData();
    form.append("image", selectedFile);
    const resp = await fetch("/api/v2/detect", { method: "POST", body: form });
    const data = await resp.json();
    (data.objects || []).forEach((obj) => {
      const [x1, y1, x2, y2] = obj.bbox;
      boxes.push({ label: obj.label, x: x1, y: y1, w: x2 - x1, h: y2 - y1 });
    });
    render();
  });

  document.getElementById("export-json").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(boxes, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "annotations.json";
    a.click();
  });
})();
