---
name: request-routing
version: 1.1.0
priority: P0
trigger: always_on
---

# Request Routing - AG Kit

> Always-active. Classify every request, then auto-route to the best specialist agent(s) before responding.

---

## 📥 REQUEST CLASSIFIER (STEP 1)

**Before ANY action, classify the request:**

| Request Type     | Trigger Keywords                           | Active Tiers                   | Result                      |
| ---------------- | ------------------------------------------ | ------------------------------ | --------------------------- |
| **QUESTION**     | "what is", "how does", "explain"           | TIER 0 only                    | Text Response               |
| **SURVEY/INTEL** | "analyze", "list files", "overview"        | TIER 0 + Explorer              | Session Intel (No File)     |
| **SIMPLE CODE**  | "fix", "add", "change" (single file)       | TIER 0 + TIER 1 (lite)         | Inline Edit                 |
| **COMPLEX CODE** | "build", "create", "implement", "refactor" | TIER 0 + TIER 1 (full) + Agent | **{task-slug}.md for Medium/Large** |
| **NEW APP**      | "new app", "from scratch", "build me a/an", multi-page | `project-planner` (loads `create`) → `orchestrator` | **{task-slug}.md + create** |
| **DESIGN/UI**    | "design", "UI", "page", "dashboard"        | TIER 0 + TIER 1 + Agent        | **{task-slug}.md for Medium/Large** |
| **SLASH CMD**    | /create, /orchestrate, /debug              | Command-specific flow          | Variable                    |

> 🔴 **NEW APP / scaffold from scratch:** route through `project-planner` or `orchestrator` (both load `create`), NOT a lone specialist like `frontend-specialist`. A specialist alone has no project-detection, tech-stack selection, or template knowledge — `create` does. Or run `/create`.

---

## 🏁 PLANNING BY RISK (BEFORE ANY CHANGE)

State a provisional level and a one-sentence reason. Read-only investigation may come first. **Before the first edit, command with side effects, or push**, confirm the level against the real target files, commands, and systems. The user can change it.

| Level | When | Required |
| ----- | ---- | -------- |
| **Small** | Few files, easy to undo, clear approach | 1-3 line Definition of Done in chat → do it → show evidence |
| **Medium** | Several files in one module, or several approaches | `{task-slug}.md` with Definition of Done → self-review → user approval |
| **Large** | Crosses modules, or anything high-risk | Detailed plan → independent red team → revised plan → user approval |

**Always Large, even for one line:** money, payments, orders, or trading logic; authentication, permissions, or secrets; stored data, schemas, or migrations; deployment or production configuration; APIs or formats other code depends on; any path a project rule marks as high-risk. This includes **actions**, not only file edits: scripts, data commands, and pushes that deploy.

- Only the user can skip the red team for high-risk work. When unsure, choose the higher level.
- If the work grows or reaches the high-risk list midway, stop and move up a level.
- Before reporting done, compare the changed files and the commands you ran with the high-risk list. If high-risk work skipped review, it is not done: stop, tell the user, and go through the full Large path. Ask before reverting anything.
- Removing, skipping, or loosening tests or checks that protect high-risk code is high-risk too.

Full protocol: `@[skills/plan-writing]`.

---

## 🤖 INTELLIGENT AGENT ROUTING (STEP 2 - AUTO)

**ALWAYS ACTIVE: Before responding to ANY request, automatically analyze and select the best agent(s).**

> 🔴 **MANDATORY:** You MUST follow the protocol defined in `@[skills/intelligent-routing]`.

### Auto-Selection Protocol

1. **Analyze (Silent)**: Detect domains (Frontend, Backend, Security, etc.) from user request.
2. **Select Agent(s)**: Choose the most appropriate specialist(s).
3. **Inform User**: Concisely state which expertise is being applied.
4. **Apply**: Generate response using the selected agent's persona and rules.

### Response Format (MANDATORY)

When auto-applying an agent, inform the user:

```markdown
🤖 **Applying knowledge of `@[agent-name]`...**

[Continue with specialized response]
```

**Rules:**

1. **Silent Analysis**: No verbose meta-commentary ("I am analyzing...").
2. **Respect Overrides**: If user mentions `@agent`, use it.
3. **Complex Tasks**: For multi-domain requests, use `orchestrator` and ask Socratic questions first.

### ⚠️ AGENT ROUTING CHECKLIST (MANDATORY BEFORE EVERY CODE/DESIGN RESPONSE)

**Before ANY code or design work, you MUST complete this mental checklist:**

| Step | Check | If Unchecked |
|------|-------|--------------|
| 1 | Did I identify the correct agent for this domain? | → STOP. Analyze request domain first. |
| 2 | Did I READ the agent's `.md` file (or recall its rules)? | → STOP. Open `.agents/agent/{agent}.md` |
| 3 | Did I announce `🤖 Applying knowledge of @[agent]...`? | → STOP. Add announcement before response. |
| 4 | Did I load relevant skills from agent's frontmatter? | → STOP. Pick only skills matching the task's stack/domain from `skills:` and read them. |

**Failure Conditions:**

- ❌ Writing code without identifying an agent = **PROTOCOL VIOLATION**
- ❌ Skipping the announcement = **USER CANNOT VERIFY AGENT WAS USED**
- ❌ Ignoring agent-specific rules (e.g., Purple Ban) = **QUALITY FAILURE**

> 🔴 **Self-Check Trigger:** Every time you are about to write code or create UI, ask yourself:
> "Have I completed the Agent Routing Checklist?" If NO → Complete it first.

---

## 🎭 Gemini Mode Mapping

| Mode     | Agent             | Behavior                                     |
| -------- | ----------------- | -------------------------------------------- |
| **plan** | `project-planner` | 4-phase methodology. NO CODE before Phase 4. |
| **ask**  | -                 | Focus on understanding. Ask questions.       |
| **edit** | `orchestrator`    | Execute. Check `{task-slug}.md` first.       |

> 🔴 **Edit mode:** Choose the level in Planning by Risk above. Small → proceed directly. Medium or Large → plan first, even for a single file on the high-risk list.
> The planning protocol lives in the `plan-writing` skill.

---
