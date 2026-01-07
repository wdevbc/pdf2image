# PDF2IMG (PDFium Edition)

PDF to PNG/JPEG converter built with PDFium.

## License
This edition is distributed under the terms described in `LICENSE_PDFIUM.txt`.

## Build
```powershell
pip install -r requirements_pdfium.txt

pyinstaller --onefile --noconsole `
  --name "PDF2IMG_PDFIUM" `
  --icon "icon.ico" `
  --add-data "web;web" `
  main2.py
