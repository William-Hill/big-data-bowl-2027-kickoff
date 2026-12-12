// Join the complete captures and make a separate promo from labeled excerpts.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { copyFile, readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const output = resolve(root, "outputs/cases/video");
const read = async file => JSON.parse(await readFile(file, "utf8"));
const probe = file => Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration",
  "-of", "default=noprint_wrappers=1:nokey=1", file], { encoding: "utf8" }).trim());
const digest = async file => createHash("sha256").update(await readFile(file)).digest("hex");
const vertical = await read(resolve(root, "outputs/athleticism/video/full-receipt.json"));
await copyFile(vertical.file, resolve(output, "vertical.mp4"));
await writeFile(resolve(output, "vertical-receipt.json"), JSON.stringify({ ...vertical, kind: "vertical" }, null, 2));
const order = ["turn", "vertical", "opportunity", "interior", "pedigree"], receipts = {};
for (const kind of order) {
  receipts[kind] = await read(resolve(output, `${kind}-receipt.json`));
  assert.equal(await digest(resolve(output, `${kind}.mp4`)), receipts[kind].sha256);
}
const timestamp = seconds => new Date(Math.max(0, Math.round(seconds * 1000))).toISOString().slice(11, 23);
async function captions(kind, chapters, duration) {
  const text = "WEBVTT\n\n" + chapters.map((chapter, index) => {
    const end = index + 1 < chapters.length ? chapters[index + 1].seconds : duration;
    return `${timestamp(chapter.seconds)} --> ${timestamp(end)}\n${chapter.text}\n`;
  }).join("\n");
  await writeFile(resolve(output, `${kind}.vtt`), text);
}
let offset = 0;
const chapters = [], segments = [];
for (const kind of order) {
  const receipt = receipts[kind], duration = probe(resolve(output, `${kind}.mp4`));
  await captions(kind, receipt.chapters, duration);
  chapters.push(...receipt.chapters.map(chapter => ({ ...chapter, seconds: chapter.seconds + offset, source: kind })));
  segments.push({ source: kind, start_seconds: offset, duration_seconds: duration, sha256: receipt.sha256 });
  offset += duration;
}
async function join(kind, filenames, segments, chapters) {
  const list = resolve(output, `${kind}-concat.txt`);
  await writeFile(list, filenames.map(name => `file '${name}'`).join("\n") + "\n");
  const file = resolve(output, `${kind}.mp4`);
  execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list, "-an",
    "-vf", "fps=25,setsar=1", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", file]);
  const duration = probe(file);
  await captions(kind, chapters, duration);
  const receipt = { kind, file, duration_seconds: duration, segments, chapters, sha256: await digest(file),
    edited_excerpts: kind === "promo", altered_playback_speed: false, audio: false,
    assembler_sha256: await digest(fileURLToPath(import.meta.url)),
    encoder: execFileSync("ffmpeg", ["-version"], { encoding: "utf8" }).split("\n")[0] };
  await writeFile(resolve(output, `${kind}-receipt.json`), JSON.stringify(receipt, null, 2) + "\n");
  return receipt;
}
const full = await join("workshop", order.map(kind => `${kind}.mp4`), segments, chapters);
assert.ok(Math.abs(full.duration_seconds - offset) < 1);
const selections = [
  ["opportunity", "plan"], ["opportunity", "check"], ["opportunity", "review"], ["vertical", "The result"],
  ["interior", "review"], ["pedigree", "review"], ["opportunity", "save"],
];
const promoSegments = [], promoChapters = [], files = [];
let promoOffset = 0;
for (const [index, [kind, label]] of selections.entries()) {
  const chapter = receipts[kind].chapters.find(item => item.label === label || item.text.startsWith(label));
  assert.ok(chapter, `Missing chapter ${kind}: ${label}`);
  const from = chapter.seconds + 0.5, filename = `promo-${index}.mp4`;
  execFileSync("ffmpeg", ["-y", "-v", "error", "-ss", String(from), "-i", resolve(output, `${kind}.mp4`),
    "-t", "4", "-an", "-vf", "fps=25,setsar=1", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", resolve(output, filename)]);
  files.push(filename);
  const clipDuration = probe(resolve(output, filename));
  promoSegments.push({ source: kind, source_sha256: receipts[kind].sha256,
    requested_source_start_seconds: from, start_seconds: promoOffset, duration_seconds: clipDuration });
  promoChapters.push({ seconds: promoOffset, text: chapter.text, source: kind });
  promoOffset += clipDuration;
}
const promo = await join("promo", files, promoSegments, promoChapters);
assert.ok(promo.duration_seconds <= 30);
assert.ok(Math.abs(promo.duration_seconds - promoOffset) < 0.1);
console.log(JSON.stringify({ workshop_seconds: full.duration_seconds, promo_seconds: promo.duration_seconds, output }));
