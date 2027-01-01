---
name: sonar-code-quality
description: "Code quality gate and simplification: complexity limits, small modules, zero duplication, and removal of dead code and needless abstractions."
when_to_use: "When writing new modules, splitting large files, enforcing complexity and reuse gates, or simplifying over-engineered code without changing behavior."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.1.0
---

# Sonar Code Quality — Modularity, Complexity & Reuse

> Keep every function shallow, every file focused, and shared behavior inherited or composed rather than duplicated.

## Quality Gate Thresholds

| Metric | Target | Action When Exceeded |
| --- | --- | --- |
| **Cognitive Complexity** | `<= 15` per function (aim `<= 10`) | Flatten nesting with early returns, guard clauses, or lookup maps |
| **Function Length** | Aim `<= 20` lines (hard cap `<= 40`) | Extract cohesive private/helper functions with clear names |
| **Nesting Depth** | Aim `<= 2` levels (hard cap `3`) | Invert conditions and return early |
| **File Size** | `<= 200–300` lines | Split by responsibility into small, focused files |
| **Parameters** | `<= 3` parameters | Group related inputs into a typed options/DTO object |
| **Duplication** | `0%` duplicated logic blocks | Extract pure helper, generic utility, or composable hook |

## Modular File-Splitting & Composition Rules

1. **Split by Responsibility, Not Arbitrarily**:
   - Separate `types/schemas`, `constants/config`, `pure helpers`, `data/repository`, and `controller/UI` into small files.
   - Keep barrel `index` exports minimal or avoid them if they hurt tree-shaking.
2. **Composition First, Inheritance Only When Justified**:
   - Prefer **pure helpers, generic utilities, and composable hooks/middleware** when extracting duplicated logic.
   - Extract a **base class / abstract service** only when 2+ modules share an explicit lifecycle or contract (e.g., standardized CRUD repository, pagination, error mapping) — never create premature `Base*` abstractions for a single use case.
3. **Eliminate Sonar Code Smells**:
   - Remove unused imports, dead variables, unreachable branches, and commented-out code.
   - Replace magic numbers/strings with named constants or enums.
   - Never leave empty `catch` blocks; handle, wrap, or rethrow errors explicitly.
   - Prefer `switch`/mapping tables over long `if / else if` chains.

## Refactoring Workflow

1. **Measure First**: Scan target files for long functions (> 40 lines), deep nesting (> 3 levels), large files (> 250 lines), and repeated blocks.
2. **Extract Shared Base / Helpers**: Move common logic into reusable base classes or pure utility modules before editing feature code.
3. **Decompose & Verify**: Split oversized files into small modules, update imports, and run linter, typecheck, and tests to confirm identical behavior.

## Simplifying Existing Code

Every abstraction must serve a clear purpose. Remove the ones that do not.

### Unnecessary abstractions

| Smell | Simplification |
|---|---|
| Wrapper class that just delegates | Remove wrapper, use the inner class directly |
| Factory that creates only one type | Replace with direct constructor |
| Strategy pattern with one strategy | Replace with simple function |
| Interface with one implementation | Remove interface, use the class |
| Abstract class with one child | Merge into the child class |
| Config object for 2 values | Use function parameters |

### Dead code

| Smell | Action |
|---|---|
| Unused imports | Remove |
| Unreachable branches | Remove (check tests first) |
| Commented-out code | Remove (it's in git history) |
| Unused variables/functions | Remove |
| TODO comments older than 6 months | Remove or create issue |
| Feature flags for launched features | Remove flag, keep the code |

### Premature optimization

| Smell | Simplification |
|---|---|
| Custom cache for <100 items | Remove cache, measure first |
| Memoization on cheap functions | Remove memo |
| Lazy loading for small modules | Use direct import |
| Complex state machine for 3 states | Use simple if/else or switch |

### Simplification order

Understand what the code does, why it was written that way, and which tests cover it. Then work incrementally:

1. Remove dead code (safest).
2. Flatten nesting with early returns.
3. Inline trivial abstractions.
4. Merge related functions.
5. Simplify data structures.

Run the existing tests and build after each step to confirm behavior is unchanged.

### When not to simplify

| Situation | Why Keep Complexity |
|---|---|
| Performance-critical hot path | Optimization may look complex but is necessary |
| Required by framework/library | External constraints |
| Explicitly requested pattern | User chose this architecture |
| Will need extension soon | Abstraction prepares for known growth |

> **Ask first:** "This pattern seems over-engineered. Should I simplify it, or is there a reason for the abstraction?"
