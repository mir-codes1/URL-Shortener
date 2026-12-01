const form = document.getElementById("shorten-form");
const input = document.getElementById("url-input");
const submitBtn = document.getElementById("submit-btn");
const errorEl = document.getElementById("error");
const resultEl = document.getElementById("result");
const shortLinkEl = document.getElementById("short-link");
const copyBtn = document.getElementById("copy-btn");

// Calls the backend through the Caddy proxy (relative path, no backend URL or key here).
// Expects the backend to respond with JSON: { "code": "abc123" }
async function shorten(longUrl) {
  const res = await fetch(`/api/shorten?url=${encodeURIComponent(longUrl)}`, {
    method: "POST",
  });
  if (!res.ok) {
    throw new Error(`Request failed (${res.status})`);
  }
  const data = await res.json();
  return data.code;
}

function showError(message) {
  errorEl.textContent = message;
  errorEl.hidden = false;
  resultEl.hidden = true;
}

function showResult(shortUrl) {
  shortLinkEl.href = shortUrl;
  shortLinkEl.textContent = shortUrl;
  copyBtn.textContent = "Copy";
  errorEl.hidden = true;
  resultEl.hidden = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const longUrl = input.value.trim();
  if (!input.checkValidity() || !longUrl) {
    showError("Enter a full URL, starting with http:// or https://");
    return;
  }

  submitBtn.disabled = true;
  try {
    const code = await shorten(longUrl);
    // Short links live on the frontend's own domain; Caddy proxies /{code} to the backend.
    showResult(`${window.location.origin}/${code}`);
  } catch (err) {
    showError("Couldn't shorten that link. Please try again.");
    console.error(err);
  } finally {
    submitBtn.disabled = false;
  }
});

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(shortLinkEl.href);
    copyBtn.textContent = "Copied";
  } catch {
    copyBtn.textContent = "Copy failed";
  }
});
