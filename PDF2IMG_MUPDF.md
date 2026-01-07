# PDF2IMG (PyMuPDF / MuPDF Edition)

A desktop application that converts PDF files into PNG or JPEG images.  
This edition uses **PyMuPDF (MuPDF engine)** for PDF rendering.

## Output
- Build output: `PDF2IMG_MUPDF.exe`
- Source entry: `main.py`

## License
This edition is distributed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.

- See `LICENSE_MUPDF.txt`
- Third-party notices: `NOTICE_MUPDF.txt`

## Build (Windows / PowerShell)

```powershell
pip install -r requirements_mupdf.txt

pyinstaller --onefile --noconsole --clean `
  --name "PDF2IMG_MUPDF" `
  --icon "icon.ico" `
  --add-data "web;web" `
  main.py
