/**
 * Dark / Light theme manager with localStorage persistence.
 */
const THEME_STORAGE_KEY = 'visioncap_theme';

function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem(THEME_STORAGE_KEY, theme);
}

function initThemeToggle(toggleBtn) {
    const saved = localStorage.getItem(THEME_STORAGE_KEY) || 'dark';
    applyTheme(saved);
    if (!toggleBtn) return;

    toggleBtn.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme') || 'dark';
        const next = current === 'dark' ? 'light' : 'dark';
        applyTheme(next);
        toggleBtn.setAttribute('aria-pressed', String(next === 'light'));
    });
}
