// Asks the server for suggestions a moment after I stop typing and shows them under the cursor.
const DEBOUNCE_MS = 150;
const K = 5;

const cm = CodeMirror.fromTextArea(document.getElementById("code"), {
  mode: "python", lineNumbers: true, indentUnit: 4, autofocus: true,
  extraKeys: {
    Tab(cm) { if (isOpen()) accept(selected); else cm.execCommand("insertSoftTab"); },
    Down(cm) { if (isOpen()) move(1); else cm.execCommand("goLineDown"); },
    Up(cm) { if (isOpen()) move(-1); else cm.execCommand("goLineUp"); },
    Esc() { dismiss(); },
  },
});
const box = document.getElementById("suggestions");
const status = document.getElementById("status");

let items = [], prefix = "", selected = 0, timer = null, latest = 0, modelName = "", lastMs = null;

fetch("/model").then(r => r.json()).then(m => { modelName = m.name; showStatus(); });

function showStatus() {
  status.textContent = modelName + (lastMs === null ? "" : "  " + lastMs + " ms");
}
function isOpen() { return !box.hidden && items.length > 0; }
function log(event) {
  fetch("/log", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(event) });
}

function render() {
  box.innerHTML = "";
  items.forEach((word, i) => {
    const li = document.createElement("li");
    li.textContent = word;
    if (i === selected) li.className = "selected";
    li.onmousedown = e => { e.preventDefault(); accept(i); };
    box.appendChild(li);
  });
  const c = cm.cursorCoords(true, "page");
  box.style.left = c.left + "px";
  box.style.top = c.bottom + 2 + "px";
  box.hidden = items.length === 0;
}
function move(d) { selected = (selected + d + items.length) % items.length; render(); }
function dismiss() { if (isOpen()) log({ event: "dismissed", shown: items }); items = []; box.hidden = true; }

function accept(i) {
  const word = items[i], cur = cm.getCursor();
  cm.replaceRange(word, { line: cur.line, ch: cur.ch - prefix.length }, cur);
  if (word === '""') cm.setCursor({ line: cur.line, ch: cur.ch - prefix.length + 1 }); // cursor between the quotes
  log({ event: "accepted", word, rank: i, prefix, shown: items });
  items = []; box.hidden = true;
}

function ask() {
  const code = cm.getRange({ line: 0, ch: 0 }, cm.getCursor());
  const id = ++latest;
  fetch("/predict", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code, k: K }) })
    .then(r => r.json())
    .then(out => {
      if (id !== latest) return; // I typed more while waiting, this answer is old
      items = out.suggestions; prefix = out.prefix; selected = 0; lastMs = out.ms;
      showStatus(); render();
      // "none" = nothing to suggest, so the stats can count those too
      log({ event: items.length ? "shown" : "none", shown: items, prefix, ms: out.ms });
    });
}

cm.on("change", (_, change) => {
  clearTimeout(timer);
  if (change.origin === "setValue") return;
  items = []; box.hidden = true;
  timer = setTimeout(ask, DEBOUNCE_MS);
});
cm.on("blur", dismiss);
