import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;
const MAX_DIMENSION = 1024;
const MIN_PNG_BYTES = 8 + 25 + 12; // signature + IHDR chunk + IEND chunk
const IEND_TAIL = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function checkPng(bytes: Buffer, source: string): { width: number; height: number } {
  if (bytes.length > MAX_BYTES) {
    fail(`${source} is ${bytes.length} bytes, over the ${MAX_BYTES} byte limit`);
  }
  if (bytes.length < MIN_PNG_BYTES) {
    fail(`${source} is too short to be a whole PNG (${bytes.length} bytes)`);
  }
  if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail(`${source} does not start with the PNG signature`);
  }
  const ihdrLength = bytes.readUInt32BE(8);
  const ihdrType = bytes.subarray(12, 16).toString("ascii");
  if (ihdrLength !== 13 || ihdrType !== "IHDR") {
    fail(`${source} has no valid IHDR chunk as its first chunk`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width < 1 || width > MAX_DIMENSION || height < 1 || height > MAX_DIMENSION) {
    fail(`${source} is ${width}x${height}, outside the 1..${MAX_DIMENSION} pixel limits`);
  }
  if (!bytes.subarray(bytes.length - 12).equals(IEND_TAIL)) {
    fail(`${source} does not end with a complete IEND chunk`);
  }
  return { width, height };
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  const outTarget = process.env.MAKEFUN_OUTPUT_DIR || "/output/entry.png";
  const destination = outTarget.endsWith(".png") ? outTarget : join(outTarget, "entry.png");

  let bytes: Buffer;
  try {
    bytes = readFileSync(source);
  } catch {
    fail(`cannot read ${source}`);
  }
  const { width, height } = checkPng(bytes, source);
  mkdirSync(dirname(resolve(destination)), { recursive: true });
  copyFileSync(source, destination);
  const written = readFileSync(destination);
  if (!written.equals(bytes)) {
    fail(`written file differs from ${source}`);
  }
  console.log(`wrote ${destination} (${width}x${height}, ${bytes.length} bytes)`);
}

main();
