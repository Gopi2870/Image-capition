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
