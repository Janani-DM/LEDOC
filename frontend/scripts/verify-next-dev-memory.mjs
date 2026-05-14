/**
 * Confirms installed Next.js still forks `next dev` with:
 * - optional NEXT_DISABLE_MEM_OVERRIDE (skip ~50% RAM max-old-space-size injection)
 * - ~50% total RAM → max-old-space-size when override is off
 *
 * Run: npm run verify:next-memory
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const nextDevJs = path.join(__dirname, "..", "node_modules", "next", "dist", "cli", "next-dev.js");

let exit = 0;

try {
  const src = fs.readFileSync(nextDevJs, "utf8");
  const hasMemOverrideGate = src.includes("NEXT_DISABLE_MEM_OVERRIDE");
  const hasHalfRam =
    /totalMemInMB\s*\*\s*0\.5|0\.5\s*\*\s*totalMemInMB|\*\s*0\.5\)/.test(src);
  const setsMaxOld = src.includes("max-old-space-size");

  console.log("File:", nextDevJs);
  console.log("");
  console.log("NEXT_DISABLE_MEM_OVERRIDE gate:", hasMemOverrideGate ? "FOUND (ok)" : "MISSING (fail)");
  console.log("~50% system RAM → heap ceiling:", hasHalfRam ? "FOUND (ok)" : "MISSING (fail)");
  console.log("Sets max-old-space-size:", setsMaxOld ? "FOUND (ok)" : "MISSING (fail)");

  if (!hasMemOverrideGate || !hasHalfRam || !setsMaxOld) {
    exit = 1;
    console.error("\nUpstream Next.js may have changed; re-read next/dist/cli/next-dev.js.");
  } else {
    console.log(
      "\nConclusion: stock `next dev` can inject a heap limit ~50% of RAM unless NEXT_DISABLE_MEM_OVERRIDE is set.",
    );
    console.log("Use `npm run dev` (this repo) to cap at 2048 MiB instead.");
  }
} catch (e) {
  console.error("Could not read next-dev.js — run `npm install` in frontend/.", e);
  exit = 1;
}

process.exit(exit);
