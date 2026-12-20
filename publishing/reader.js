// The document, including its native MathML, is usable without JavaScript.
function copyAction(button, readText) {
  const label = button.textContent;
  let restore;
  button.hidden = false;
  button.setAttribute("aria-live", "polite");
  button.addEventListener("click", async () => {
    const text = readText();
    try {
      await navigator.clipboard.writeText(text);
      button.textContent = "Copied";
    } catch {
      // A multiline fallback also works when opening the preview from disk.
      const field = document.createElement("textarea");
      field.readOnly = true;
      field.rows = 6;
      field.setAttribute("aria-label", "Selected text to copy");
      field.value = text;
      button.after(field);
      field.focus();
      field.select();
      button.textContent = "Press ⌘C or Ctrl+C";
      field.addEventListener("blur", () => field.remove(), { once: true });
    }
    clearTimeout(restore);
    restore = setTimeout(() => { button.textContent = label; }, 1800);
  });
}

const source = document.querySelector("#original-markdown");
if (source) {
  copyAction(document.querySelector(".copy-markdown"), () => {
    const bytes = Uint8Array.from(atob(source.content.textContent), c => c.charCodeAt(0));
    return new TextDecoder("utf-8", {ignoreBOM: true}).decode(bytes);
  });
}

for (const pre of document.querySelectorAll(".prose pre")) {
  const block = pre.closest("div.sourceCode") || pre;
  const wrapper = document.createElement("div");
  wrapper.className = "code-block";
  block.before(wrapper);
  const button = document.createElement("button");
  button.type = "button";
  button.className = "copy-code";
  button.textContent = "Copy code";
  wrapper.append(button, block);
  copyAction(button, () => pre.textContent);
}
