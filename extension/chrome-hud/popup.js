const apiBaseInput = document.getElementById("apiBase");
const symbolsInput = document.getElementById("symbols");
const saveButton = document.getElementById("save");

chrome.runtime.sendMessage({ type: "GET_CONFIG" }, (response) => {
  if (!response) {
    return;
  }
  apiBaseInput.value = response.apiBase;
  symbolsInput.value = response.symbols.join(",");
});

saveButton.addEventListener("click", async () => {
  const apiBase = apiBaseInput.value.trim();
  const symbols = symbolsInput.value
    .split(",")
    .map((symbol) => symbol.trim().toUpperCase())
    .filter(Boolean);

  await chrome.storage.sync.set({ apiBase, symbols });
  window.close();
});
