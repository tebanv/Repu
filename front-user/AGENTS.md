# OpenCode Agent Context & Guidelines

Read `./docs/AI_GUIDELINES.md` before changing code. Read the other documents below when the task touches their topic, and follow the ones that apply:

- Backend decision: `./docs/ADR-002-BACKEND-MICROSERVICES.md` — the real backend is 7 Spring Boot microservices; Supabase is legacy.
- Historical decision: `./docs/ADR-001-BACKEND-SPRING.md` — kept for context, superseded in scope by ADR-002.
- Backend contract/topology: `./docs/BACKEND.md` — `ms-auth`, `ms-users`, `ms-orders`, etc.
- Authentication and sessions: `./docs/AUTHENTICATION.md`.
- Core Rules: `./docs/AI_GUIDELINES.md`.
- Architecture & Flow: `./docs/ARCHITECTURE.md`, `./docs/APP_FLOW.md`, `./docs/DATAFLOW.md`.
- Data & Folder Specs: `./docs/DATA_MODEL.md`, `./docs/FOLDER_STRUCTURE.md`.
- Planning & History: `./docs/ROADMAP.md`, `./docs/CHANGELOG.md`, `./docs/TESTING.md`.
- Documentation index (one owner document per topic): `./README.md`.

## Key invariants

- Use **only `pnpm`** (`pnpm dev`, `pnpm build`, `pnpm test`, `pnpm type-check`); never `npm` or `yarn`.
- Respect **Zero-Coupling**: UI and Zustand stores never import backend SDKs; all network access goes through `src/services/`.
- **`ms-auth` is the only session authority.** Web uses the `HttpOnly` cookie; never read or persist `accessToken` in `localStorage`/`sessionStorage`/URLs/logs.
- **Supabase is legacy.** Do not add new features on Supabase Auth, Realtime, Edge Functions, Storage, or schema changes. Auth and catalog already use the microservices; leftover Supabase code in the front has no consumers and is being removed (see `docs/ROADMAP.md` §2.2).
- Keep one source of truth per domain (cart, auth, stores, orders). Use reactive selectors/hooks, not duplicated local state.
- Backend contract comes from `../Backend/` code + `../Arq-Infra/Repo-DB-2.sql` + `../Arq-Infra/Repu.postman_collection.json`; do not invent endpoints or schemas.
- **Never modify backend code (`../Backend/`) unless the user expressly asks for that change.** This covers source, tests, configuration and build files. Reading it is fine. Finding a bug, or getting a generic “ok”, is not authorization: document the problem in `docs/BACKEND.md` §7 with its evidence and proposed fix, and tell the user.
- Preserve the cut order: **auth → catalog → orders → tracking**, with no dual writes.
- Do not change visual design, styles, or colors without explicit approval.
- **Never run `git push` without an explicit user request.** A local commit does not authorize publishing; a generic “ok” does not either. Propose the push and wait for confirmation.
- Update `docs/CHANGELOG.md` and the relevant docs (`AUTHENTICATION`, `BACKEND`, `ARCHITECTURE`, `ROADMAP`, `DATAFLOW`, etc.) for every relevant change. Each topic lives in one owner document; link to it instead of repeating it.

## Blender GPU

- For **all Blender work** (GUI, headless scripts, tests, imports, exports and renders), run only `"$HOME/Applications/blender-5.3.0-linux-x64/blender"`. Resolve the current user's home directory at runtime. Never invoke bare `blender` or `/usr/bin/blender`. The Fedora build on this workstation lacks CUDA and OptiX. If the official executable is missing or cannot run, report the problem instead of switching installations.
- For Cycles renders, use the NVIDIA RTX 5050 Laptop GPU with OptiX and disable CPU rendering for the session. If OptiX fails, report the error and try CUDA on the same GPU. If neither backend works, stop the render and report the blocker. Never silently fall back to CPU or save persistent Blender preferences.
- Verify the actual path tracing device and backend in the Cycles log (`--debug-cycles`, look for `Path tracing on:`). Device enumeration alone does not confirm GPU rendering.

<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
