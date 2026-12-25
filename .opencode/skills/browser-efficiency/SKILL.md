---
name: browser-efficiency
description: Use browser only when API/search cannot; minimize steps.
---

# Browser Efficiency

Use browser only when API/search cannot; minimize steps.

## When to use
Portals, forms, login flows, JS-heavy sites.

## Rules
- Prefer connector/API/search; browser is last resort.
- One task, clear goal + stop conditions; no wandering.
- Fill from known data; ask user only for OTP/approval/password.
- Screenshot/read once per state change, not per click.

## Workflow
1. Define goal + exact fields needed.
2. Navigate directly to deep link.
3. Submit once; verify result page; report.

## Anti-patterns
- Double-submit (viewstate/duplicate errors)
- Browsing for facts an API returns
- Re-login loops burning OTPs

## Example
eSathi: direct service link, form once, OTP once, done.
