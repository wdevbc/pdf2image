import sys
import threading
from pathlib import Path

import pypdfium2 as pdfium
import webview


def resource_path(relative: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return str(Path(sys._MEIPASS) / relative)
    return str(Path(__file__).parent / relative)


def clamp_int(value, default, min_v=None, max_v=None):
    try:
        v = int(value)
    except Exception:
        return default
    if min_v is not None:
        v = max(v, min_v)
    if max_v is not None:
        v = min(v, max_v)
    return v


class Api:
    def __init__(self):
        self._lock = threading.Lock()
        self._status = {
            "state": "idle",
            "progress": 0,
            "message": "",
            "outputs": [],
            "out_dir": "",
        }
        self._cancel_flag = False

    # ---------- UI helpers ----------
    def pick_pdf(self):
        result = webview.windows[0].create_file_dialog(
            webview.OPEN_DIALOG,
            allow_multiple=False,
            file_types=("PDF Files (*.pdf)",),
        )
        return result[0] if result else ""

    def pick_out_dir(self):
        result = webview.windows[0].create_file_dialog(webview.FOLDER_DIALOG)
        return result[0] if result else ""

    # ---------- Status for polling ----------
    def get_status(self):
        with self._lock:
            return dict(self._status)

    def cancel(self):
        self._cancel_flag = True
        with self._lock:
            if self._status["state"] == "running":
                self._status["message"] = "취소 요청됨…"

    # ---------- Convert ----------
    def start_convert(
        self,
        pdf_path,
        out_dir="",
        dpi=200,
        fmt="png",
        start_page=1,
        end_page=0,
        jpg_quality=85,
    ):
        pdf_path = (pdf_path or "").strip()
        if not pdf_path:
            return {"ok": False, "error": "PDF 파일 경로가 비어있습니다."}

        pdf_path_p = Path(pdf_path)
        if not pdf_path_p.exists() or pdf_path_p.suffix.lower() != ".pdf":
            return {"ok": False, "error": "유효한 PDF 파일을 선택해 주세요."}

        fmt = (fmt or "png").lower().strip()
        if fmt not in ("png", "jpg", "jpeg"):
            return {"ok": False, "error": "포맷은 png 또는 jpg/jpeg만 가능합니다."}
        if fmt == "jpeg":
            fmt = "jpg"

        dpi = clamp_int(dpi, 200, 72, 600)
        start_page = clamp_int(start_page, 1, 1, 100000)
        end_page = clamp_int(end_page, 0, 0, 100000)
        jpg_quality = clamp_int(jpg_quality, 85, 40, 100)

        if out_dir:
            out_dir_p = Path(out_dir)
        else:
            out_dir_p = pdf_path_p.parent / f"{pdf_path_p.stem}_images"
        out_dir_p.mkdir(parents=True, exist_ok=True)

        with self._lock:
            self._status = {
                "state": "running",
                "progress": 0,
                "message": "변환 시작… (PDFium)",
                "outputs": [],
                "out_dir": str(out_dir_p),
            }
        self._cancel_flag = False

        t = threading.Thread(
            target=self._convert_worker_pdfium,
            args=(pdf_path_p, out_dir_p, dpi, fmt, start_page, end_page, jpg_quality),
            daemon=True,
        )
        t.start()
        return {"ok": True}

    def _set_status(self, **kwargs):
        with self._lock:
            self._status.update(kwargs)

    def _convert_worker_pdfium(
        self,
        pdf_path_p: Path,
        out_dir_p: Path,
        dpi: int,
        fmt: str,
        start_page: int,
        end_page: int,
        jpg_quality: int,
    ):
        try:
            pdf = pdfium.PdfDocument(str(pdf_path_p))
            total_pages = len(pdf)

            s = max(1, min(start_page, total_pages))
            e = total_pages if end_page == 0 else max(1, min(end_page, total_pages))
            if e < s:
                s, e = e, s

            page_count = e - s + 1
            scale = dpi / 72.0

            outputs = []

            for idx, page_index in enumerate(range(s - 1, e)):
                if self._cancel_flag:
                    self._set_status(
                        state="error",
                        message="사용자에 의해 취소되었습니다.",
                        progress=0,
                    )
                    return

                page = pdf.get_page(page_index)

                bitmap = page.render(scale=scale)
                out_file = out_dir_p / f"{pdf_path_p.stem}_{page_index+1:04d}.{fmt}"

                if fmt == "png":
                    bitmap.to_pil().save(out_file.as_posix(), format="PNG")
                else:
                    bitmap.to_pil().save(
                        out_file.as_posix(),
                        format="JPEG",
                        quality=jpg_quality,
                        optimize=True,
                    )

                outputs.append(out_file.as_posix())

                progress = int(((idx + 1) / page_count) * 100)
                self._set_status(
                    progress=progress,
                    message=f"{idx+1}/{page_count} 페이지 변환 중… (원본 {page_index+1}/{total_pages})",
                    outputs=outputs,
                )

            self._set_status(
                state="done", message="완료! (PDFium)", progress=100, outputs=outputs
            )

        except Exception as e:
            self._set_status(state="error", message=f"오류: {e}", progress=0)


def main():
    api = Api()
    index_file = resource_path("web/index.html")

    webview.create_window(
        title="PDF → PNG/JPEG 변환기 (PDFium)",
        url=index_file,
        js_api=api,
        width=940,
        height=780,
        min_size=(900, 780),
    )
    # webview.start(gui='edgechromium', debug=True)
    webview.start()


if __name__ == "__main__":
    main()
