# PDF2IMG

PDF2IMG is a desktop application that converts PDF files into PNG or JPEG images.
The project provides two different build editions based on the PDF rendering engine.

---

## Editions

### 1. PyMuPDF (MuPDF) Edition
- Source file: `main.py`
- Rendering engine: PyMuPDF (MuPDF)
- Build output: `PDF2IMG_MUPDF.exe`
- License: GNU Affero General Public License v3.0 (AGPL-3.0)

Details: `PDF2IMG_MUPDF.md`

---

### 2. PDFium Edition
- Source file: `main2.py`
- Rendering engine: PDFium (via pypdfium2)
- Build output: `PDF2IMG_PDFIUM.exe`
- License: See `LICENSE_PDFIUM.txt`

Details: `PDF2IMG_PDFIUM.md`

---

## Repository License

This repository is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**  
because it contains source code that depends on PyMuPDF.

The repository license applies to the source code as published here.
The license of each distributed binary depends on the edition that was built
and is defined in the corresponding LICENSE file included with that binary.

---

## Build (Windows / PowerShell)

### PyMuPDF Edition
```powershell
pip install -r requirements_mupdf.txt

pyinstaller --onefile --noconsole --clean `
  --name "PDF2IMG_MUPDF" `
  --icon "icon.ico" `
  --add-data "web;web" `
  main.py
```

### PDFium Edition
```powershell
pip install -r requirements_pdfium.txt

pyinstaller --onefile --noconsole --clean `
  --name "PDF2IMG_PDFIUM" `
  --icon "icon.ico" `
  --add-data "web;web" `
  main2.py