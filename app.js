const form = document.querySelector("#summary-form");
const fileInput = document.querySelector("#document-file");
const fileLabel = document.querySelector("#file-label");
const browseButton = document.querySelector("#browse-button");
const submitButton = document.querySelector("#submit-button");
const result = document.querySelector("#result");
const resultMeta = document.querySelector("#result-meta");

browseButton.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", () => {
  fileLabel.textContent = fileInput.files[0]?.name || "No document selected";
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  if (!fileInput.files.length) formData.delete("file");

  submitButton.disabled = true;
  submitButton.querySelector("span:first-child").textContent = "Summarizing…";
  resultMeta.hidden = true;
  result.className = "result-content loading";
  result.textContent = "Sending your document to Gemini…";

  try {
    const response = await fetch("/api/summarize", { method: "POST", body: formData });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "The summary request failed.");
    result.className = "result-content summary-text";
    result.textContent = payload.summary;
    resultMeta.textContent = `${payload.words.toLocaleString()} words · ${payload.model}`;
    resultMeta.hidden = false;
  } catch (error) {
    result.className = "result-content error-message";
    result.textContent = error.message || "Could not contact the summary service.";
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("span:first-child").textContent = "Make summary";
  }
});
