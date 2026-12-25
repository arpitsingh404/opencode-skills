---
name: frontend-ui
description: Build clean, fast, accessible frontend UI — mobile-first, no bloated dependencies.
---

# Frontend Ui

## Rules
- Mobile-first, responsive; test 360px width first (most users are on phones).
- Accessibility: semantic HTML, labels, focus states, contrast >=4.5:1, tap targets >=44px.
- Performance: lazy-load images, compress, avoid heavy libs for small jobs; budget <200KB JS where possible.
- States always: loading, empty, error, success — never blank screen.
- Forms: inline validation, clear errors in user's language (Hinglish ok), preserve input on failure.
- Dark mode via CSS variables; respect prefers-reduced-motion.
- Verify visually (screenshot) before saying done; check overflow/truncation.

## Anti-patterns
- Desktop-only layout, tiny text, hover-only actions, colour-only meaning, lorem ipsum shipped
