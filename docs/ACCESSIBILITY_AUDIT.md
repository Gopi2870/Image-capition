# Accessibility Audit (WCAG 2.1 AA)

## Checklist
- [x] `role="main"` landmark on primary content container
- [x] `aria-label` on file upload input and editable caption region
- [x] `aria-live="polite"` on toast notification container
- [x] `aria-busy` state on submit button during AI processing
- [x] `:focus-visible` high-contrast outline (`2px solid #06b6d4`)
- [x] `.sr-only` utility class for screen-reader-only labels
- [x] WCAG-friendly alt text generator (`generate_alt_text()`, max 125 chars)
