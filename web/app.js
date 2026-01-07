const el = (id) => document.getElementById(id);

const pdfPath = el("pdfPath");
const outDir = el("outDir");
const fmt = el("fmt");
const dpi = el("dpi");
const startPage = el("startPage");
const endPage = el("endPage");
const jpgQuality = el("jpgQuality");
const jpgQualityWrap = el("jpgQualityWrap");

const btnPickPdf = el("btnPickPdf");
const btnPickOut = el("btnPickOut");
const btnClearOut = el("btnClearOut");
const btnStart = el("btnStart");
const btnCancel = el("btnCancel");

const statusMsg = el("statusMsg");
const percent = el("percent");
const bar = el("bar");
const outDirLabel = el("outDirLabel");
const countLabel = el("countLabel");

let pollTimer = null;

function setUIBusy(isBusy) {
  btnStart.disabled = isBusy;
  btnPickPdf.disabled = isBusy;
  btnPickOut.disabled = isBusy;
  btnClearOut.disabled = isBusy;
  btnCancel.disabled = !isBusy;
}

function updateJpgQualityVisibility() {
  const isJpg = (fmt.value || "").toLowerCase() === "jpg";
  jpgQualityWrap.style.display = isJpg ? "block" : "none";
}

fmt.addEventListener("change", updateJpgQualityVisibility);
updateJpgQualityVisibility();

btnPickPdf.addEventListener("click", async () => {
  const p = await window.pywebview.api.pick_pdf();
  if (p) pdfPath.value = p;
});

btnPickOut.addEventListener("click", async () => {
  const p = await window.pywebview.api.pick_out_dir();
  if (p) outDir.value = p;
});

btnClearOut.addEventListener("click", () => {
  outDir.value = "";
});

btnCancel.addEventListener("click", async () => {
  await window.pywebview.api.cancel();
});

btnStart.addEventListener("click", async () => {
  if (!pdfPath.value) {
    statusMsg.textContent = "PDF 파일을 먼저 선택해 주세요.";
    return;
  }

  setUIBusy(true);
  statusMsg.textContent = "변환 요청 중…";
  percent.textContent = "0%";
  bar.style.width = "0%";
  outDirLabel.textContent = "-";
  countLabel.textContent = "0";

  const payload = {
    pdf_path: pdfPath.value,
    out_dir: outDir.value,
    dpi: Number(dpi.value || 200),
    fmt: fmt.value,
    start_page: Number(startPage.value || 1),
    end_page: Number(endPage.value || 0),
    jpg_quality: Number(jpgQuality.value || 85),
  };

  const res = await window.pywebview.api.start_convert(
    payload.pdf_path,
    payload.out_dir,
    payload.dpi,
    payload.fmt,
    payload.start_page,
    payload.end_page,
    payload.jpg_quality
  );

  if (!res.ok) {
    statusMsg.textContent = res.error || "시작 실패";
    setUIBusy(false);
    return;
  }

  startPolling();
});

async function pollOnce() {
  const s = await window.pywebview.api.get_status();

  statusMsg.textContent = s.message || "";
  percent.textContent = `${s.progress || 0}%`;
  bar.style.width = `${s.progress || 0}%`;
  outDirLabel.textContent = s.out_dir || "-";
  countLabel.textContent = String((s.outputs || []).length);

  if (s.state === "done") {
    stopPolling();
    setUIBusy(false);
  } else if (s.state === "error") {
    stopPolling();
    setUIBusy(false);
  }
}

function startPolling() {
  stopPolling();
  pollTimer = setInterval(pollOnce, 250);
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
}
