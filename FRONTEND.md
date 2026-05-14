# Le'Doc — frontend (Next.js + Tailwind + Clerk)

The app uses **Next.js 16** (App Router), **React 19**, **Tailwind CSS**, **Clerk** for auth, and **TypeScript**. Workspace pages call the FastAPI backend via `NEXT_PUBLIC_API_URL` and `lib/api.ts` (Bearer token from Clerk when signed in).

## NPM dependencies

| Package | Role |
|---------|------|
| `next` | App Router, bundling, dev server |
| `react`, `react-dom` | UI runtime |
| `@clerk/nextjs` | Sign-in/up, session, JWT for API calls |
| `tailwindcss`, `postcss`, `autoprefixer` | Styling pipeline |
| `typescript` | Typechecking (dev) |
| `@types/node`, `@types/react`, `@types/react-dom` | Types for TS (dev) |
| `eslint`, `eslint-config-next` | Lint (flat config, ESLint 9) |
| `cross-env` | Cross-platform env vars for `npm run dev` (heap cap) |

Optional UX libraries (e.g. `react-dropzone`) are not required for the current upload UI.

## Scripts

```bash
cd frontend
npm install
npm run verify:next-memory
npm run probe:heap           # cold-start heap smoke test (optional)
npm run dev                  # Turbopack + 1536 MiB heap cap + no source maps (default)
npm run dev:heap1024        # tighter 1024 MiB cap — validate HMR first
npm run dev:heap2048        # headroom if you hit OOM at 1536
npm run dev:webpack         # webpack — compare RSS vs Turbopack
npm run dev:stock           # upstream defaults (~50% RAM heap ceiling)
npm run dev:profile         # heap profiles → .next/heap-prof/
npm run dev:inspect         # chrome://inspect live heap
npm run build
npm run start
npm run typecheck           # tsc --noEmit
npm run lint                # eslint .
```

See **`frontend/DEV_MEMORY.md`** for why `npm run dev` differs from **`npm run dev:stock`** (upstream Next heap behaviour).

## Routes

| Path | Purpose |
|------|---------|
| `/` | Landing (hero, feature cards) |
| `/auth/sign-in`, `/auth/sign-up` | Clerk hosted UI |
| `/dashboard` | Documents list + API health strip |
| `/upload` | Upload flow |
| `/vault` | Vault document list |
| `/report/[id]` | Report view |

## Clerk and builds without keys

- **`NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` set:** `app/layout.tsx` wraps the app in **`ClerkProvider`** and shows **`SiteNavClerk`**. **`proxy.ts`** runs Clerk middleware when **`CLERK_SECRET_KEY`** is also set (protects `/dashboard`, `/upload`, `/vault`, `/report`).
- **Publishable key missing:** layout uses **`SiteNavPlain`** (setup hint). **`RequiresClerk`** on workspace/auth-heavy routes shows **`ConfigureClerkCard`** instead of mounting Clerk hooks — so **`npm run build`** and CI still succeed without secrets.

Full UX (sign-in, JWT-backed API calls) requires both Clerk keys in **`.env.local`**.

## Backend API alignment

Run the API from the repo **`backend`** folder (`uvicorn main:app --reload --host 0.0.0.0 --port 8000`). It exposes:

| Method | Path | Notes |
|--------|------|-------|
| GET | `/health` | Liveness; includes `auth_mode` |
| POST | `/upload` | Multipart file + form `document_type`; requires auth (see below) |
| GET | `/documents` | JSON `{ documents: [...] }` |
| GET | `/report/{report_id}` | Report JSON for owned document |
| POST | `/ask` | Body per `AskRequest` |
| DELETE | `/account/me` | Deletes user data |

**Auth**

- **Production:** Set backend `LEDOC_AUTH_MODE=clerk` (default). The frontend sends **`Authorization: Bearer <Clerk JWT>`** via `authorizedFetch` when the user is signed in.
- **Local without Clerk on the API:** Set backend `LEDOC_AUTH_MODE=dev` and optionally `DEV_CLERK_SUB` / `DEV_USER_EMAIL`. The API accepts requests **without** a Bearer token and maps them to that fixed user. Do **not** deploy `dev` auth to production.

**CORS:** Backend reads `CORS_ORIGINS` (comma-separated). Default in `main.py` includes `http://localhost:3000` for Next.js.

## Environment

Copy **`frontend/.env.example`** to **`.env.local`** — never commit real secrets.

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_API_URL` | FastAPI root URL (e.g. `http://localhost:8000`) |
| `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` | Clerk publishable key (browser) |
| `CLERK_SECRET_KEY` | Clerk secret (server + **`proxy.ts`** protection when both keys set) |

## Dev memory (Node RSS spikes)

Next.js **forks** the dev server and normally assigns **`--max-old-space-size` ≈ 50% of physical RAM** if unset (`NEXT_DISABLE_MEM_OVERRIDE`). **`npm run dev`** uses **`NEXT_DISABLE_MEM_OVERRIDE=1`**, **`--max-old-space-size=1536`**, **`--disable-source-maps`**, plus **`next.config.mjs`** knobs (`cacheMaxMemorySize`, `experimental.turbopackMemoryLimit`, tighter **`onDemandEntries`**). **`frontend/DEV_MEMORY.md`** has probe results (`npm run probe:heap`), profiler commands, and **VS Code** watcher limits (**.vscode/settings.json** at repo root).

## Folder layout

```
ledoc/
  .vscode/settings.json     # TS server RAM + watcher excludes (Cursor/VS Code)
frontend/
  app/                      # App Router pages, layout, globals.css
  components/               # UI (nav, hero, DocList, UploadForm, RequiresClerk, …)
  lib/                      # Shared helpers (e.g. api.ts)
  proxy.ts                  # Next.js 16 Clerk middleware (see Clerk docs)
  DEV_MEMORY.md             # Node/Turbopack memory tuning notes
  tailwind.config.ts
  postcss.config.mjs
  eslint.config.mjs
  next.config.mjs
  tsconfig.json
  package.json
```

Key docs: [Clerk Next.js](https://clerk.com/docs/quickstarts/nextjs).
