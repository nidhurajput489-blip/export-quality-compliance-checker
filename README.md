# AI-Powered Export Quality Compliance Checker

A beginner-friendly Flask web prototype based on the uploaded project synopsis.

## What works in this prototype
- Product detail form
- Product/packaging image upload (PNG/JPG/JPEG/WEBP, up to 5 MB)
- Optional OCR text extraction using Tesseract
- Transparent five-item demonstration checklist
- Preliminary score and status
- Downloadable PDF assessment report with a unique report ID
- Responsive interface

## Important limitations
This is an academic prototype, not an official export certificate or legal compliance decision. The five checks are demonstration rules, not a complete export standard. The OCR keyword checks can miss information or produce false matches. Image upload does not currently perform trained visual defect detection. A qualified human reviewer must verify results against current official requirements for the product and destination.

## 1. Install the tools
1. Install Python 3.11 or newer from https://www.python.org/downloads/
2. During Windows installation, tick **Add Python to PATH**.
3. Install Visual Studio Code from https://code.visualstudio.com/
4. (Optional for OCR) Install the Tesseract OCR engine:
   - Windows builds: https://github.com/UB-Mannheim/tesseract/wiki
   - After installation, if Python cannot find it, add its installation folder to Windows PATH or set `pytesseract.pytesseract.tesseract_cmd` in `app.py` to the full `tesseract.exe` path.

## 2. Open the project
1. Extract the ZIP file.
2. Open VS Code.
3. Select **File → Open Folder**.
4. Choose the `export-quality-compliance-checker` folder.
5. Open **Terminal → New Terminal**.

## 3. Create a virtual environment
Windows PowerShell:
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, use Command Prompt:
```bat
py -m venv venv
venv\Scripts\activate.bat
```

## 4. Install Python packages
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Run the website locally
```bash
python app.py
```
Open this address in your browser:
`http://127.0.0.1:5000`

Try sample values:
- Product name: Organic Basmati Rice
- Category: Food and Agriculture
- Destination: United Arab Emirates
- Country of origin: India
- Net weight: 5 kg
- Batch number: BATCH-2026-01
- Manufacturer: Example Foods Pvt. Ltd.

Upload a clear sample label image, then click **Run preliminary check**. If Tesseract is installed, the app attempts OCR. If not, the form-based checklist still works.

## 6. Understand where each file is stored
```text
export-quality-compliance-checker/
├── app.py                  # Flask backend, checklist and PDF generation
├── requirements.txt        # Python packages
├── README.md               # Instructions
├── .gitignore              # Files Git should ignore
├── templates/
│   └── index.html          # Website page and form
└── static/
    ├── style.css           # Website design
    └── script.js           # Small browser interactions
```

## 7. Upload to GitHub
1. Sign in at https://github.com/
2. Click **New repository**.
3. Name it `export-quality-compliance-checker`.
4. Choose Public or Private according to your course requirements.
5. Create the repository.
6. Upload the project files and folders, preserving the structure above.
7. Do not upload your `venv` folder, `.env` file, private data or API keys.
8. Commit the files.

## 8. Hosting: important distinction
GitHub Pages hosts static HTML/CSS/JavaScript only. This project uses a Python Flask backend, so GitHub Pages alone will not run its upload, OCR and PDF routes.

For a live demo, deploy the Flask app to a Python web host such as Render:
1. Push this repository to GitHub.
2. Sign in at https://render.com/ and create a new **Web Service**.
3. Connect your GitHub repository.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Deploy and open the URL provided by the host.
7. If enabling OCR on the host, install the Tesseract system package using that host's supported configuration.

Free hosting plans and availability can change. Do not assume uploaded files or generated reports persist between deployments.

## Next development stages
1. Define destination- and product-specific compliance rules from verified official sources.
2. Add robust OCR preprocessing and manual correction of extracted text.
3. Add a validated image-analysis model and a representative, appropriately licensed dataset.
4. Add database storage only after defining privacy, consent, retention and access controls.
5. Add authentication, audit logs, testing and human review workflows.
6. Keep any secret API keys in server-side environment variables, never in browser JavaScript or a public GitHub repository.
