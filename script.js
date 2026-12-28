const API_BASE = window.LINKSNIP_API_BASE || "";

const form = document.getElementById("shortenForm");
const urlInput = document.getElementById("urlInput");
const aliasInput = document.getElementById("aliasInput");
const resultBox = document.getElementById("resultBox");
const shortLink = document.getElementById("shortLink");
const viewStatsLink = document.getElementById("viewStatsLink");
const errorBox = document.getElementById("errorBox");

const statsCodeInput = document.getElementById("statsCodeInput");
const checkStatsBtn = document.getElementById("checkStatsBtn");
const statsResult = document.getElementById("statsResult");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorBox.textContent = "";
  resultBox.hidden = true;

  const payload = { url: urlInput.value.trim() };
  const alias = aliasInput.value.trim();
  if (alias) {
    payload.alias = alias;
  }

  try {
    const res = await fetch(`${API_BASE}/shorten`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();
    if (!res.ok) {
      errorBox.textContent = data.error || `Request failed (${res.status})`;
      return;
    }

    const origin = API_BASE || window.location.origin;
    const fullShortUrl = `${origin}/${data.code}`;
    shortLink.href = fullShortUrl;
    shortLink.textContent = fullShortUrl;

    const statsUrl = `${origin}${data.statsPath || `/stats/${data.code}`}`;
    viewStatsLink.href = statsUrl;
    resultBox.hidden = false;
    statsCodeInput.value = data.code;
  } catch {
    errorBox.textContent = "Network error while shortening URL.";
  }
});

checkStatsBtn.addEventListener("click", async () => {
  const code = statsCodeInput.value.trim();
  statsResult.hidden = true;
  errorBox.textContent = "";

  if (!code) {
    errorBox.textContent = "Please enter a short code to check stats.";
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/stats/${encodeURIComponent(code)}`);
    const data = await res.json();

    if (!res.ok) {
      errorBox.textContent = data.error || `Stats lookup failed (${res.status})`;
      return;
    }

    statsResult.innerHTML = `
      <p><strong>Code:</strong> ${data.code}</p>
      <p><strong>Long URL:</strong> ${data.longUrl}</p>
      <p><strong>Created:</strong> ${data.createdAt || "N/A"}</p>
      <p><strong>Clicks:</strong> ${data.clicks}</p>
    `;
    statsResult.hidden = false;
  } catch {
    errorBox.textContent = "Network error while fetching stats.";
  }
});
