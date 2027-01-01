---
name: plan-writing
description: "Plan work before doing it: set a measurable Definition of Done, scale planning to risk, write a detailed plan, and have an independent red team attack it before approval."
when_to_use: "When planning a feature, refactor, migration, or other multi-step or risky work, defining done criteria, choosing how much planning a task needs, or when /plan-writing is invoked. NOT for implementing."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, Agent
version: 3.0.0
requires_agents: project-planner
requires_skills: architecture, brainstorm, doubt-driven-review
artifact_outputs: implementation-plan, red-team-findings
---

# Plan Writing — Risk-Based Planning

> Decide what "done" means first. Plan in proportion to risk. Let someone else attack the plan while changes are still cheap.

## Running /plan-writing

Treat any text typed after `/plan-writing` as the request. Antigravity reserves `/plan` for its own planning mode, so this skill uses a separate name.

An explicit `/plan-writing` always produces a plan file, so the level is at least Medium. This skill plans only: do not change code, data, or configuration. Read-only commands that check facts are allowed.

## Step 1: Choose the level

State a provisional level and the reason in one sentence. The user can change it at any time.

**Confirm the level before the first edit, command with side effects, or push.** Match the real target files, commands, and external systems against the high-risk list, not only the wording of the request. A "display rounding" fix may turn out to live in trading code.

| Level | When | Required |
|-------|------|----------|
| **Small** | Few files, easy to undo, approach is clear | 1-3 line DoD in chat, do it, show evidence. No plan file, no red team |
| **Medium** | Several files in one module, or more than one reasonable approach | Short plan file with DoD, one self-review pass, user approval |
| **Large** | Crosses modules, or touches anything on the high-risk list | Detailed plan file, independent red team, revised plan, user approval |

**High-risk list. Always Large, even for one line:**

- money, payments, orders, or trading logic;
- authentication, authorization, secrets, or cryptography;
- changing or deleting stored data, schemas, and migrations;
- deployment and production configuration;
- APIs, events, or data formats that other code depends on.

The list covers actions as well as edits: running a script that deletes cache keys or pushing to a branch that deploys is high-risk even when the diff is empty.

Rules:

- Project rules may add high-risk paths. They extend this list and never shorten it.
- Only the user can skip the red team for high-risk work. Never lower the level yourself.
- Documentation, comments, and added tests are not high-risk just because of their folder. Removing, skipping, or loosening tests or checks that protect high-risk code is.
- When unsure between two levels, choose the higher one.
- If the work grows or reaches the high-risk list midway, stop, say so, and move up a level.

## Step 2: Survey

Read the real code, configuration, and tests before planning. Separate what you **verified** (with `file:line` or command output) from what you **assume**. Turn every assumption that could break the plan into a check, or ask the user. Use the `brainstorm` skill when the goal itself is unclear.

## Step 3: Definition of Done

Write the DoD before the tasks. Each criterion needs a check and an expected result:

| # | Criterion | Check | Expected |
|---|-----------|-------|----------|
| 1 | Expired tokens are rejected | `npm test -- auth` | All pass, including the new expiry test |
| 2 | Existing sessions keep working | Log in on the old build, deploy to staging, reload | User stays signed in |

Avoid words such as "works", "correct", or "improved" without a measurement. Also list what is **out of scope**.

## Step 4: Write the plan

Save `{task-slug}.md` in the project root: 2-3 key words, lowercase, hyphenated, 30 characters at most ("e-commerce cart" -> `ecommerce-cart.md`). Use the layout in `references/plan-template.md`.

- Length follows the level. Medium usually fits on one page. Large is as long as the risk needs, without filler.
- Each task names its files, owner agent, dependencies, and verification.
- Large plans also give each risky step a rollback, and mark steps that cannot be undone.
- Name only the scripts and commands that apply to this project.
- Do not invent time estimates.

For **Medium**, reread the plan once against the request and the DoD, fix gaps, and go to Step 7.

## Step 5: Red team (Large)

Give an independent reviewer `references/red-team-brief.md` with the plan, the original request, and read access to the repository. Do not include your reasoning or confidence.

- The reviewer must be a fresh agent that did not write the plan, never a fork or continuation of the planning conversation. Prefer a model from a different provider when one is already available; ask before using a separate paid quota.
- It is read-only and tries to make the plan fail. Every finding needs evidence and a concrete failure scenario.
- "No serious problems found" is a valid result if it lists what was checked.
- If no independent agent is available, say so and let the user decide. Never present a self-review as a red team.

This is plan review, not security testing. Do not use `red-team-tactics` for it.

## Step 6: Revise the plan

Check each finding yourself, then record it in the plan:

| # | Severity | Finding and evidence | Decision | Change or reason |
|---|----------|----------------------|----------|------------------|

- **Fix** the plan, **accept** the risk with a reason, or **reject** the finding with evidence. Only the user can accept a Critical or High risk.
- Update the DoD when a finding shows it was incomplete.
- Run one round by default. Run a second, with a fresh reviewer, only if a Critical or High finding forced a material change. After two rounds, give any open disagreement to the user.

## Step 7: Approval

Show the level, the DoD, the main steps, the findings that changed the plan, and any open risks. Then stop and wait for explicit approval. Suggest `/create` for a new app, `/enhance` for an existing one, or `/orchestrate` for several specialists.

Approval covers the plan as shown. If the scope, DoD, or a risky step changes later, ask again.

## Closing the work

Whoever implements the plan finishes with these checks, at every level:

1. Run each DoD check and report the real result. Other checklists apply only where they fit the project and the level. Mark an item done only with evidence, and list anything not verified.
2. Compare the changed files **and the commands you ran** with the high-risk list and project paths. This is a backstop for the check in Step 1, not a replacement. If high-risk work went through as Small or Medium, it is **not done**: stop, tell the user what already happened, and run the full Large path. Ask before reverting, and do not accept a review of the finished change as a substitute for approval.

## Anti-patterns

| Wrong | Right |
|-------|-------|
| "Verify the component works" | "Run `npm run dev`, click Save, see the toast" |
| "Set up project" | "Run `npx create-next-app`" |
| Writing the DoD after the code | DoD first, then tasks |
| A red team for a label change | Small: short DoD, do it, check |
| Calling a one-line price rule change Small | Large: it is on the high-risk list |
| Dropping a finding silently | Record the decision and the reason |
