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