// Capture real platform actions and retain the matching evidence.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { mkdir, mkdtemp, readFile, readdir, rename, rm, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const kind = process.argv[2] || "opportunity";
assert.ok(["opportunity", "interior", "pedigree", "turn", "pose"].includes(kind));
const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const output = resolve(root, "outputs/cases/video");
const origin = process.env.BENCH_URL || "http://127.0.0.1:8010";
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ headless: true, channel: "chrome" });
const capture = await mkdtemp(resolve(output, `.${kind}-capture-`));
const context = await browser.newContext({
  viewport: null, recordVideo: { dir: capture, size: { width: 1920, height: 1080 } }, acceptDownloads: true,
});
const page = await context.newPage(), errors = [], chapters = [];
const inset = await page.evaluate(() => ({ width: outerWidth - innerWidth, height: outerHeight - innerHeight }));
await page.setViewportSize({ width: 1920, height: 1080 });
const cdp = await context.newCDPSession(page);
const { windowId } = await cdp.send("Browser.getWindowForTarget");
await cdp.send("Browser.setWindowBounds", { windowId, bounds: { width: 1920 + inset.width, height: 1080 + inset.height } });
page.on("pageerror", error => errors.push(error.message));
const started = performance.now();
const seconds = () => (performance.now() - started) / 1000;
async function caption(label, text, hold = 7) {
  chapters.push({ label, seconds: seconds(), text });
  await page.evaluate(text => { document.getElementById("capture-caption").textContent = text; }, text);
  await page.waitForTimeout(hold * 1000);
}
async function action(id, suffix) {
  const pending = page.waitForResponse(response => response.url().includes(suffix) && response.request().method() === "POST", { timeout: 240000 });
  await page.locator(`#${id}`).click();
  const response = await pending;
  assert.ok(response.ok(), await response.text());
  return response.json();
}
async function saveDownload(selector, report) {
  const pending = page.waitForEvent("download");
  await page.locator(selector).click();
  const download = await pending;
  const path = resolve(capture, `${kind}-evidence.json`);
  await download.saveAs(path);
  assert.deepEqual(JSON.parse(await readFile(path, "utf8")), report);
}
try {
  await page.goto(kind === "turn" ? `${origin}/study.html` : `${origin}/case-lab.html?case=${kind}`);
  await page.addStyleTag({ content: `
    #capture-caption { position:fixed; bottom:20px; left:50%; transform:translateX(-50%); z-index:90;
      width:max-content; max-width:1560px; padding:18px 30px; background:rgba(24,33,29,.97); color:#fffdf8;
      border-radius:5px; text-align:center; font:600 32px/1.35 "Avenir Next",Arial,sans-serif; pointer-events:none; }
  ` });
  await page.evaluate(() => { const node = document.createElement("div"); node.id = "capture-caption"; document.body.append(node); });
  let report;
  if (kind === "turn") {
    await page.waitForSelector("#study-run:not([disabled])");
    await caption("plan", "Test whether turn speed adds information beyond forty time.", 8);
    report = await action("study-run", "/api/study/run");
    await page.waitForSelector("#study-report:not([hidden])");
    assert.equal(await page.textContent("#study-n"), String(report.primary.n));
    assert.equal(await page.textContent("#study-r"), report.primary.partial_correlation.r.toFixed(3));
    await caption("review", `${report.cache_hit ? "Saved calculation. " : ""}${report.primary.n} receivers enter both models. Check the uncertainty.`, 9);
    await page.screenshot({ path: resolve(capture, "turn-review.png") });
    await caption("limits", "The generic turn detector still needs football review.", 7);
    await saveDownload("#study-download", report);
    await caption("save", "Save the plan, source hashes, exclusions, and reproduction command.", 7);
  } else {
    await page.waitForSelector("#read-plan:not([disabled])");
    const question = await page.textContent("#question");
    await caption("plan", kind === "pose" ? "Synthetic lesson: can missing frames hide a movement peak?" : question, 8);
    await page.locator('[data-panel="0"] summary').click();
    await caption("contract", "Define the population, metric, join rules, and missing values before execution.", 7);
    await page.locator('[data-panel="0"] summary').click();
    await page.click("#read-plan");
    const fixture = await action("check", `/api/cases/${kind}/check`);
    assert.equal(fixture.passed, true);
    await page.waitForSelector("#continue:not([hidden])");
    await caption("check", "Test known answers and failure cases with fictional players.", 8);
    await page.click("#continue");
    await caption("execute", kind === "pose" ? "Use 24 fictional players. Keep all six versions of each repetition." :
      kind === "pedigree" ? "Check the source records before a performance model." :
        "Build the eligible cohort and apply the fixed analysis plan.", 7);
    report = await action("execute", `/api/cases/${kind}/run/`);
    await page.waitForSelector('[data-panel="3"]:not([hidden])');
    await page.waitForFunction(() => document.querySelector(".lab-workspace").getAttribute("aria-busy") === "false");
    assert.equal(report.cached_result, false);
    assert.equal(await page.textContent("#result-headline"), report.summary.headline);
    for (const [, value] of report.summary.metrics) {
      const rendered = typeof value === "number" ? value.toLocaleString("en-US") : value;
      assert.ok((await page.textContent("#metrics")).includes(rendered));
    }
    await caption("review", report.summary.headline, 10);
    if (kind === "pose") {
      await page.locator("#pose-example").scrollIntoViewIfNeeded();
      await caption("peak", "Blue shows the complete motion. Missing frames hide its peak.", 8);
      await caption("guard", "The guard rejects the incomplete window. It does not repair the missing motion.", 8);
    }
    await page.screenshot({ path: resolve(capture, `${kind}-review.png`) });
    await page.locator('[data-panel="3"] summary').click();
    await page.locator("#diagnostics").scrollIntoViewIfNeeded();
    await caption("inspect", "Keep the exclusions and source checks with the result.", 7);
    await page.locator('[data-panel="3"] summary').click();
    await page.click("#review");
    await saveDownload("#download", report);
    await caption("save", "Download the evidence. Keep human review separate from execution.", 8);
    await page.screenshot({ path: resolve(capture, `${kind}-evidence.png`) });
  }
  assert.deepEqual(errors, []);
  const video = page.video();
  await context.close();
  const raw = await video.path(), file = resolve(output, `${kind}.mp4`);
  const encoded = resolve(capture, `${kind}.mp4`);
  execFileSync("ffmpeg", ["-y", "-v", "error", "-i", raw, "-vf", "fps=25", "-c:v", "libx264",
    "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", encoded]);
  const duration = Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", encoded], { encoding: "utf8" }).trim());
  assert.ok(Number.isFinite(duration) && duration > 0);
  const pixel = execFileSync("ffmpeg", ["-v", "error", "-ss", String(chapters[0].seconds + 2), "-i", encoded,
    "-vf", "format=rgb24,crop=1:1:960:1050", "-frames:v", "1", "-f", "rawvideo", "pipe:1"]);
  assert.equal(pixel.length, 3);
  assert.ok([...pixel].every(value => value < 80), "The encoded video clips the caption area.");
  const assets = resolve(root, "src/bdb2027/web/static"), assetHashes = {};
  for (const name of (await readdir(assets)).filter(name => /\.(html|js|css)$/.test(name)).sort()) {
    assetHashes[name] = createHash("sha256").update(await readFile(resolve(assets, name))).digest("hex");
  }
  const receipt = {
    kind, file, duration_seconds: duration, origin, chapters,
    execution_id: report.execution_id || report.run_id, source_revision: report.manifest.git_revision,
    cached_result: report.cache_hit ?? report.cached_result ?? false,
    altered_playback_speed: false, caption_overlay: true, audio: false,
    sha256: createHash("sha256").update(await readFile(encoded)).digest("hex"),
    evidence_sha256: createHash("sha256").update(await readFile(resolve(capture, `${kind}-evidence.json`))).digest("hex"),
    recorder_sha256: createHash("sha256").update(await readFile(fileURLToPath(import.meta.url))).digest("hex"),
    assets_sha256: assetHashes,
    verified: ["Real platform button actions", "Rendered values match the response", "Downloaded evidence matches the response",
      "No browser exceptions", "Caption area remains inside the encoded frame"],
  };
  await writeFile(resolve(capture, `${kind}-receipt.json`), JSON.stringify(receipt, null, 2) + "\n");
  const timestamp = value => new Date(Math.round(value * 1000)).toISOString().slice(11, 23);
  const cues = chapters.map((chapter, index) =>
    `${timestamp(chapter.seconds)} --> ${timestamp(chapters[index + 1]?.seconds ?? duration)}\n${chapter.text}\n`);
  await writeFile(resolve(capture, `${kind}.vtt`), `WEBVTT\n\n${cues.join("\n")}`);
  for (const name of await readdir(capture)) await rename(resolve(capture, name), resolve(output, name));
  console.log(JSON.stringify({ kind, duration, execution_id: receipt.execution_id, file }));
} finally {
  await browser.close();
  await rm(capture, {recursive:true, force:true});
}
