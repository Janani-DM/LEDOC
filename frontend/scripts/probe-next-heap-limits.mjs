/**
 * Probes whether `next dev` survives cold compile + GET / at given heap caps.
 * Run from frontend/: node scripts/probe-next-heap-limits.mjs
 */
import { spawn } from "node:child_process";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(__dirname, "..");
const PORT = 3099;
const LIMITS_MB = [2048, 1536, 1024, 768, 512];

const nextBin = path.join(root, "node_modules", "next", "dist", "bin", "next");

function fetchHome() {
  return new Promise((resolve, reject) => {
    const req = http.get(`http://127.0.0.1:${PORT}/`, (res) => {
      res.resume();
      res.on("end", () => resolve(res.statusCode));
    });
    req.on("error", reject);
    req.setTimeout(15000, () => {
      req.destroy();
      reject(new Error("fetch timeout"));
    });
  });
}

async function probe(heapMb, webpack) {
  const env = {
    ...process.env,
    NEXT_DISABLE_MEM_OVERRIDE: "1",
    NODE_OPTIONS: `--max-old-space-size=${heapMb}`,
    FORCE_COLOR: "0",
  };

  const argv = webpack
    ? [nextBin, "dev", "--disable-source-maps", "--webpack", "-p", String(PORT)]
    : [nextBin, "dev", "--disable-source-maps", "-p", String(PORT)];

  const child = spawn(process.execPath, argv, {
    cwd: root,
    env,
    stdio: ["ignore", "pipe", "pipe"],
    windowsHide: true,
  });

  let buf = "";
  const push = (d) => {
    buf += d.toString();
  };
  child.stdout.on("data", push);
  child.stderr.on("data", push);

  let settled = false;

  const finish = (out) => {
    if (settled) return;
    settled = true;
    try {
      child.kill("SIGTERM");
    } catch {
      /* ignore */
    }
    setTimeout(() => {
      try {
        child.kill("SIGKILL");
      } catch {
        /* ignore */
      }
    }, 1500);
    return out;
  };

  return await new Promise((resolve) => {
    const deadline = Date.now() + 95000;

    const iv = setInterval(async () => {
      if (settled) {
        clearInterval(iv);
        return;
      }
      if (/heap out of memory|JavaScript heap out of memory|Allocation failed/i.test(buf)) {
        clearInterval(iv);
        resolve(finish({ heapMb, webpack, ok: false, reason: "oom-pattern-in-log" }));
        return;
      }
      if (Date.now() > deadline) {
        clearInterval(iv);
        resolve(finish({ heapMb, webpack, ok: false, reason: "timeout-95s", tail: buf.slice(-500) }));
        return;
      }
      if (/Ready in|✓ Ready in/.test(buf)) {
        clearInterval(iv);
        await new Promise((r) => setTimeout(r, 600));
        try {
          const code = await fetchHome();
          resolve(finish({ heapMb, webpack, ok: true, httpStatus: code }));
        } catch (e) {
          resolve(finish({ heapMb, webpack, ok: false, reason: String(e?.message ?? e), tail: buf.slice(-400) }));
        }
      }
    }, 400);

    child.on("exit", (code, sig) => {
      if (settled) return;
      clearInterval(iv);
      if (/heap out of memory|JavaScript heap out of memory/i.test(buf)) {
        resolve(finish({ heapMb, webpack, ok: false, reason: "exit-after-oom", code, sig }));
      } else if (!/Ready in|✓ Ready in/.test(buf)) {
        resolve(finish({ heapMb, webpack, ok: false, reason: `exit-${code}-${sig}`, tail: buf.slice(-600) }));
      }
    });
  });
}

async function main() {
  console.log("Probe: lowest heap where cold start + GET / succeeds (cwd:", root + ")");
  const rows = [];
  for (const webpack of [false, true]) {
    const label = webpack ? "webpack" : "turbopack";
    console.log("\n---", label, "---");
    for (const heapMb of LIMITS_MB) {
      process.stdout.write(`  ${heapMb} MiB ... `);
      const r = await probe(heapMb, webpack);
      rows.push({ ...r, label });
      console.log(r.ok ? `OK HTTP ${r.httpStatus}` : `FAIL ${r.reason}`);
      await new Promise((r) => setTimeout(r, 2000));
    }
  }

  const ok = rows.filter((r) => r.ok);
  const minTurbo = Math.min(...ok.filter((r) => !r.webpack).map((r) => r.heapMb), Infinity);
  const minWp = Math.min(...ok.filter((r) => r.webpack).map((r) => r.heapMb), Infinity);
  console.log("\nLowest OK turbopack:", minTurbo === Infinity ? "none" : minTurbo + " MiB");
  console.log("Lowest OK webpack:", minWp === Infinity ? "none" : minWp + " MiB");
  console.log("Recommended dev cap: max(", minTurbo, ",", minWp, ") + headroom → use 1536 or 1024 if both passed at 1024");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
