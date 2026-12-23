import os
import re
import uuid
from datetime import datetime
from io import BytesIO

from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from PIL import Image
import pytesseract
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-for-local-development")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

# Demo checklist only. Real export rules depend on product, destination and current standards.
DEMO_REQUIREMENTS = [
    ("Product name", "product_name"),
    ("Country of origin", "country_of_origin"),
    ("Net weight / quantity", "net_weight"),
    ("Batch / lot number", "batch_number"),
    ("Manufacturer name", "manufacturer"),
]

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_label_text(image_file):
    """Try OCR on the uploaded label. OCR is optional and may return imperfect text."""
    try:
        image_file.seek(0)
        image = Image.open(image_file).convert("RGB")
        text = pytesseract.image_to_string(image)
        image_file.seek(0)
        return text.strip(), None
    except pytesseract.pytesseract.TesseractNotFoundError:
        image_file.seek(0)
        return "", "Tesseract OCR is not installed. The checklist can still run using the form fields."
    except Exception:
        image_file.seek(0)
        return "", "The image could not be read by OCR. Please check the image and enter details manually."

def assess(product, ocr_text):
    """Transparent rule-based demo; not a legal or official certification decision."""
    combined = (product + "\n" + ocr_text).lower()
    checks = []
    for label, key in DEMO_REQUIREMENTS:
        value = product.get(key, "").strip()
        # A field is considered present if entered in the form OR found in OCR text.
        present = bool(value) or any(term in combined for term in {
            "product_name": ["product", "item"],
            "country_of_origin": ["country of origin", "made in", "origin"],
            "net_weight": ["net weight", "weight", "net wt", "quantity"],
            "batch_number": ["batch", "lot no", "lot number"],
            "manufacturer": ["manufacturer", "manufactured by", "producer"],
        }[key])
        checks.append({"label": label, "passed": present,
                       "note": "Information supplied or label keyword detected" if present
                       else "Not provided or not detected; verify manually"})
    passed = sum(1 for item in checks if item["passed"])
    score = round((passed / len(checks)) * 100)
    if score >= 80:
        status = "REVIEW CHECKLIST PASSED"
        status_class = "good"
    elif score >= 40:
        status = "REQUIRES REVIEW"
        status_class = "review"
    else:
        status = "POTENTIALLY INCOMPLETE"
        status_class = "bad"
    return checks, score, status, status_class

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        product = {
            "product_name": request.form.get("product_name", "").strip(),
            "category": request.form.get("category", "").strip(),
            "destination": request.form.get("destination", "").strip(),
            "country_of_origin": request.form.get("country_of_origin", "").strip(),
            "net_weight": request.form.get("net_weight", "").strip(),
            "batch_number": request.form.get("batch_number", "").strip(),
            "manufacturer": request.form.get("manufacturer", "").strip(),
        }
        image = request.files.get("label_image")
        ocr_text, ocr_warning = "", None

        if image and image.filename:
            if not allowed_file(image.filename):
                flash("Please upload a PNG, JPG, JPEG or WEBP image.", "error")
                return redirect(url_for("index"))
            ocr_text, ocr_warning = extract_label_text(image)

        checks, score, status, status_class = assess(product, ocr_text)
        report_id = "EQC-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6].upper()
        result = {
            "product": product, "checks": checks, "score": score,
            "status": status, "status_class": status_class,
            "report_id": report_id, "created": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "ocr_text": ocr_text, "ocr_warning": ocr_warning,
        }
        return render_template("index.html", result=result)
    return render_template("index.html", result=None)

@app.route("/download-report", methods=["POST"])
def download_report():
    fields = {
        "product_name": request.form.get("product_name", "Not provided"),
        "category": request.form.get("category", "Not provided"),
        "destination": request.form.get("destination", "Not provided"),
        "score": request.form.get("score", "0"),
        "status": request.form.get("status", "Requires review"),
        "report_id": request.form.get("report_id", "EQC-DEMO"),
        "created": request.form.get("created", datetime.now().strftime("%d %b %Y")),
    }
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 70
    pdf.setTitle("Export Quality Preliminary Assessment")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(55, y, "EXPORT QUALITY ASSESSMENT")
    y -= 28
    pdf.setFont("Helvetica", 10)
    pdf.drawString(55, y, "Academic prototype - preliminary checklist report only")
    y -= 35
    pdf.setFont("Helvetica-Bold", 11)
    for label, key in [("Report ID", "report_id"), ("Created", "created"),
                       ("Product", "product_name"), ("Category", "category"),
                       ("Destination", "destination"), ("Checklist score", "score"),
                       ("Assessment status", "status")]:
        pdf.drawString(55, y, f"{label}:")
        pdf.setFont("Helvetica", 11)
        pdf.drawString(190, y, str(fields[key])[:75])
        pdf.setFont("Helvetica-Bold", 11)
        y -= 24
    y -= 12
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(55, y, "Important limitation")
    y -= 20
    pdf.setFont("Helvetica", 9)
    lines = [
        "This report is generated by a student demonstration using a limited predefined checklist.",
        "It is not an official government certificate, legal opinion, laboratory test or guarantee",
        "of export eligibility. Requirements vary by product and destination and must be checked",
        "against current official rules by a qualified human reviewer."
    ]
    for line in lines:
        pdf.drawString(55, y, line)
        y -= 15
    pdf.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="export_quality_assessment.pdf",
                     mimetype="application/pdf")

@app.errorhandler(413)
def too_large(_error):
    flash("The image is too large. Please use an image smaller than 5 MB.", "error")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
