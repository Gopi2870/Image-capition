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

function copyToClipboard(text, btnEl) {
    if (!navigator.clipboard) return;
    navigator.clipboard.writeText(text).then(() => {
        if (!btnEl) return;
        const original = btnEl.textContent;
        btnEl.textContent = 'Copied!';
        btnEl.classList.add('copied');
        setTimeout(() => {
            btnEl.textContent = original;
            btnEl.classList.remove('copied');
        }, 1800);
    });
}

function copyCaptionAndHashtags(captionId, hashtagsId, btnEl) {
    const caption = document.getElementById(captionId)?.innerText?.trim() || '';
    const hashtags = document.getElementById(hashtagsId)?.innerText?.trim() || '';
    const combined = [caption, hashtags].filter(Boolean).join('\n\n');
    copyToClipboard(combined, btnEl);
}

function debounce(fn, waitMs = 250) {
    let timerId;
    return (...args) => {
        clearTimeout(timerId);
        timerId = setTimeout(() => fn(...args), waitMs);
    };
}
