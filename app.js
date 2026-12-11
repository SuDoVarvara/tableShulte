"use strict";

const STORAGE_KEY = "schulte-academy-records-v1";
const MIN_SIZE = 3;
const MAX_SIZE = 7;

const sizeSelect = document.querySelector("#grid-size");
const board = document.querySelector("#board");
const nextNumberLabel = document.querySelector("#next-number");
const progressCount = document.querySelector("#progress-count");
const timerLabel = document.querySelector("#timer");
const messageLabel = document.querySelector("#game-message");
const restartButton = document.querySelector("#restart-button");
const recordsButton = document.querySelector("#records-button");
const recordsDialog = document.querySelector("#records-dialog");
const recordsBody = document.querySelector("#records-body");
const emptyRecordsLabel = document.querySelector("#empty-records");
const installButton = document.querySelector("#install-button");
const installDialog = document.querySelector("#install-dialog");
const offlineNote = document.querySelector("#offline-note");

let size = Number(sizeSelect.value);
let nextNumber = 1;
let startedAt = null;
let timerInterval = null;
let deferredInstallPrompt = null;
let buttonsByNumber = new Map();
let records = [];
let recordLoadError = null;

try {
  records = loadRecords();
} catch (error) {
  recordLoadError = error;
  console.error("Could not load saved records:", error);
}

function isValidRecord(record) {
  return (
    record !== null &&
    typeof record === "object" &&
    Number.isInteger(record.size) &&
    record.size >= MIN_SIZE &&
    record.size <= MAX_SIZE &&
    Number.isInteger(record.seconds) &&
    record.seconds >= 0 &&
    typeof record.playedAt === "string" &&
    Number.isFinite(Date.parse(record.playedAt))
  );
}

function loadRecords() {
  const rawRecords = window.localStorage.getItem(STORAGE_KEY);
  if (rawRecords === null) {
    return [];
  }

  const parsedRecords = JSON.parse(rawRecords);
  if (!Array.isArray(parsedRecords) || !parsedRecords.every(isValidRecord)) {
    throw new Error("Сохранённые результаты имеют неверный формат.");
  }
  return parsedRecords;
}

function formatTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(remainingSeconds).padStart(2, "0")}`;
}

function setMessage(text, kind = "neutral") {
  messageLabel.textContent = text;
  messageLabel.dataset.kind = kind;
}

function updateTimer() {
  if (startedAt === null) {
    return;
  }
  const elapsed = Math.floor((performance.now() - startedAt) / 1000);
  timerLabel.textContent = formatTime(elapsed);
}

function stopTimer() {
  if (timerInterval !== null) {
    window.clearInterval(timerInterval);
    timerInterval = null;
  }
}

function startTimer() {
  if (startedAt !== null) {
    return;
  }
  startedAt = performance.now();
  timerInterval = window.setInterval(updateTimer, 200);
}

function startNewGame() {
  stopTimer();
  size = Number(sizeSelect.value);
  nextNumber = 1;
  startedAt = null;
  timerLabel.textContent = "00:00";
  nextNumberLabel.textContent = "1";
  progressCount.textContent = `0 из ${size * size}`;
  setMessage("Найди число 1, чтобы начать.");
  restartButton.hidden = true;

  const numbers = Array.from({ length: size * size }, (_, index) => index + 1);
  for (let index = numbers.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1));
    [numbers[index], numbers[swapIndex]] = [numbers[swapIndex], numbers[index]];
  }

  board.replaceChildren();
  board.style.setProperty("--grid-size", String(size));
  buttonsByNumber = new Map();

  for (const number of numbers) {
    const cell = document.createElement("button");
    cell.className = "number-cell";
    cell.type = "button";
    cell.textContent = String(number);
    cell.setAttribute("aria-label", `Число ${number}`);
    cell.addEventListener("click", () => chooseNumber(number, cell));
    board.append(cell);
    buttonsByNumber.set(number, cell);
  }
  resizeCells();
}

function resizeCells() {
  if (!size || !board.clientWidth) {
    return;
  }
  const gap = 2;
  const cellSize = (board.clientWidth - gap * (size - 1)) / size;
  const fontSize = Math.max(12, Math.min(48, Math.floor(cellSize * 0.4)));
  board.style.setProperty("--cell-font-size", `${fontSize}px`);
}

function saveRecord(seconds) {
  const updatedRecords = [
    ...records,
    {
      size,
      seconds,
      playedAt: new Date().toISOString(),
    },
  ].sort((first, second) => first.size - second.size || first.seconds - second.seconds);

  const countsBySize = new Map();
  records = updatedRecords.filter((record) => {
    const count = countsBySize.get(record.size) ?? 0;
    countsBySize.set(record.size, count + 1);
    return count < 10;
  });

  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
    return true;
  } catch (error) {
    console.error("Could not save result:", error);
    setMessage("Время записано, но браузер не смог сохранить рекорд на устройстве.", "error");
    return false;
  }
}

function chooseNumber(number, cell) {
  if (number !== nextNumber) {
    setMessage(`Сейчас нужно найти число ${nextNumber}.`, "error");
    return;
  }

  startTimer();
  cell.disabled = true;
  cell.setAttribute("aria-label", `Число ${number}, найдено`);
  nextNumber += 1;
  nextNumberLabel.textContent = nextNumber <= size * size ? String(nextNumber) : "✓";
  progressCount.textContent = `${nextNumber - 1} из ${size * size}`;

  if (nextNumber > size * size) {
    stopTimer();
    const elapsed = Math.floor((performance.now() - startedAt) / 1000);
    timerLabel.textContent = formatTime(elapsed);
    const saved = saveRecord(elapsed);
    if (saved) {
      setMessage(`Испытание пройдено за ${formatTime(elapsed)}. Результат внесён в таблицу!`, "success");
    }
    restartButton.hidden = false;
    return;
  }

  setMessage(`Верно! Теперь найди число ${nextNumber}.`);
}

function renderRecords() {
  recordsBody.replaceChildren();
  emptyRecordsLabel.hidden = records.length > 0;

  const ranksBySize = new Map();
  const sortedRecords = [...records].sort(
    (first, second) => first.size - second.size || first.seconds - second.seconds,
  );

  for (const record of sortedRecords) {
    const rank = (ranksBySize.get(record.size) ?? 0) + 1;
    ranksBySize.set(record.size, rank);

    const row = document.createElement("tr");
    const values = [
      `${rank}`,
      `${record.size} × ${record.size}`,
      formatTime(record.seconds),
      new Intl.DateTimeFormat("ru-RU", {
        day: "2-digit",
        month: "2-digit",
        year: "2-digit",
      }).format(new Date(record.playedAt)),
    ];

    for (const value of values) {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.append(cell);
    }
    recordsBody.append(row);
  }
}

sizeSelect.addEventListener("change", startNewGame);
restartButton.addEventListener("click", startNewGame);
recordsButton.addEventListener("click", () => {
  renderRecords();
  recordsDialog.showModal();
});
document.querySelector("[data-close-records]").addEventListener("click", () => {
  recordsDialog.close();
});
document.querySelector("[data-close-install]").addEventListener("click", () => {
  installDialog.close();
});

const isAppleMobile =
  /iPhone|iPad|iPod/i.test(navigator.userAgent) ||
  (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
const isStandalone =
  window.matchMedia("(display-mode: standalone)").matches ||
  navigator.standalone === true;

if (isAppleMobile && !isStandalone) {
  installButton.hidden = false;
}

window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  deferredInstallPrompt = event;
  installButton.hidden = false;
});

installButton.addEventListener("click", async () => {
  if (deferredInstallPrompt) {
    await deferredInstallPrompt.prompt();
    await deferredInstallPrompt.userChoice;
    deferredInstallPrompt = null;
    installButton.hidden = true;
    return;
  }
  installDialog.showModal();
});

window.addEventListener("appinstalled", () => {
  installButton.hidden = true;
  deferredInstallPrompt = null;
});

if ("serviceWorker" in navigator && window.isSecureContext) {
  navigator.serviceWorker.register("./sw.js").catch((error) => {
    console.error("Could not register the offline app:", error);
    offlineNote.hidden = false;
  });
} else {
  offlineNote.hidden = false;
}

const resizeObserver = new ResizeObserver(resizeCells);
resizeObserver.observe(board);

startNewGame();
if (recordLoadError) {
  setMessage("Не удалось прочитать сохранённые рекорды. Проверь хранилище браузера.", "error");
}
