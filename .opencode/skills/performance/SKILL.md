---
name: performance
description: Measure first, optimize the hot spot, measure again. Never guess.
---

# Performance

Measure first, optimize the hot spot, measure again. Never guess.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- Profile before touching code; intuition is usually wrong.
- Fix algorithmic wins (N+1, O(n^2)) before micro-optimizations.
- Set a budget: latency, memory, payload — optimize to budget, then stop.
- Cache with invalidation plan, or don't cache.
- Report before/after numbers, same conditions.

## Workflow
1. Baseline metric.
2. Profile, find top cost.
3. One change, re-measure.
4. Keep if better, revert if not.

## Anti-patterns
- Optimizing cold code
- Caching everything, invalidating nothing

## Example
List page 2s: profile shows N+1 queries; eager-load -> 180ms.
