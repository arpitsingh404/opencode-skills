---
name: data-extraction
description: Extract structured data from messy sources in one pass.
---

# Data Extraction

Extract structured data from messy sources in one pass.

## When to use
OCR, screenshots, tables, PDFs, chat logs, web pages.

## Rules
- Define schema first: fields, types, required vs optional.
- Extract verbatim IDs/numbers; normalize dates/amounts.
- Mark missing as null + note; never invent.
- Output JSON/table, not prose.

## Workflow
1. Schema. 2. Extract. 3. Validate counts/totals. 4. Flag gaps.

## Anti-patterns
- Free-text summary when table was needed
- Guessing blurred digits
- Re-extracting same doc twice

## Example
Marksheet photo → {roll, year, subjects[], total, division}.
