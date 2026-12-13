// Record each platform stage without cached results or changes to playback speed.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const mode = process.argv[2] || "full";
assert.ok(["full", "teaser"].includes(mode));
const origin = process.env.BENCH_URL || "http://127.0.0.1:8005";
const output = resolve(dirname(fileURLToPath(import.meta.url)), "../../outputs/athleticism/video");
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ headless: true, channel: "chrome" });
const context = await browser.newContext({
  viewport: null,
  recordVideo: { dir: output, size: { width: 1920, height: 1080 } },
  acceptDownloads: true,
});
const page = await context.newPage(), errors = [], chapters = [];
// Include Chrome's window frame so its video capture retains the full viewport.
const inset = await page.evaluate(() => ({ width: outerWidth - innerWidth, height: outerHeight - innerHeight }));
await page.setViewportSize({ width: 1920, height: 1080 });
const cdp = await context.newCDPSession(page);
const { windowId } = await cdp.send("Browser.getWindowForTarget");
await cdp.send("Browser.setWindowBounds", {
  windowId, bounds: { width: 1920 + inset.width, height: 1080 + inset.height },
});
page.on("pageerror", error => errors.push(error.message));
const start = performance.now();
async function caption(text, seconds) {
  chapters.push({ seconds: (performance.now() - start) / 1000, text });
  await page.evaluate(text => { document.getElementById("capture-caption").textContent = text; }, text);
  await page.waitForTimeout(seconds * 1000);
}
async function clickForResponse(id, path) {
  const pending = page.waitForResponse(response => response.url().includes(path) && response.request().method() === "POST");
  await page.click(`#${id}`);
  const response = await pending;
  assert.ok(response.ok(), await response.text());
  const body = await response.json();
  await page.waitForFunction(() => document.querySelector(".lab-workspace").getAttribute("aria-busy") === "false");
  return body;
}
try {
  await page.goto(`${origin}/athleticism.html`);
  await page.waitForSelector("#check-fixture:not([disabled])");
  await page.addStyleTag({ content: `
    #capture-caption { position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
      width: max-content; max-width: 1500px; padding: 16px 30px; z-index: 20; pointer-events: none;
      color: #fffdf8; background: rgba(24,33,29,.96); border-radius: 6px;
      font: 600 ${mode === "full" ? 28 : 40}px/1.3 "Avenir Next",Arial,sans-serif; text-align: center; }
  ` });
  await page.evaluate(() => { const element = document.createElement("div"); element.id = "capture-caption"; document.body.append(element); });
  await caption("Does athleticism add information beyond draft position?", mode === "full" ? 8 : 3);
  if (mode === "full") {
    await page.locator("#plan-details summary").click();
    await page.locator("#plan-support").scrollIntoViewIfNeeded();
    await caption("Fix the question, population, baseline, and acceptance criteria before execution.", 8);
    await page.locator("#plan-details summary").click();
  }
  const fixture = await clickForResponse("check-fixture", "/fixture");
  assert.equal(fixture.players, 72);
  assert.ok(fixture.known_signal_detected && fixture.duplicate_rejected);
  await caption("Check known answers before real data enters the experiment.", mode === "full" ? 8 : 2);
  if (mode === "full") await caption("The loader rejects an injected duplicate instead of counting it twice.", 7);
  const prepared = await clickForResponse("build-cohort", "/prepare");
  assert.equal(prepared.cache_hit, false);
  assert.equal(await page.textContent("#cohort-n"), String(prepared.cohort.length));
  await caption(`${prepared.cohort.length} receivers enter the same comparison.`, mode === "full" ? 8 : 3);
  await page.screenshot({ path: resolve(output, `${mode}-cohort.png`) });
  if (mode === "full") {
    await page.locator('[data-panel="2"] summary').click();
    await page.locator("#cohort-contract").scrollIntoViewIfNeeded();
    await caption("The contract defines rookie routes, join keys, exclusions, and missing yards.", 9);
    await page.locator('[data-panel="2"] summary').click();
    await caption("Each prediction excludes one draft class from model fitting.", 6);
  }
  const report = await clickForResponse("run-models", "/run/");
  assert.equal(report.run_id, prepared.run_id);
  assert.equal(report.primary.n, prepared.cohort.length);
  assert.equal(report.cache_hit, false);
  assert.equal(report.human_review, "pending");
  assert.ok(report.primary.available, "The real cohort must support the planned comparison for this capture.");
  const percent = Math.abs(100 * report.primary.relative_improvement).toFixed(1);
  const direction = report.primary.relative_improvement >= 0 ? "falls" : "rises";
  assert.ok((await page.textContent("#model-summary")).includes(`${percent}%`));
  await caption(`Prediction error ${direction} by ${percent}% with vertical jump.`, mode === "full" ? 10 : 5);
  await page.screenshot({ path: resolve(output, `${mode}-models.png`) });
  if (mode === "full") {
    await caption("Check uncertainty and each excluded class before you accept the result.", 8);
  }
  await page.click("#review-evidence");
  const supported = report.primary.decision === "exploratory_support";
  await caption(supported ? "The result meets the exploratory criteria." : "The result does not meet the planned criteria.", mode === "full" ? 9 : 3);
  if (mode === "full") {
    const sensitivity = report.sensitivity;
    if (sensitivity.available) {
      const change = Math.abs(100 * sensitivity.relative_improvement).toFixed(1);
      await caption(`The stricter route threshold ${sensitivity.relative_improvement >= 0 ? "reduces" : "increases"} error by ${change}%.`, 7);
    } else {
      await caption(`The stricter threshold has ${sensitivity.n} eligible players. ${sensitivity.reason}`, 7);
    }
    await page.locator("#review-limits summary").click();
    await page.locator("#review-limit-list").scrollIntoViewIfNeeded();
    await caption("Quarterback play, route context, and incomplete coverage limit the claim.", 9);
    await page.locator("#review-limits summary").click();
  }
  const pending = page.waitForEvent("download");
  await page.click("#save-evidence");
  const download = await pending;
  const evidencePath = resolve(output, `${mode}-evidence.json`);
  await download.saveAs(evidencePath);
  const evidence = JSON.parse(await readFile(evidencePath, "utf8"));
  assert.deepEqual(evidence, report);
  await page.waitForSelector('[data-panel="5"]:not([hidden])');
  await caption("Keep the evidence. Repeat the experiment.", mode === "full" ? 8 : 3);
  if (mode === "full") await caption("Human review remains pending. This run does not measure general agent reliability.", 7);
  await page.screenshot({ path: resolve(output, `${mode}-evidence.png`) });
  assert.deepEqual(errors, []);
  const video = page.video();
  await context.close();
  const raw = await video.path();
  const file = resolve(output, `${mode}.mp4`);
  execFileSync("ffmpeg", ["-y", "-v", "error", "-i", raw, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", file]);
  const duration = Number(execFileSync("ffprobe", [
    "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", file,
  ], { encoding: "utf8" }).trim());
  const captionPixel = execFileSync("ffmpeg", [
    "-v", "error", "-ss", "1", "-i", file, "-vf", "format=rgb24,crop=1:1:960:1055",
    "-frames:v", "1", "-f", "rawvideo", "pipe:1",
  ]);
  assert.equal(captionPixel.length, 3);
  assert.ok([...captionPixel].every(value => value < 80), "The encoded video clips the caption area.");
  if (mode === "teaser") assert.ok(duration <= 30, `The teaser is ${duration} seconds.`);
  const receipt = {
    mode, run_id: report.run_id, fingerprint: report.fingerprint, duration_seconds: duration,
    file, sha256: createHash("sha256").update(await readFile(file)).digest("hex"),
    origin, cached_result: false, altered_playback_speed: false, caption_overlay: true,
    verified: ["Synthetic checks", "Rendered cohort count", "Rendered model change", "Downloaded evidence matches report",
      "No browser exceptions", "Complete caption area in the encoded video"],
    chapters, source_revision: report.manifest.git_revision,
  };
  await writeFile(resolve(output, `${mode}-receipt.json`), JSON.stringify(receipt, null, 2) + "\n");
  console.log(JSON.stringify(receipt, null, 2));
} finally {
  await browser.close();
}
