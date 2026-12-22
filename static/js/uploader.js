/**
 * Drag-and-drop image uploader with client-side validation.
 */
const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;
const ALLOWED_MIME_TYPES = new Set([
    'image/png',
    'image/jpeg',
    'image/webp',
    'image/gif',
]);

function validateSelectedFile(file) {
    if (!file) return { valid: false, error: 'No file selected.' };
    if (!ALLOWED_MIME_TYPES.has(file.type)) {
        return { valid: false, error: 'Unsupported image format. Use PNG, JPG, WEBP, or GIF.' };
    }
    if (file.size > MAX_UPLOAD_BYTES) {
        return { valid: false, error: 'File exceeds the 10 MB size limit.' };
    }
    return { valid: true, error: null };
}

function initDragDropUploader(zoneEl, inputEl, onFileAccepted, onFileRejected) {
    if (!zoneEl || !inputEl) return;

    ['dragenter', 'dragover'].forEach((evt) => {
        zoneEl.addEventListener(evt, (e) => {
            e.preventDefault();
            zoneEl.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach((evt) => {
        zoneEl.addEventListener(evt, (e) => {
            e.preventDefault();
            zoneEl.classList.remove('dragover');
        });
    });

    zoneEl.addEventListener('drop', (e) => {
        const file = e.dataTransfer?.files?.[0];
        const check = validateSelectedFile(file);
        if (!check.valid) {
            if (onFileRejected) onFileRejected(check.error);
            return;
        }
        inputEl.files = e.dataTransfer.files;
        if (onFileAccepted) onFileAccepted(file);
    });

    inputEl.addEventListener('change', (e) => {
        const file = e.target.files?.[0];
        const check = validateSelectedFile(file);
        if (!check.valid) {
            inputEl.value = '';
            if (onFileRejected) onFileRejected(check.error);
            return;
        }
        if (onFileAccepted) onFileAccepted(file);
    });
}

function renderImagePreview(file, { previewImg, fileNameEl, fileSizeEl, placeholderEl, containerEl }) {
    if (!file || !previewImg) return;
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImg.src = e.target.result;
        if (fileNameEl) fileNameEl.textContent = file.name;
        if (fileSizeEl) fileSizeEl.textContent = `(${(file.size / 1024).toFixed(1)} KB)`;
        if (placeholderEl) placeholderEl.style.display = 'none';
        if (containerEl) containerEl.classList.add('active');
    };
    reader.readAsDataURL(file);
}

function clearImagePreview({ inputEl, previewImg, placeholderEl, containerEl }) {
    if (inputEl) inputEl.value = '';
    if (previewImg) previewImg.src = '';
    if (containerEl) containerEl.classList.remove('active');
    if (placeholderEl) placeholderEl.style.display = '';
}
