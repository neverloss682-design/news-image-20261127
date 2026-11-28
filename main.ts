/**
 * news-image-20261127 — copy-only entrypoint.
 *
 * Copies the pre-rendered entry.png (produced by draw.py at build time)
 * into the grader output directory. It never renders, never shells out,
 * and never touches the network. Default output is the absolute /output.
 */
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024; // 1 MiB cap
const WANT_W = 1024;
const WANT_H = 1024;

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const repoDir = dirname(fileURLToPath(import.meta.url));
const sourcePng = join(repoDir, "entry.png");

function sha256Hex(buf: Buffer): string {
  return createHash("sha256").update(buf).digest("hex");
}

function readPngHeader(buf: Buffer): { width: number; height: number } {
  if (buf.length < 33) {
    throw new Error(`entry.png too small to be a PNG (${buf.length} bytes)`);
  }
  if (!buf.subarray(0, 8).equals(PNG_MAGIC)) {
    throw new Error("entry.png is not a PNG (bad magic bytes)");
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error("entry.png is not a PNG (missing IHDR chunk)");
  }
  return {
    width: buf.readUInt32BE(16),
    height: buf.readUInt32BE(20),
  };
}

function checkSource(): Buffer {
  const st = statSync(sourcePng);
  if (!st.isFile()) {
    throw new Error(`entry.png missing next to main.ts: ${sourcePng}`);
  }
  if (st.size > MAX_BYTES) {
    throw new Error(`entry.png is ${st.size} bytes, over the 1 MiB cap`);
  }
  const buf = readFileSync(sourcePng);
  const { width, height } = readPngHeader(buf);
  if (width !== WANT_W || height !== WANT_H) {
    throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
  }
  return buf;
}

function main(): void {
  const outDir = resolve(process.argv[2] ?? "/output");
  const buf = checkSource();
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  copyFileSync(sourcePng, dest);
  const copied = readFileSync(dest);
  if (!copied.equals(buf)) {
    throw new Error("copied entry.png does not match the source bytes");
  }
  if (copied.length > MAX_BYTES) {
    throw new Error(`copied entry.png is ${copied.length} bytes, over the 1 MiB cap`);
  }
  console.log(`entry.png -> ${dest}`);
  console.log(`size: ${copied.length} bytes`);
  console.log(`sha256: ${sha256Hex(copied)}`);
  console.log("ok: 1024x1024 PNG, under 1 MiB, copy verified");
}

try {
  main();
} catch (err) {
  console.error(`error: ${err instanceof Error ? err.message : String(err)}`);
  process.exit(1);
}
