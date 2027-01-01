---
name: create
description: "Build a new application from a natural language request: detect project type, choose the stack, plan, scaffold, and coordinate specialist agents."
when_to_use: "When creating a new application from scratch, selecting a tech stack, scaffolding a project, or when /create is invoked. NOT for changing an existing app; use enhance."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, Agent
version: 2.1.0
requires_agents: orchestrator, project-planner
requires_skills: plan-writing, design-spec, verify, brainstorm, preview
artifact_outputs: implementation-plan, changed-files, verification-report
---

# Create — New Application Builder

> Analyzes user's requests, determines tech stack, plans structure, and coordinates agents.

## Running /create

Treat any text typed after `/create` as the application request.

1. **Analyze.** If the type of application, basic features, or users are unclear, ask with the `brainstorm` skill. Use sensible defaults for the rest.
2. **Plan.** Use `project-planner` with the `plan-writing` skill to set the Definition of Done first, then pick the stack, structure, and tasks in `{task-slug}.md`. A new app is at least Medium. It is Large, with an independent red team, when it includes anything on the high-risk list in `plan-writing`, such as sign-in, payments, stored user data, deployment, or a public API.
3. **Get approval.** Do not scaffold or install anything until the user approves the revised plan.
4. **Design source of truth (UI projects only).** Create `DESIGN.md` with the `design-spec` skill before building UI. Skip for headless, CLI, or API-only projects.
5. **Build** with the matching specialists: schema, then API, then UI against the `DESIGN.md` tokens.
6. **Verify** every Definition of Done item with the `verify` skill, then start the `preview` skill and give the user the URL.

To change an existing application, use `/enhance` instead.

---

## 🎯 Selective Reading Rule

**Read ONLY files relevant to the request!** Check the content map, find what you need.

| File | Description | When to Read |
|------|-------------|--------------|
| `project-detection.md` | Keyword matrix, project type detection | Starting new project |
| `tech-stack.md` | 2026 default stack, alternatives | Choosing technologies |
| `agent-coordination.md` | Agent pipeline, execution order | Coordinating multi-agent work |
| `scaffolding.md` | Directory structure, core files | Creating project structure |
| `feature-building.md` | Feature analysis, error handling | Adding features to existing project |
| `templates/SKILL.md` | **Project templates** | Scaffolding new project |

---

## 📦 Templates (13)

Quick-start scaffolding for new projects. **Read the matching template only!**

| Template | Tech Stack | When to Use |
|----------|------------|-------------|
| [nextjs-fullstack](templates/nextjs-fullstack/TEMPLATE.md) | Next.js + Prisma | Full-stack web app |
| [nextjs-saas](templates/nextjs-saas/TEMPLATE.md) | Next.js + Stripe | SaaS product |
| [nextjs-static](templates/nextjs-static/TEMPLATE.md) | Next.js + Framer | Landing page |
| [nuxt-app](templates/nuxt-app/TEMPLATE.md) | Nuxt 4 + Pinia | Vue full-stack app |
| [express-api](templates/express-api/TEMPLATE.md) | Express + JWT | REST API |
| [python-fastapi](templates/python-fastapi/TEMPLATE.md) | FastAPI | Python API |
| [react-native-app](templates/react-native-app/TEMPLATE.md) | Expo + Zustand | Mobile app |
| [flutter-app](templates/flutter-app/TEMPLATE.md) | Flutter + Riverpod | Cross-platform mobile |
| [electron-desktop](templates/electron-desktop/TEMPLATE.md) | Electron + React | Desktop app |
| [chrome-extension](templates/chrome-extension/TEMPLATE.md) | Chrome MV3 | Browser extension |
| [cli-tool](templates/cli-tool/TEMPLATE.md) | Node.js + Commander | CLI app |
| [monorepo-turborepo](templates/monorepo-turborepo/TEMPLATE.md) | Turborepo + pnpm | Monorepo |
| [astro-static](templates/astro-static/TEMPLATE.md) | Astro + MDX | Blog / Documentation |

---

## 🔗 Related Agents

| Agent | Role |
|-------|------|
| `project-planner` | Task breakdown, dependency graph |
| `frontend-specialist` | UI components, pages |
| `backend-specialist` | API, business logic |
| `database-architect` | Schema, migrations |
| `devops-engineer` | Deployment, preview |

---

## Usage Example

```
User: "Make an Instagram clone with photo sharing and likes"

Create process:
1. Project type: Social Media App
2. Tech stack: Next.js + Prisma + Cloudinary + Clerk
3. Create plan:
   ├─ Database schema (users, posts, likes, follows)
   ├─ API routes (auth, posts, likes, follows)
   ├─ Pages (feed, profile, upload)
   └─ Components (PostCard, Feed, LikeButton)
4. Coordinate agents
5. Report progress
6. Start preview
```
