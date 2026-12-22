/**
 * Core UI state helpers for processing indicators.
 */
function setProcessingState(isProcessing, btnEl, textEl, defaultLabel = '✨ Generate Caption & Hashtags') {
    if (!btnEl) return;
    btnEl.classList.toggle('loading', isProcessing);
    btnEl.disabled = isProcessing;
    btnEl.setAttribute('aria-busy', String(isProcessing));
    if (textEl) {
        textEl.textContent = isProcessing ? 'Analyzing image with AI...' : defaultLabel;
    }
}

function initCaptionEditor(captionEl, counterEl) {
    if (!captionEl) return;
    const updateCount = () => {
        if (counterEl) {
            counterEl.textContent = `${captionEl.innerText.trim().length} chars`;
        }
    };
    captionEl.addEventListener('input', updateCount);
    updateCount();
}
