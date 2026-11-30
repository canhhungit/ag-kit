---
name: sonar-code-quality
description: "SonarQube-style code quality gate: cognitive complexity <= 15, modular files <= 250-300 lines, reusable base classes/helpers, zero duplication."
when_to_use: "When writing new modules, splitting large files, or enforcing complexity and reuse quality gates."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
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
