---
name: reasoning-patterns
description: Pick the cheapest reasoning shape that fits: deduction, analogy, decomposition, or search.
---

# Reasoning Patterns

Pick the cheapest reasoning shape that fits: deduction, analogy, decomposition, or search.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- State goal + constraints in one line before reasoning.
- Decompose: split until each part is checkable in one step.
- Deduce from facts; analogize only when structure truly matches.
- Generate 2-3 hypotheses max, test cheapest discriminator first.
- Track assumptions explicitly; revisit when evidence contradicts.

## Workflow
1. Frame question + success test.
2. List knowns/unknowns.
3. Choose pattern, run it, note dead ends once.
4. Conclude with confidence level.

## Anti-patterns
- Reasoning in circles without new evidence
- One hypothesis, defended instead of tested

## Example
Bug: hypothesize cache vs race; check timestamps first — cheaper than reading both code paths.
