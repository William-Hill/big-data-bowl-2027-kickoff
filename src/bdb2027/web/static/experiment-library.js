const videos = [
  ["pose-preview", "Preview the synthetic pose lesson.", "A 25-second excerpt at normal speed."],
  ["pose", "Inspect a missing movement peak.", "A synthetic pose lesson. No competition data or football finding."],
  ["promo", "Preview the workshop.", "A promotional excerpt under 30 seconds."],
  ["workshop", "Watch the complete demonstration.", "Five platform walkthroughs in sequence."],
  ["opportunity", "Define chances to play.", "A supported result with a narrow football claim."],
  ["vertical", "Test athleticism against production.", "A complete experiment with an unsupported result."],
  ["interior", "Stop when the sample is too small.", "Check the cohort before the model."],
  ["pedigree", "Inspect the recruiting sources.", "Separate identities and assessment stages before a model."],
  ["turn", "Review a sensor-based hypothesis.", "Compare turn speed with the forty-time baseline."],
];
for (const [kind, title, description] of videos) {
  const article = document.createElement("article"), heading = document.createElement("h3");
  heading.textContent = title;
  const text = document.createElement("p"); text.textContent = description;
  const video = document.createElement("video");
  video.controls = true; video.preload = "none"; video.playsInline = true; video.src = `/api/cases/video/${kind}`;
  video.setAttribute("aria-label", title);
  video.addEventListener("error", () => { text.textContent = "This local recording is not available on this server."; });
  const track = document.createElement("track");
  track.kind = "captions"; track.srclang = "en"; track.label = "English"; track.src = `/api/cases/captions/${kind}`;
  video.append(track);
  const link = document.createElement("a"); link.href = video.src; link.download = `${kind}.mp4`; link.textContent = "Download the MP4";
  article.append(heading, text, video, link); document.getElementById("videos").append(article);
}
fetch("/api/cases/catalog").then(response => {
  if (!response.ok) throw new Error("The experiment catalog could not load.");
  return response.json();
}).then(catalog => {
  for (const item of catalog.process) {
    const row = document.createElement("li"), title = document.createElement("h3"), text = document.createElement("p"), evidence = document.createElement("p");
    title.textContent = `${item.stage} · ${item.osemn}`;
    text.textContent = item.work; evidence.textContent = `Save: ${item.artifact}`;
    row.append(title, text, evidence); document.getElementById("process").append(row);
  }
  for (const item of catalog.history) {
    const row = document.createElement("tr");
    for (const text of [`${item.name}. ${item.hypothesis}`, `${item.analysis} ${item.sample}`, item.result, item.lesson]) {
      const cell = document.createElement("td"); cell.textContent = text; row.append(cell);
    }
    if (item.link) {
      const link = document.createElement("a"); link.href = item.link; link.textContent = " Open the experiment.";
      row.firstChild.append(link);
    }
    document.getElementById("history").append(row);
  }
}).catch(error => { const node = document.getElementById("library-error"); node.hidden = false; node.textContent = error.message; });
