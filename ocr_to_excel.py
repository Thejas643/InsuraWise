import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import pandas as pd
import os

# ✅ SET THIS to your tesseract path if needed
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        pix = page.get_pixmap(dpi=300)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        page_text = pytesseract.image_to_string(img)
        text += page_text + "\n"
    return text

def parse_fields(text):
    # Customize this mapping as per the actual words in your business statement format
    def find_value(keyword):
        for line in text.splitlines():
            if keyword.lower() in line.lower():
                parts = line.split(":")
                if len(parts) > 1:
                    return parts[1].strip()
        return "null"

    return {
        "Policy Number": find_value("Policy No"),
        "Insured Name": find_value("Insured Name"),
        "Vehicle Make": find_value("Make"),
        "Vehicle Model": find_value("Model"),
        "Variant": find_value("Variant"),
        "Year of Manufacture": find_value("Year of Manufacture"),
        "Registration Number": find_value("Registration Number"),
        "Fuel Type": find_value("Fuel Type"),
        "Engine Number": find_value("Engine Number"),
        "Chassis Number": find_value("Chassis Number"),
        "IDV (Rs.)": find_value("IDV"),
        "Insurer": find_value("Insurer"),
        "Policy Start Date": find_value("Start Date"),
        "Policy End Date": find_value("End Date"),
        "Policy Type": find_value("Policy Type"),
        "Remarks": "Policy valid. Document scanned via OCR." if "Policy" in text else "null"
    }

def process_pdfs(pdf_files):
    data = []
    for pdf in pdf_files:
        print(f"🔍 Processing: {pdf}")
        text = extract_text_from_pdf(pdf)
        fields = parse_fields(text)
        data.append(fields)
    return pd.DataFrame(data)

# Replace with your full paths
pdf_paths = [
    r"C:\Users\Theja\Downloads\COVERTON-AMARNATH POLICY.pdf",
    r"C:\Users\Theja\Downloads\120122523090022281.pdf"
]

df = process_pdfs(pdf_paths)

# Save to Excel with template columns
template_path = r"C:\Users\Theja\Downloads\Business Statement_Template.xlsx"
template_df = pd.read_excel(template_path)
columns_needed = template_df.columns.tolist()

# Make sure df has all required columns in the right order
for col in columns_needed:
    if col not in df.columns:
        df[col] = "null"
df = df[columns_needed]

output_path = r"C:\Users\Theja\Downloads\Final_Insurance_Report.xlsx"
df.to_excel(output_path, index=False)
print(f"✅ Excel saved to: {output_path}")