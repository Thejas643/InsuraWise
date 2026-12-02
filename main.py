from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
import sqlite3
import os
import shutil
import json
from typing import Optional, Dict, Any

app = FastAPI(
    title="CMIS Insurance PDF Processing API",
    description="API for extracting insurance policy data from PDFs using AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory="."), name="static")

DB_PATH = "insurance.db"

# API Key for CMIS integration
CMIS_API_KEY = "MY_API_KEY_HERE"

# Response models
class CMISResponse(BaseModel):
    policy_type: str
    total_fields_extracted: int
    all_extracted_fields: Dict[str, Any]
    non_null_fields: Dict[str, Any]
    non_null_count: int

def create_table_if_not_exists():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS policies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            insurer TEXT,
            details_json TEXT,
            pdf_path TEXT,
            submitted_at TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.on_event("startup")
def startup_event():
    create_table_if_not_exists()

@app.post("/submit-policy/")
async def submit_policy(data: dict):
    name = data.get("name", "null")
    insurer = data.get("insurer", "null")
    submitted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    other_details = {k: v for k, v in data.items() if k not in ["name", "insurer"]}
    other_details_str = str(other_details)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO policies (name, insurer, details_json, pdf_path, submitted_at) VALUES (?, ?, ?, ?, ?)",
        (name, insurer, other_details_str, data.get("pdf_path", "null"), submitted_at)
    )
    conn.commit()
    conn.close()
    return {"status": "success"}

@app.post("/upload-pdf/")
async def upload_pdf(file: UploadFile = File(...)):
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    filepath = os.path.join("uploaded_pdfs", filename)

    os.makedirs("uploaded_pdfs", exist_ok=True)
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"filename": filename}

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the CMIS frontend HTML page"""
    try:
        with open("cmis_frontend.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>CMIS Frontend not found. Please ensure cmis_frontend.html exists.</h1>")

@app.get("/cmis-upload", response_class=HTMLResponse)
async def cmis_frontend():
    """Serve the CMIS frontend HTML page at /cmis-upload"""
    try:
        with open("cmis_frontend.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>CMIS Frontend not found. Please ensure cmis_frontend.html exists.</h1>")

@app.get("/test", tags=["Test"])
async def test_connection():
    """Test endpoint to verify network connectivity"""
    return {"message": "CMIS API is working!", "status": "success", "timestamp": datetime.now().isoformat()}

async def verify_api_key(authorization: Optional[str] = Header(None)):
    """Verify the API key from Authorization header"""
    # For Swagger UI testing, allow requests without authorization
    if not authorization:
        # In production, you might want to keep this strict
        # For now, allow it for easier testing
        return True
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization format")
    
    api_key = authorization.replace("Bearer ", "")
    if api_key != CMIS_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return True

@app.post("/cmis-upload", response_model=CMISResponse, tags=["CMIS"])
async def cmis_upload(
    file: UploadFile = File(..., description="The insurance PDF file"),
    type: str = Form(..., description="Type of insurance", enum=["bike", "car", "scooter", "medical"]),
    authorization: Optional[str] = Header(None, description="Bearer token for API authentication (optional for testing)")
):
    """
    Upload an insurance PDF and get extracted fields as JSON.
    
    This endpoint processes insurance PDFs and extracts all relevant fields based on the insurance type.
    
    **Features:**
    - Supports vehicle insurance (bike, car, scooter) with 36+ fields
    - Supports medical insurance with 70+ fields
    - Returns complete JSON with all extracted data
    - Includes field counts and non-null field summaries
    
    **Response Format:**
    ```json
    {
      "policy_type": "bike",
      "total_fields_extracted": 36,
      "all_extracted_fields": {
        "Policy Number": "123456789",
        "Insured Name": "John Doe",
        "Registration Number": "KA01AB1234",
        ...
      },
      "non_null_fields": {
        "Policy Number": "123456789",
        "Insured Name": "John Doe"
      },
      "non_null_count": 2
    }
    ```
    
    **Error Responses:**
    - 400: Invalid or missing input (file type, insurance type)
    - 401: Unauthorized (invalid API key)
    - 500: Internal server error during processing
    """
    try:
        # Verify API key
        await verify_api_key(authorization)
        
        # Validate type field
        valid_types = ["bike", "car", "scooter", "medical"]
        if not type or type.lower() not in valid_types:
            raise HTTPException(
                status_code=400, 
                detail="Invalid or missing type. Must be one of: bike, car, scooter, medical"
            )
        
        # Validate file
        if not file or not file.filename:
            raise HTTPException(status_code=400, detail="Invalid or missing file")
        
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be a PDF")
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        filepath = os.path.join("uploaded_pdfs", filename)
        
        os.makedirs("uploaded_pdfs", exist_ok=True)
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Import required modules for extraction
        import sys
        sys.path.append('insura_frontend')
        
        try:
            from pdf_utils import extract_text_from_pdf
            from gemini_ai import extract_fields_from_text
        except ImportError as e:
            print(f"Import Error: {e}")
            raise HTTPException(status_code=500, detail=f"Module import error: {str(e)}")
        
        # Extract text from PDF
        try:
            raw_text = extract_text_from_pdf(filepath)
            if not raw_text:
                raise HTTPException(status_code=500, detail="Failed to extract text from PDF")
        except Exception as e:
            print(f"PDF Text Extraction Error: {e}")
            raise HTTPException(status_code=500, detail=f"PDF text extraction failed: {str(e)}")
        
        # Determine insurance type for extraction
        if type.lower() in ["bike", "car", "scooter"]:
            insurance_type = "vehicle"
        else:  # medical
            insurance_type = "medical"
        
        # Extract fields using existing logic
        try:
            extracted_data = extract_fields_from_text(raw_text, insurance_type)
            if not extracted_data:
                raise HTTPException(status_code=500, detail="Failed to extract policy data")
        except Exception as e:
            print(f"Field Extraction Error: {e}")
            raise HTTPException(status_code=500, detail=f"Field extraction failed: {str(e)}")
        
        # Return ALL extracted fields in raw JSON format
        # Include all fields from all tables (40+ for vehicle, 90+ for medical)
        clean_response = {
            "policy_type": type.lower(),
            "total_fields_extracted": len(extracted_data),
            "all_extracted_fields": {}
        }
        
        # Add ALL extracted fields to the response (including null/empty values)
        for key, value in extracted_data.items():
            # Keep original field names as they appear in the PDF
            clean_response["all_extracted_fields"][key] = value
        
        # Also add a summary of non-null fields for convenience
        non_null_fields = {}
        for key, value in extracted_data.items():
            if value is not None and value != "" and value != "null":
                non_null_fields[key] = value
        
        clean_response["non_null_fields"] = non_null_fields
        clean_response["non_null_count"] = len(non_null_fields)
        
        # Add Coverton imp_keys section with field mappings
        coverton_imp_keys = {}
        
        # Field mappings as specified
        if extracted_data.get("Insurer"):
            coverton_imp_keys["insuranceCompany"] = extracted_data["Insurer"]
        
        coverton_imp_keys["category"] = type.lower()  # bike, car, scooter, medical
        
        if extracted_data.get("Make/Model"):
            coverton_imp_keys["product"] = extracted_data["Make/Model"]
        
        if extracted_data.get("Policy no"):
            coverton_imp_keys["policyno"] = extracted_data["Policy no"]
        
        # Extract lastName from Insured Name (if multiple names) - exclude Mr/Mrs
        if extracted_data.get("Insured Name"):
            insured_name = extracted_data["Insured Name"]
            # Remove Mr/Mrs/Ms from the name
            name_clean = insured_name.replace("MR ", "").replace("MRS ", "").replace("MS ", "").replace("Mr ", "").replace("Mrs ", "").replace("Ms ", "")
            name_parts = name_clean.split()
            if len(name_parts) > 1:
                coverton_imp_keys["lastName"] = name_parts[-1]  # Last name
            else:
                coverton_imp_keys["lastName"] = name_clean
        else:
            coverton_imp_keys["lastName"] = None
        
        # Extract firstName from Insured Name (first word) - exclude Mr/Mrs
        if extracted_data.get("Insured Name"):
            insured_name = extracted_data["Insured Name"]
            # Remove Mr/Mrs/Ms from the name
            name_clean = insured_name.replace("MR ", "").replace("MRS ", "").replace("MS ", "").replace("Mr ", "").replace("Mrs ", "").replace("Ms ", "")
            name_parts = name_clean.split()
            if name_parts:
                coverton_imp_keys["firstName"] = name_parts[0]  # First name
            else:
                coverton_imp_keys["firstName"] = name_clean
        else:
            coverton_imp_keys["firstName"] = None
        
        # Extract DOB (this would need to be in the PDF)
        if extracted_data.get("DOB and age"):
            coverton_imp_keys["dob"] = extracted_data["DOB and age"]
        else:
            coverton_imp_keys["dob"] = None
        
        if extracted_data.get("Email"):
            coverton_imp_keys["emailId"] = extracted_data["Email"]
        
        if extracted_data.get("Contact No"):
            coverton_imp_keys["phoneNo"] = extracted_data["Contact No"]
        
        # Split address into lane1 and lane2
        if extracted_data.get("Insured Address"):
            address = extracted_data["Insured Address"]
            address_parts = address.split(",", 1)
            if len(address_parts) > 1:
                coverton_imp_keys["lane1"] = address_parts[0].strip()
                coverton_imp_keys["lane2"] = address_parts[1].strip()
            else:
                coverton_imp_keys["lane1"] = address
                coverton_imp_keys["lane2"] = ""
        
        # Extract area from address
        if extracted_data.get("Insured Address"):
            address = extracted_data["Insured Address"].lower()
            areas = [
                "anna nagar", "basin bridge", "broadway", "ennore", "erukanchery", "george town",
                "icf colony", "jamalia", "kathirvedu", "kathivakkam", "kodungaiyur", "korukkupet",
                "kosapet", "lakshmipuram", "madhavaram", "madhavaram milk colony", "m.k.b. nagar",
                "manali", "manali new town", "manjambakkam", "mannadi", "mathur mmda", "minjur",
                "moolakadai", "naravarikuppam", "new washermenpet", "old washermenpet", "otteri",
                "park town", "parry's corner", "pattalam", "perambur", "periamet", "ponniammanmedu",
                "pulianthope", "puzhal", "red hills", "royapuram", "royapettah", "selavoyal", "sembiam", "surapet",
                "t.v.k. nagar", "tiruvottiyur", "tondiarpet", "vallalar nagar", "villivakkam",
                "adambakkam", "adyar", "alandur", "besant nagar", "chetpet", "chromepet", "egmore",
                "gopalapuram", "guindy", "hastinapuram", "injambakkam", "irumbuliyur", "kadaperi",
                "keelkattalai", "kolappakkam", "kottivakkam", "kovilambakkam", "madipakkam",
                "mambakkam", "medavakkam", "mudichur", "mylapore", "nagalkeni", "nanganallur",
                "neelankarai", "palavakkam", "pallavaram", "pallikaranai", "pammal", "pazhavanthangal",
                "peerkankaranai", "perungalathur", "perungudi", "pozhichur", "pudupet", "saidapet",
                "selaiyur", "sholinganallur", "tambaram", "taramani", "teynampet", "thiruvanmiyur",
                "thoraipakkam", "thousand lights", "triplicane", "t. nagar", "vandalur",
                "varadharajapuram", "velachery", "west mambalam", "alapakkam", "alwarthirunagar",
                "ambattur", "aminjikarai", "arumbakkam", "ashok nagar", "avadi", "ayanavaram",
                "ayappakkam", "cmda colony", "defence colony", "gerugambakkam", "iyyapanthangal",
                "karambakkam", "k.k. nagar", "korattur", "kovur", "koyambedu", "kundrathur",
                "maduravoyal", "mangadu", "mannurpet", "m.g.r. garden", "m.g.r. nagar", "mogappair",
                "mowlivakkam", "mugalivakkam", "nandambakkam", "nerkundrum", "nesapakkam",
                "nolambur", "padi", "pattabiram", "poonamallee", "porur", "pudur", "ramapuram",
                "saligramam", "sikkarayapuram", "thirumangalam", "thirumazhisai", "thirumullaivayal",
                "thirunindravur", "thiruverkadu", "vadapalani", "valasaravakkam", "virugambakkam"
            ]
            
            found_area = ""
            for area in areas:
                if area in address:
                    found_area = area.title()
                    break
            
            if found_area:
                coverton_imp_keys["area"] = found_area
            else:
                coverton_imp_keys["area"] = None  # No default, let it be null if not found
        else:
            coverton_imp_keys["area"] = None
        
        # Extract state (usually Tamil Nadu)
        if extracted_data.get("Insured Address"):
            address = extracted_data["Insured Address"].lower()
            if "tamil nadu" in address or "tamilnadu" in address:
                coverton_imp_keys["state"] = "Tamil Nadu"
            elif "karnataka" in address:
                coverton_imp_keys["state"] = "Karnataka"
            elif "andhra pradesh" in address:
                coverton_imp_keys["state"] = "Andhra Pradesh"
            else:
                coverton_imp_keys["state"] = "Tamil Nadu"  # Default
        
        # Extract pincode (6 digits starting with 600)
        if extracted_data.get("Insured Address"):
            import re
            address = extracted_data["Insured Address"]
            pincode_match = re.search(r'\b6\d{5}\b', address)
            if pincode_match:
                coverton_imp_keys["pincode"] = pincode_match.group()
            else:
                coverton_imp_keys["pincode"] = None
        else:
            coverton_imp_keys["pincode"] = None
        
        # Extract Aadhar Number (12 digits)
        adhar_found = None
        for key, value in extracted_data.items():
            if value and isinstance(value, str):
                import re
                # Look for 12-digit Aadhar numbers
                adhar_match = re.search(r'\b\d{4}\s\d{4}\s\d{4}\b', value)
                if adhar_match:
                    adhar_found = adhar_match.group().replace(" ", "")
                    break
        coverton_imp_keys["adharNo"] = adhar_found
        
        # Extract PAN Number (10 alphanumeric characters)
        pan_found = None
        for key, value in extracted_data.items():
            if value and isinstance(value, str):
                import re
                # Look for PAN pattern: 5 letters + 4 numbers + 1 letter
                pan_match = re.search(r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b', value.upper())
                if pan_match:
                    pan_found = pan_match.group()
                    break
        coverton_imp_keys["panNo"] = pan_found
        
        # Add remarks field (always present, can be null)
        coverton_imp_keys["remarks"] = None
        
        # Product classification
        if type.lower() in ["bike", "car", "scooter"]:
            coverton_imp_keys["product"] = "Motor"
        elif type.lower() == "medical":
            coverton_imp_keys["product"] = "Health"
        else:
            coverton_imp_keys["product"] = "Motor"  # Default
        
        # Sub-product
        coverton_imp_keys["subProduct"] = type.lower()
        
        # Policy dates
        if extracted_data.get("Date of Policy"):
            coverton_imp_keys["policyissuedDate"] = extracted_data["Date of Policy"]
        else:
            coverton_imp_keys["policyissuedDate"] = None
        
        if extracted_data.get("Start Date"):
            coverton_imp_keys["commenceMentDate"] = extracted_data["Start Date"]
        else:
            coverton_imp_keys["commenceMentDate"] = None
        
        if extracted_data.get("End Date"):
            coverton_imp_keys["policyEndDate"] = extracted_data["End Date"]
        else:
            coverton_imp_keys["policyEndDate"] = None
        
        # Financial fields
        if extracted_data.get("Total IDV"):
            coverton_imp_keys["sumInsuredIdv"] = extracted_data["Total IDV"]
        else:
            coverton_imp_keys["sumInsuredIdv"] = None
        
        if extracted_data.get("Total Premium"):
            coverton_imp_keys["grossPremium"] = extracted_data["Total Premium"]
        else:
            coverton_imp_keys["grossPremium"] = None
        
        # GST percentage calculation
        if extracted_data.get("GST(OD+TP)") and extracted_data.get("Net Premium"):
            try:
                gst_amount = float(extracted_data["GST(OD+TP)"].replace(",", "").replace("₹", ""))
                net_premium = float(extracted_data["Net Premium"].replace(",", "").replace("₹", ""))
                if net_premium > 0:
                    gst_percentage = (gst_amount / net_premium) * 100
                    coverton_imp_keys["gstPercentage"] = f"{gst_percentage:.2f}%"
            except:
                coverton_imp_keys["gstPercentage"] = "18%"  # Default GST
        
        # Add the Coverton imp_keys section to the response
        clean_response["Coverton imp_keys"] = coverton_imp_keys
        
        return JSONResponse(
            status_code=200,
            content=clean_response
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error for debugging (in production, use proper logging)
        print(f"CMIS Upload Error: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Internal server error during PDF processing"
        )
