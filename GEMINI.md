# LifeLog Archive Project Instructions

## 1. Project Overview & Authoritative Docs
- **Product**: LifeLog Archive (date-centric life logging platform with selective public blog exposure and future AI semantic search).
- **Reference Docs**:
  - Product requirements: `ai_docs/PRD.md`
  - Architecture decisions: `ai_docs/ADR.md`
  - Execution roadmap: `ai_docs/project_execution_roadmap.md`

## 2. Session Continuity
- At the start of a new session, read `ai_docs/active_state.md` (if non-empty) to resume ongoing work context, current phase, and pending next steps.

## 3. Core Non-Negotiable Guardrails
- **No Direct Implementation Without Approval**: Do not write or modify implementation code without explicit user instruction; otherwise provide architecture review and planning only.
- **Repository Pattern Mandate**: Business logic (`services/`) must access persistence (DB, local filesystem, S3) exclusively through abstract interfaces (`repositories/`), never directly.
- **Multi-Tenancy Guard**: Every schema, query, and DTO must include `user_id` scoping from the start.
- **Security & Environment**: Never hardcode secret keys or DB connection strings; always inject via `.env`.
- **Detailed Stack Rules**: Consult `.agents/rules/code_guide_rail.md` whenever planning, creating, modifying, or refactoring code across Backend (FastAPI), Android (Jetpack Compose), or Web (React/Vite).

