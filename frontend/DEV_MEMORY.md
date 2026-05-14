# Next.js dev — Node memory (RSS vs heap)

This project’s **`package.json` dependency surface is tiny** (~335 MiB `node_modules` on disk, Next 16 + React 19 only). Observing **~6 GB RSS for “node” during dev** is therefore unlikely to come from **fat transitive NPM deps alone**. Separate likely contributors:

---

## 1. Root cause found in Next.js CLI (not hypothetical)

`next dev` **forks** a child (`NODE_OPTIONS` with **`NEXT_PRIVATE_WORKER`**) and **unless you override memory**, applies:

- **`NEXT_DISABLE_MEM_OVERRIDE`** absent → Next injects **`--max-old-space-size ≈ floor(total RAM_MB × 0.5)`** into fork `NODE_OPTIONS` (`next/dist/cli/next-dev.js`).
- So **12 GB RAM → ~6 GB heap ceiling**. RSS often trails far below the cap but **Task Manager “Committed” / allocator reservations + fragmentation** can look alarming **without being an application leak**.
- **`--disable-source-maps`** absent → Next enables **`--enable-source-maps`** on that fork (`same file`). Source-map bookkeeping increases retained Graph snapshots **during debugging and stack decoding**.

**Verdict:** A single **`next dev` fork targeting half your RAM** plus Turbopack + watcher bookkeeping explains **multi‑GB “node.exe” without importing suspicious NPM extras**.

**Automated check (this repo):** `npm run verify:next-memory` scans `node_modules/next/dist/cli/next-dev.js` for `NEXT_DISABLE_MEM_OVERRIDE` and the **×0.5 RAM** heuristic.

---

## 2. Classification checklist for _your_ machine

| Symptom | Likely classification |
|--------|----------------------|
| Steady ~4–8 GB on laptop with **12–16 GB** RAM right after `next dev` | **Expected framework behaviour** + Next heap ceiling (`×0.5` RAM). |
| **RSS climbs hourly/daily** without restarts while idle | Suspect **leak or watcher buildup** → profile heap (section 5). |
| **Several node.exe** sum to ~6 GB | **Multiple processes**: Cursor/electron TS server, ESLint/Prettier daemons, `next`, Turbopack child processes — **add RSS separately**. |
| Huge **`frontend/.next/cache`** on disk | **Disk**, not RAM unless Turbopack constantly reloads cache blobs — flush `.next` occasionally (section 8). |

---

## 3. Repo-specific checklist

### Oversized dependency graph — **ruled out**

Direct deps are **`next`, `react`, `react-dom`** (+ typings). No accidental **`moment` chains**, duplicated babel presets, etc.

### Turbopack vs webpack — **trade-offs**

| Mode | Notes |
|------|--------|
| **Default (`next dev`, Turbopack)** | Fast incremental graphs; Rust + JS orchestration; can spike RAM during cold compile. |
| **`next dev --webpack`** (`npm run dev:webpack`) | Fallback pipeline — sometimes lower peak RSS at expense of slower rebuilds — **try if Turbopack feels hungry**. |

### Watch mode / HMR — **bounded churn**

Changing files triggers retained compilation shards until GC runs — normal **retention spikes**, not always leaks.

### Source-map overhead — **material**

Disabling **`--disable-source-maps`** reduces allocator churn **inside Node fork**. Prefer **`npm run dev`** preset unless stepping Node breakpoints (section 5).

### Unbounded caches — **mostly `.next/`**

| Location | Action |
|----------|--------|
| `frontend/.next/` | Safe delete → **`npm run dev`** rebuilds (cold spike once). |
| `**/node_modules/.cache` | Rare without tooling — purge only if CLUI tooling added later |

### Parallelism — **`next build` more than dev**

Production **`next build`** uses worker pools (`Collecting page data using N workers`). **Dev** is dominated by fork heap ceiling — **`NEXT_PRIVATE_*`** internals rarely tunable without forking Next.

### Package leaks — **N/A at current versions**

No long-lived native addons (`sharp`, `canvas`) — fewer JNI/WASM leaks than heavier stacks.

---

## 4. Fixes prioritized by impact (applied defaults)

| Priority | Change | Effect |
|---------|--------|--------|
| **P0** | **`NEXT_DISABLE_MEM_OVERRIDE=1`** + **`NODE_OPTIONS=--max-old-space-size=1536`** on **`npm run dev`** (`cross-env`) | Stops Next assigning **50% RAM ceiling**. Targets **~1.5 GiB heap cap** (see section 4b probe). |
| **P0b** | **`npm run dev:heap1024`** / **`dev:heap2048`** | Aggressive **1 GiB** vs safer **2 GiB** heap ceilings after you validate locally. |
| **P1** | **`next dev --disable-source-maps`** | Lower retained maps / fewer decode buffers in fork. |
| **P2** | **`next.config.mjs`**: `cacheMaxMemorySize` **25 MiB**, `experimental.turbopackMemoryLimit` **~1.3 GiB**, tighter **`onDemandEntries`** | Less dev-time caching / Turbopack hinting without disabling filesystem cache. |
| **P3** | **`tsconfig.json`**: narrow **`include`** to `app/` + `lib/` + Next types; **`exclude`** `.next/cache` | Fewer files for **`tsc`/IDE** (orthogonal to `next dev` RSS). |
| **P4** | **`.vscode/settings.json`**: `typescript.tsserver.maxTsServerMemory` **1536**, **`files.watcherExclude`** | Caps editor TS server + reduces FS watchers on `.next` / `node_modules`. |
| **P5** | **`npm run dev:webpack`** if Turbopack RSS spikes | Empirical A/B. |

**Note:** **`--max-old-space-size` caps V8’s JS heap**, not **total RSS**. Turbopack (Rust) + native addons live **outside** that number — **RSS can exceed ~1.5 GiB** even when heap cap is **1536 MiB**.

### 4b. Automated heap-floor probe (cold start only)

Run **`npm run probe:heap`** (`scripts/probe-next-heap-limits.mjs`): starts **`next dev`** at **2048 → 512 MiB** for **Turbopack** and **webpack**, waits for **Ready**, **`GET /`**, exits.

**Recorded run on this repo (minimal pages, no HMR stress):** every step **2048…512 MiB** returned **HTTP 200** for **both** bundlers.

So **512 MiB is not an immediate hard-OOM** for this skeleton — still **not recommended as default**: real apps + **HMR bursts** need **headroom**. **`npm run dev`** defaults to **1536 MiB**; try **`dev:heap1024`** if you validate stability.

**Idle RSS / HMR / rebuild latency** are **not** captured by the probe — compare **`npm run dev`**, **`npm run dev:webpack`**, **`npm run dev:stock`** manually: note **`Get-Process`** Working Set on the **`node`** PID tied to port **3000**, then save a page **20×** and re-sample.

---

## 5. Profiling — locate leaks vs ceilings

### A. Confirm heap ceiling vs RSS (PowerShell)

```powershell
# While dev server runs — replace PID with node child from Task Manager
Get-Process -Id <PID> | Select-Object Name,@{n='WS_MB';e={[math]::Round($_.WorkingSet64/1MB)}},@{n='PM_MB';e={[math]::Round($_.PagedMemorySize64/1MB)}}
```

Compare **`WS_MB`** (working set) with **`NODE_OPTIONS`** cap.

### B. `--trace-gc` (stderr noisy)

```powershell
cd frontend
$env:NEXT_DISABLE_MEM_OVERRIDE='1'
$env:NODE_OPTIONS='--max-old-space-size=4096 --trace-gc'
npx next dev
```

Watch **GC pause frequency** — rising baseline between GC cycles hints retention.

### C. Chrome DevTools heap snapshot (best for leaks)

```powershell
npm run dev:inspect
```

Open **`chrome://inspect` → inspect → Memory → Take heap snapshot** twice after idle + after hammering HMR. Diff **retainers** for **`CompiledModule`**, **`Map`**, **`system / Context`**.

### D. Built-in heap profile

```powershell
$env:NODE_OPTIONS='--heap-prof'
npm run dev:stock
# generates *.heapprofile — load in Chrome DevTools → Memory
```

### E. VS Code / Cursor TypeScript server

If **`tsserver`**/`eslint` processes dominate RAM, narrow **`files.watcherExclude`** / **`typescript.tsserver.maxTsServerMemory`** — orthogonal to Next dev fork.

This repo ships **`.vscode/settings.json`** with **`typescript.tsserver.maxTsServerMemory`: 1536** and watcher excludes for **`node_modules`** / **`.next`**.

---

## 6. Scripts reference

| Script | Bundler | Heap ceiling | Source maps | Notes |
|--------|---------|--------------|-------------|-------|
| **`npm run dev`** | Turbopack | **1536 MiB** | Off | Default lean preset |
| **`npm run dev:heap1024`** | Turbopack | **1024 MiB** | Off | Try after manual HMR validation |
| **`npm run dev:heap2048`** | Turbopack | **2048 MiB** | Off | Safer if OOM at 1536 |
| **`npm run dev:webpack`** | Webpack | **1536 MiB** | Off | Compare RSS vs Turbopack |
| **`npm run dev:stock`** | Turbopack | **~50% system RAM** (Next-injected) | On | Reproduces stock Next behaviour |
| **`npm run dev:profile`** | Turbopack | **1536 MiB** | Off | **`--heap-prof`** → **`.next/heap-prof/`** |
| **`npm run dev:inspect`** | Turbopack | **1536 MiB** | Off | **`--inspect`** |
| **`npm run probe:heap`** | — | — | — | Cold-start heap smoke test |
| **`npm run verify:next-memory`** | — | — | — | Confirms Next CLI 50% heuristic |

---

## 7. When to escalate (possible real leak)

Investigate if **after hours idle**:

1. RSS **monotonically climbs** beyond heap cap (unlikely — OS caps).
2. **Heap Used** in inspector **never drops** after forced GC — retain paths show **detached React roots**, **event listeners**, **timers**, **global caches**.

This skeleton app has **no client singleton caches** — leaks would likely come from **future libraries** (analytics, charts, PDF viewers).

---

## 8. Quick reset drill

```powershell
cd frontend
Remove-Item -Recurse -Force .next -ErrorAction SilentlyContinue
npm run dev
```

If RSS drops dramatically post-reset → **cache/HMR accumulation**, not baseline leak.
