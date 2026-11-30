// Captures prototype/index.html frame by frame and pipes PNG frames into FFmpeg.
//   node capture.mjs                         -> ../out/bdb2027-short-draft.mp4 (30 fps, silent)
//   node capture.mjs --fps 60 --out FILE      -> custom frame rate or output path
//   node capture.mjs --stills 0.6,4,9.5       -> PNG stills in ../out/stills/
//   node capture.mjs --luma lu.ma/your-event  -> CTA label
//   node capture.mjs --cut feature            -> 36 s public-facts cut (../out/bdb2027-feature-draft.mp4)
// Set CHROME_PATH to use a specific Chromium build. FFmpeg must be on PATH.
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { chromium } from "playwright-core";

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const flag = (name, fallback) => (args.includes(name) ? args[args.indexOf(name) + 1] : fallback);
const fps = Number(flag("--fps", 30));
const outDir = resolve(here, "..", "out");
const cut = flag("--cut", "short");
const output = resolve(flag("--out", join(outDir, `bdb2027-${cut}-draft.mp4`)));
const stills = flag("--stills", "");
const luma = flag("--luma", "");

function findChromium() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const cache = join(homedir(), ".cache", "ms-playwright");
  if (!existsSync(cache)) return undefined;
  const builds = readdirSync(cache).filter((name) => /^chromium-\d+$/.test(name)).sort().reverse();
  for (const build of builds) {
    const binary = join(cache, build, "chrome-linux64", "chrome");
    if (existsSync(binary)) return binary;
  }
  return undefined;
}

const page_url = new URL(pathToFileURL(resolve(here, "..", "prototype", "index.html")));
page_url.searchParams.set("capture", "1");
if (luma) page_url.searchParams.set("luma", luma);
if (cut !== "short") page_url.searchParams.set("cut", cut);

const browser = await chromium.launch({ executablePath: findChromium() });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await page.goto(page_url.href);
await page.waitForFunction(() => typeof window.renderFrame === "function");
const canvas = page.locator("#stage");
const frameAt = async (seconds) => {
  await page.evaluate((s) => window.renderFrame(s), seconds);
  return canvas.screenshot({ type: "png" });
};

if (stills) {
  mkdirSync(join(outDir, "stills"), { recursive: true });
  for (const seconds of stills.split(",").map(Number)) {
    const file = join(outDir, "stills", `${cut}-${seconds.toFixed(2).padStart(5, "0")}s.png`);
    writeFileSync(file, await frameAt(seconds));
    console.log(file);
  }
} else {
  mkdirSync(dirname(output), { recursive: true });
  const duration = await page.evaluate(() => window.sceneDuration);
  const frames = Math.round(duration * fps);
  const ffmpeg = spawn("ffmpeg", [
    "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-i", "-",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", output,
  ], { stdio: ["pipe", "inherit", "inherit"] });
  const finished = new Promise((ok, fail) => ffmpeg.on("close", (code) => (code === 0 ? ok() : fail(new Error(`ffmpeg exit ${code}`)))));
  for (let frame = 0; frame < frames; frame += 1) {
    const png = await frameAt(frame / fps);
    if (!ffmpeg.stdin.write(png)) await new Promise((ok) => ffmpeg.stdin.once("drain", ok));
    if (frame % fps === 0) process.stdout.write(`\rframe ${frame}/${frames}`);
  }
  ffmpeg.stdin.end();
  await finished;
  console.log(`\n${output}`);
}
await browser.close();
