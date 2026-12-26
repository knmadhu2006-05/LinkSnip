const API_BASE = window.LINKSNIP_API_BASE || "";

async function shortenUrl(longUrl) {
  if (!API_BASE) {
    return { code: "3b2uee", shortUrl: "https://example.com/3b2uee", mode: "demo" };
  }
  const res = await fetch(`${API_BASE}/shorten`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url: longUrl }),
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  const data = await res.json();
  return { code: data.code, shortUrl: `${API_BASE}/${data.code}`, mode: "api" };
}
const form = document.getElementById("shortenForm");

const longUrl = document.getElementById("longUrl");

const resultBox = document.getElementById("resultBox");

const shortUrl = document.getElementById("shortUrl");

const copyBtn = document.getElementById("copyBtn");


form.addEventListener("submit", function(event) {

    event.preventDefault();

    const url = longUrl.value.trim();

    if (url === "") {
        alert("Please enter a URL");
        return;
    }

    const code = Math.random()
        .toString(36)
        .substring(2, 8);

    shortUrl.value =
        "https://example.com/" + code;

    resultBox.classList.remove("hidden");

});


copyBtn.addEventListener("click", async function() {

    try {

        await navigator.clipboard.writeText(
            shortUrl.value
        );

        copyBtn.textContent = "Copied!";

    } catch (error) {

        shortUrl.select();

        document.execCommand("copy");

        copyBtn.textContent = "Copied!";
    }

    setTimeout(function() {
        copyBtn.textContent = "Copy";
    }, 2000);

});
