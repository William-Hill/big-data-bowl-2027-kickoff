// Record the real Bench interaction and retain its run identifier.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdir, mkdtemp, readFile, rename, rm, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const origin = process.env.BENCH_URL || "http://127.0.0.1:8003";
const output = resolve(dirname(fileURLToPath(import.meta.url)), "../../outputs/workshop");
await mkdir(output, { recursive: true });
const response = await fetch(`${origin}/api/study/run`, { method: "POST", signal: AbortSignal.timeout(240000) });
assert.ok(response.ok, await response.clone().text());
const report = await response.json();
const browser = await chromium.launch({ headless: true, channel: "chrome" });
const context = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  recordVideo: { dir: output, size: { width: 1920, height: 1080 } },
  acceptDownloads: true,
});
const page = await context.newPage();
const errors = [];
page.on("pageerror", error => errors.push(error.message));
try {
  await page.goto(`${origin}/study.html`);
  await page.waitForSelector("#study-run:not([disabled])");
  await page.waitForTimeout(2500);
  const resultResponse = page.waitForResponse(response => response.url().endsWith("/api/study/run") && response.request().method() === "POST");
  await page.click("#study-run");
  const result = await (await resultResponse).json();
  assert.equal(result.run_id, report.run_id);
  await page.waitForSelector("#study-report:not([hidden])");
  assert.equal(await page.textContent("#study-n"), String(report.primary.n));
  assert.equal(await page.textContent("#study-r"), report.primary.partial_correlation.r.toFixed(3));
  await page.screenshot({ path: resolve(output, "study-result.png") });
  await page.waitForTimeout(6500);
  await page.locator("#study-phase").scrollIntoViewIfNeeded();
  await page.screenshot({ path: resolve(output, "study-phase.png") });
  await page.waitForTimeout(5500);
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: "instant" }));
  const downloadPromise = page.waitForEvent("download");
  await page.click("#study-download");
  const download = await downloadPromise;
  const downloadPath = resolve(output, "browser-evidence.json");
  await download.saveAs(downloadPath);
  const downloaded = JSON.parse(await readFile(downloadPath, "utf8"));
  assert.deepEqual(downloaded.primary, report.primary);
  await page.waitForTimeout(4000);
  assert.deepEqual(errors, []);
  const video = page.video();
  await context.close();
  const recording = await video.path();
  const mp4 = resolve(output, "demo.mp4");
  const temporary = await mkdtemp(resolve(output, ".encode-"));
  try {
    const encoded = resolve(temporary, "demo.mp4");
    execFileSync("ffmpeg", ["-y", "-v", "error", "-i", recording, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", encoded]);
    const duration = Number(execFileSync("ffprobe", [
      "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", encoded,
    ], { encoding: "utf8" }).trim());
    assert.ok(Number.isFinite(duration) && duration > 0 && duration <= 30, `Recording is ${duration} seconds; shorten the capture.`);
    const receipt = {
      run_id: report.run_id, duration_seconds: duration, origin,
      sha256: createHash("sha256").update(await readFile(encoded)).digest("hex"),
      view: "/study.html", cached_run: true,
      verified: ["Rendered cohort and partial correlation", "Downloaded report matches calculation", "No browser exceptions"],
      file: mp4,
    };
    const receiptPath = resolve(temporary, "video-receipt.json");
    await writeFile(receiptPath, JSON.stringify(receipt, null, 2));
    await rename(encoded, mp4);
    await rename(receiptPath, resolve(output, "video-receipt.json"));
    console.log(JSON.stringify(receipt, null, 2));
  } finally {
    await rm(temporary, { recursive: true, force: true });
  }
} finally {
  await browser.close();
}
