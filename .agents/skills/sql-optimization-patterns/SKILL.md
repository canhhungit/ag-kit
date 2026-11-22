---
name: sql-optimization-patterns
description: "SQL query optimization across SQL engines: EXPLAIN/ANALYZE plans, composite/covering indexes, N+1 elimination, and slow-query tuning."
when_to_use: "When debugging slow SQL queries, reading EXPLAIN plans, or fixing N+1 queries (for Postgres/Supabase schema/RLS, also check supabase-postgres-best-practices)."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
---

# SQL Optimization Patterns

Transform slow database queries into lightning-fast operations through systematic optimization, proper indexing, and query plan analysis.

## Use this skill when

- Debugging slow-running queries
- Designing performant database schemas
- Optimizing application response times
- Reducing database load and costs
- Improving scalability for growing datasets
- Analyzing EXPLAIN query plans
- Implementing efficient indexes
- Resolving N+1 query problems

## Do not use this skill when

- The task is unrelated to sql optimization patterns
- You need a different domain or tool outside this scope

## Instructions

- Clarify goals, constraints, and required inputs.
- Apply relevant best practices and validate outcomes.
- Provide actionable steps and verification.
- If detailed examples are required, open `resources/implementation-playbook.md`.

## Resources

- `resources/implementation-playbook.md` for detailed patterns and examples.
