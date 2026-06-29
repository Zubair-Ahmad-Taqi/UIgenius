// DOM references
const chatWindow = document.getElementById("chat-window");
const sendBtn = document.getElementById("send");
const promptInput = document.getElementById("prompt");
const modelSelect = document.getElementById("model");
const providerSelect = document.getElementById("provider");
const tempInput = document.getElementById("temperature");
const previewBtn = document.getElementById("previewBtn");

/** Escape HTML special characters to prevent XSS when inserting text via innerHTML. */
function escapeHtml(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/** Append a message bubble and return the inner text-content span. */
function addMessage(role, initialHtml = "") {
  const div = document.createElement("div");
  div.className = "message";
  div.innerHTML = `
    <div class="role">${role}:</div>
    <div class="content"><span class="text-content">${initialHtml}</span></div>
  `;
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return div.querySelector(".text-content");
}

/** Send on Enter (without Shift). */
promptInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendBtn.click();
  }
});

/**
 * Extract all HTML blocks from an LLM response string.
 * Priority: named blocks â†’ unnamed ```html blocks â†’ bare <html> docs â†’ raw DOCTYPE search.
 * Returns an object mapping filename â†’ HTML string.
 */
function extractHtmlBlocks(text) {
  const blocks = {};

  // 1. Named blocks: ```html [filename.html]
  const namedRegex = /```html\s*\[([\w.\-/]+)\]\s*([\s\S]*?)```/gi;
  let match;
  while ((match = namedRegex.exec(text)) !== null) {
    const content = match[2].trim();
    if (content.length > 50) blocks[match[1].trim()] = content;
  }
  if (Object.keys(blocks).length > 0) return blocks;

  // 2. Unnamed ```html â€¦ ``` blocks
  const unnamedRegex = /```html\s*([\s\S]*?)```/gi;
  let idx = 1;
  while ((match = unnamedRegex.exec(text)) !== null) {
    const content = match[1].trim();
    if (content.length > 50) blocks[`page${idx++}.html`] = content;
  }
  if (Object.keys(blocks).length > 0) return blocks;

  // 3. Full <html>â€¦</html> documents
  const fullHtmlRegex = /(<html[\s\S]*?<\/html>)/gi;
  idx = 1;
  while ((match = fullHtmlRegex.exec(text)) !== null) {
    const content = match[1].trim();
    if (content.length > 100) blocks[`page${idx++}.html`] = content;
  }
  if (Object.keys(blocks).length > 0) return blocks;

  // 4. Raw DOCTYPE / <html> search as last resort
  const start = text.includes("<!DOCTYPE html>")
    ? text.indexOf("<!DOCTYPE html>")
    : text.indexOf("<html");
  const end = text.lastIndexOf("</html>");
  if (start !== -1 && end > start) {
    const content = text.substring(start, end + 7).trim();
    if (content.length > 100) blocks["page1.html"] = content;
  }

  return blocks;
}

/** Remove markdown code fences so raw code isn't shown as explanation text. */
function removeCodeBlocks(text) {
  return text.replace(/```(?:html|css|js)?[\s\S]*?```|<html[\s\S]*?<\/html>/gi, "").trim();
}

// â”€â”€ Main send handler â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
sendBtn.addEventListener("click", async () => {
  const userInput = promptInput.value.trim();
  if (!userInput) return;

  const provider = providerSelect.value;
  const model = modelSelect.value;
  const temperature = parseFloat(tempInput.value);

  let api_key = "";
  if (provider !== "gemini") {
    api_key = localStorage.getItem("savedAPIKey")?.trim();
    if (!api_key) {
      alert("Please go to Settings and save your OpenRouter API key first.");
      return;
    }
  }

  addMessage("User", escapeHtml(userInput));
  promptInput.value = "";
  sendBtn.disabled = true;
  previewBtn.disabled = true;

  const aiMsgEl = addMessage("AI", "<i>Thinking...</i>");

  try {
    const resp = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt: userInput, provider, api_key, model, temperature }),
    });

    const json = await resp.json();

    if (!resp.ok || json.error) {
      aiMsgEl.innerHTML = `<span style="color:red;">${escapeHtml(json.error || "Something went wrong.")}</span>`;
      return;
    }

    const full = json.response || "";
    const htmlPages = extractHtmlBlocks(full);

    // Explanation is the text before the first code fence
    const codeStart = full.indexOf("```html");
    const explanation = codeStart !== -1
      ? full.substring(0, codeStart).trim()
      : removeCodeBlocks(full);

    aiMsgEl.innerHTML = explanation
      ? escapeHtml(explanation).replace(/\n/g, "<br>")
      : "Website generated. Click the preview button to see it.";

    if (Object.keys(htmlPages).length > 0) {
      localStorage.setItem("multiPageHTML", JSON.stringify(htmlPages));
      previewBtn.disabled = false;
    }

    chatWindow.scrollTop = chatWindow.scrollHeight;

  } catch (err) {
    aiMsgEl.innerHTML = `<span style="color:red;">Error: ${escapeHtml(err.message)}</span>`;
  } finally {
    sendBtn.disabled = false;
  }
});

// â”€â”€ Preview button â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
previewBtn.addEventListener("click", () => {
  if (!previewBtn.disabled) {
    window.open("/preview", "_blank");
  }
