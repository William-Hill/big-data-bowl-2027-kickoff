// Make a short excerpt from the verified synthetic lesson.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {execFileSync} from "node:child_process";
import {mkdtemp, readFile, rename, rm, writeFile} from "node:fs/promises";
import {dirname, resolve} from "node:path";
import {fileURLToPath} from "node:url";

const output = resolve(dirname(fileURLToPath(import.meta.url)), "../../outputs/cases/video");
const source = resolve(output, "pose.mp4");
const receipt = JSON.parse(await readFile(resolve(output, "pose-receipt.json"), "utf8"));
const hash = bytes => createHash("sha256").update(bytes).digest("hex");
assert.equal(hash(await readFile(source)), receipt.sha256);
assert.equal(hash(await readFile(resolve(output, "pose-evidence.json"))), receipt.evidence_sha256);
const selections = [["plan", 5], ["review", 6], ["peak", 7], ["guard", 7]].map(([label, duration]) => {
  const chapter = receipt.chapters.find(value => value.label === label);
  assert.ok(chapter);
  return {label, start:chapter.seconds + 0.2, duration, text:chapter.text};
});
const temporary = await mkdtemp(resolve(output, ".pose-preview-"));
try {
  const video = resolve(temporary, "pose-preview.mp4");
  const filter = selections.map((part, index) =>
    `[0:v]trim=start=${part.start}:duration=${part.duration},setpts=PTS-STARTPTS[v${index}];`).join("") +
    selections.map((_, index) => `[v${index}]`).join("") + "concat=n=4:v=1:a=0,fps=25[out]";
  execFileSync("ffmpeg", ["-y", "-v", "error", "-i", source, "-filter_complex", filter, "-map", "[out]",
    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", video]);
  const duration = Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", video], {encoding:"utf8"}).trim());
  assert.ok(Math.abs(duration - 25) < 0.08);
  assert.equal(hash(await readFile(source)), receipt.sha256);
  let elapsed = 0;
  const timestamp = seconds => new Date(seconds * 1000).toISOString().slice(11, 23);
  const cues = selections.map(part => {
    const start = elapsed; elapsed += part.duration;
    return `${timestamp(start)} --> ${timestamp(elapsed)}\n${part.text}\n`;
  });
  await writeFile(resolve(temporary, "pose-preview.vtt"), `WEBVTT\n\n${cues.join("\n")}`);
  await writeFile(resolve(temporary, "pose-preview-receipt.json"), JSON.stringify({
    duration_seconds:duration, sha256:hash(await readFile(video)), source_sha256:receipt.sha256,
    evidence_sha256:receipt.evidence_sha256, source_revision:receipt.source_revision,
    synthetic_only:true, altered_playback_speed:false, audio:false, selections,
  }, null, 2) + "\n");
  for (const name of ["pose-preview.mp4", "pose-preview.vtt", "pose-preview-receipt.json"]) {
    await rename(resolve(temporary, name), resolve(output, name));
  }
  console.log(JSON.stringify({file:resolve(output, "pose-preview.mp4"), duration_seconds:duration}));
} finally {
  await rm(temporary, {recursive:true, force:true});
}
