# insura_frontend/gemini_ai.py
import os
import google.generativeai as genai
import json

# ✅ RECOMMENDED: Use env var for API key
genai.configure(api_key="AIzaSyBHl3haIlj3rVLIRtfQnPuaMH0raqU6p5Y")

model = genai.GenerativeModel(model_name="models/gemini-1.5-pro")

def extract_fields_from_text(text, insurance_type):
    # List all required fields for each insurance type
    if insurance_type.lower() == "vehicle":
        fields = [
            "Name", "Insurer", "Insured Name", "Insured Address", "Contact No", "Email", "GSTIN",
            "Total IDV", "Registration No", "Make/Model", "Year of Manufacture", "Chassis No", "Engine No",
            "Vehicle/Variant Type", "Fuel Type", "Cubic Capacity", "Own Damage", "Liability", "Total OD Premium",
            "Total TP Premium", "Net Premium", "GST(OD+TP)", "Total Payable", "Policy no", "Type of Policy",
            "Period of cover", "Start Date", "End Date", "Date of Policy", "Expiry Date", "Validity Period",
            "Insured Company", "Previous Policy Number", "NCB%(percentage)", "Policy period",
            "Agency Code", "Agency Name"
        ]
        prompt = (
            f"You are an expert in reading {insurance_type} insurance PDFs.\n"
            f"Extract the following fields from the text. Return a flat JSON object with these fields as keys. "
            f"If a field is not found, set its value to null. "
            f"IMPORTANT: Policy numbers may appear as 'Policy no', 'Policy Number', 'Policy #', or similar. Extract the value next to these keywords from anywhere in the document, especially at the top or in the Policy Details section. "
            f"CRITICAL: For the Previous Policy Table, extract ONLY the 'Previous Policy Number' (NOT the current policy number). "
            f"Look for sections titled 'Previous Policy', 'Previous Policy Details', 'Previous Policy No', or similar. "
            f"The Previous Policy Number is DIFFERENT from the current policy number. "
            f"Only return the JSON, no markdown or explanation.\n"
            f"Fields: {fields}\n"
            f"Text:\n{text}"
        )
    else:
        fields = [
            "Gross Premium", "Stamp Duty", "Emp/Dependant Name", "SI No", "No of Dependants", "Inst No",
            "Installment %", "Amount", "Tax", "Total", "Remarks", "Endorsement No", "Endorsement Date",
            "Agent/Broker", "Address", "Sales Channel Code", "Name", "Insured Name", "Insured Address",
            "Plan Type", "Endorsement Schedule(Y/N)", "Sl no", "DOB and age", "Relation", "Occupation",
            "Gender", "Basic Cover Sum Insured(₹)", "Cumulative Bonus", "Relationship with Insured",
            "Co Payment%", "Premium", "Total Premium", "CGST", "SGST/UTGST", "IGST", "GST_TDS",
            "Recoverable Stamp Duty", "Total Amount", "GST", "Insured", "Issue Office Name", "Tel/Fax/Email",
            "GSTIN", "Agent No", "Policy Name/Schedule", "Policy no", "Previous Policy No",
            "Period of Insurance", "Date of Insurance", "Start Date", "End Date", "Unique Invoice No",
            "Total Members Covered", "Total Self Covered", "Total Dependent Covered", "Insurance Company",
            "Share(%)", "Net Premium", "Gross Premium", "CGST", "SGST", "UGST", "IGST", "TPA ID",
            "TPA Name", "TPA Address", "Telephone No", "Entity", "Email", "Third Party Administrator",
            "Health ID Cards", "Industry Type", "Intermediary Name", "Code", "Contact Number",
            "Base Sum Insured", "Aggregate Deductible(₹)", "Unlimited Restored Add-on (Y/N)",
            "ABHA ID", "Policy Holder Name", "Individual Member Details and Insurance Cover",
            "Particulars of the Persons covered"
        ]
        prompt = (
            f"You are an expert in reading medical insurance PDFs.\n"
            f"Extract the following fields from the text. Return a flat JSON object with these fields as keys. "
            f"If a field is not found, set its value to null. "
            f"Be very thorough and accurate. Look for all tables, forms, and structured data. "
            f"Pay special attention to: Policy Conditions/Extensions/Endorsements, Premium Details, SCHEDULE OF BENEFITS tables. "
            f"IMPORTANT: For company name/insurer, look at the TOP of the document for prominent company names like 'The Oriental Insurance Company Limited', 'Bajaj Allianz', etc. "
            f"These are usually displayed prominently in headers or at the top of the page, not in tables. "
            f"CRITICAL: Look for sections like 'Policy Conditions', 'Extensions', 'Endorsements', 'Premium Details', 'SCHEDULE OF BENEFITS' and extract ALL text from these sections. "
            f"IMPORTANT GST LOGIC: If CGST is present, then IGST should be null. If IGST is present, then CGST should be null. They are mutually exclusive. "
            f"For the section 'Individual member details and Individual cover', if you see a table, extract it as a list of dictionaries, one per member, with keys: S.No, Name, DOB and age, Relation, Occupation, Gender, Basic Cover Sum Insured(₹), Cumulative Bonus. "
            f"Look for 'Particulars of the Persons covered' table and extract all member details from it. "
            f"ENHANCED AI ANALYSIS: Use advanced pattern recognition to identify and extract structured data from complex tables. "
            f"Look for patterns in formatting, alignment, and data relationships to improve extraction accuracy. "
            f"Extract ALL available information from tables and forms. "
            f"Only return the JSON, no markdown or explanation.\n"
            f"Fields: {fields}\n"
            f"Text:\n{text}"
        )
    response = model.generate_content(prompt)
    raw = response.text.strip("` \n") if response and response.text else "{}"
    if raw.lower().startswith("json"):
        raw = raw[4:].strip()
    try:
        data = json.loads(raw)
        # Flatten if nested
        flat = {}
        for f in fields:
            flat[f] = data.get(f, None)
        # Debug: print the extracted value for Individual Member Details and Insurance Cover
        print('DEBUG: Extracted Individual Member Details and Insurance Cover:', flat.get('Individual Member Details and Insurance Cover'))

        # Fallback parser for company name from header
        def extract_company_name_from_header(text):
            import re
            # Look for common insurance company names in the first few lines
            lines = text.split('\n')[:20]  # Check first 20 lines
            company_patterns = [
                r'(The Oriental Insurance Company Limited)',
                r'(Bajaj Allianz General Insurance)',
                r'(ICICI Lombard General Insurance)',
                r'(HDFC ERGO General Insurance)',
                r'(New India Assurance)',
                r'(United India Insurance)',
                r'(National Insurance Company)',
                r'(Star Health and Allied Insurance)',
                r'(Max Bupa Health Insurance)',
                r'(Cigna TTK Health Insurance)',
                r'([A-Z][a-z\s]+Insurance Company)',
                r'([A-Z][a-z\s]+Insurance Limited)'
            ]
            
            for line in lines:
                for pattern in company_patterns:
                    match = re.search(pattern, line, re.IGNORECASE)
                    if match:
                        return match.group(1).strip()
            
            # If not found in patterns, look for any line containing "Insurance Company" or "Insurance Limited"
            for line in lines:
                if re.search(r'Insurance Company|Insurance Limited', line, re.IGNORECASE):
                    # Extract the company name from the line
                    company_match = re.search(r'([A-Z][a-zA-Z\s]+(?:Insurance Company|Insurance Limited))', line)
                    if company_match:
                        return company_match.group(1).strip()
            
            # More aggressive search - look for any line with "Insurance" in the first 30 lines
            lines = text.split('\n')[:30]
            for line in lines:
                if 'Insurance' in line and len(line.strip()) > 10:
                    # Extract the full company name
                    words = line.strip().split()
                    company_words = []
                    for word in words:
                        if 'Insurance' in word or 'Company' in word or 'Limited' in word:
                            company_words.append(word)
                        elif company_words:  # If we've started collecting company words
                            company_words.append(word)
                    if company_words:
                        return ' '.join(company_words)
            
            return None

        # Fallback parser for Individual Member Details and Insurance Cover
        def fallback_parse_member_details(text):
            import re
            # Find the section title (case-insensitive, allow some variation)
            pattern = re.compile(r"individual member details.*individual cover", re.IGNORECASE)
            match = pattern.search(text)
            if not match:
                return None
            start = match.end()
            lines = text[start:].splitlines()
            lines = [l.strip() for l in lines if l.strip()]
            # Find the header row (look for S.No or similar)
            header_idx = None
            for i, line in enumerate(lines):
                if re.search(r"s\.no", line, re.IGNORECASE):
                    header_idx = i
                    break
            if header_idx is None:
                return None
            # Assume next 7-8 lines are headers, then data rows
            headers = re.split(r'\s{2,}|\t', lines[header_idx])
            # Try to parse rows until next section or a gap
            members = []
            for row in lines[header_idx+1:]:
                # Stop if we hit another section title or a long gap
                if re.match(r'^[A-Z][A-Za-z\-/ ]{3,}:$', row):
                    break
                columns = re.split(r'\s{2,}|\t', row)
                if len(columns) >= 6:  # Heuristic: at least 6 columns for a member row
                    member = {}
                    for h, v in zip(headers, columns):
                        member[h.strip()] = v.strip()
                    members.append(member)
            return members if members else None

        # If LLM extraction failed or is not a list, use fallback
        member_section = flat.get('Individual Member Details and Insurance Cover')
        if not member_section or not isinstance(member_section, list):
            fallback = fallback_parse_member_details(text)
            if fallback:
                flat['Individual Member Details and Insurance Cover'] = fallback
        
        # Fallback for company name if it's null
        if not flat.get('Insurance Company') or flat.get('Insurance Company') == 'null':
            company_name = extract_company_name_from_header(text)
            if company_name:
                flat['Insurance Company'] = company_name
                # Also set it in Generic Information table
                flat['Company Name'] = company_name
        
        # Fallback for missing sections
        def extract_missing_sections(text):
            import re
            sections = {}
            
            # Look for Policy Conditions/Extensions/Endorsements
            policy_conditions = re.search(r'Policy Conditions.*?(?=\n\n|\n[A-Z]|$)', text, re.DOTALL | re.IGNORECASE)
            if policy_conditions:
                sections['Policy Conditions'] = policy_conditions.group(0).strip()
            
            # Look for Premium Details
            premium_details = re.search(r'Premium Details.*?(?=\n\n|\n[A-Z]|$)', text, re.DOTALL | re.IGNORECASE)
            if premium_details:
                sections['Premium Details'] = premium_details.group(0).strip()
            
            # Look for SCHEDULE OF BENEFITS
            benefits = re.search(r'SCHEDULE OF BENEFITS.*?(?=\n\n|\n[A-Z]|$)', text, re.DOTALL | re.IGNORECASE)
            if benefits:
                sections['SCHEDULE OF BENEFITS'] = benefits.group(0).strip()
            
            return sections
        
        # Extract particulars table
        def extract_particulars_table(text):
            import re
            # Look for "Particulars of the Persons covered" section
            pattern = r'Particulars of the Persons covered.*?(?=\n\n|\n[A-Z]|$|Total Sum Insured)'
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                return match.group(0).strip()
            return None
        
        # Extract GST value
        def extract_gst_value(text):
            import re
            # Look for GST in various formats
            gst_patterns = [
                r'GST[:\s]*([0-9,]+)',
                r'([0-9,]+)[\s]*GST',
                r'Tax[:\s]*([0-9,]+)',
                r'([0-9,]+)[\s]*Tax'
            ]
            
            for pattern in gst_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
            
            # Look for Tax field in Installment Details (which is often GST)
            tax_match = re.search(r'Tax[:\s]*([0-9,]+)', text, re.IGNORECASE)
            if tax_match:
                return tax_match.group(1).strip()
            
            # If CGST is present, use that as GST
            if flat.get('CGST') and flat.get('CGST') != 'null':
                return flat.get('CGST')
            # If IGST is present, use that as GST
            elif flat.get('IGST') and flat.get('IGST') != 'null':
                return flat.get('IGST')
            
            return None
        
        # Extract Stamp Duty value
        def extract_stamp_duty(text):
            import re
            # Look for Stamp Duty in various formats
            stamp_patterns = [
                r'Stamp Duty[:\s]*([0-9]+)',
                r'([0-9]+)[\s]*Stamp Duty',
                r'Stamp[:\s]*([0-9]+)',
                r'([0-9]+)[\s]*Stamp'
            ]
            
            for pattern in stamp_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
            
            return None
        
        # Extract missing sections and add to flat
        missing_sections = extract_missing_sections(text)
        for section_name, content in missing_sections.items():
            if content:
                flat[section_name] = content
        
        # Fix GST logic - if CGST is present, IGST should be null
        if flat.get('CGST') and flat.get('CGST') != 'null' and flat.get('CGST') != None:
            flat['IGST'] = None
            # Set GST to CGST value
            flat['GST'] = flat['CGST']
        elif flat.get('IGST') and flat.get('IGST') != 'null' and flat.get('IGST') != None:
            # If IGST is present, CGST should be null
            flat['CGST'] = None
            # Set GST to IGST value
            flat['GST'] = flat['IGST']
        
        # Ensure company name is properly mapped
        if flat.get('Insurance Company') and flat.get('Insurance Company') != 'null':
            flat['Company Name'] = flat['Insurance Company']
        elif flat.get('Company Name') and flat.get('Company Name') != 'null':
            flat['Insurance Company'] = flat['Company Name']
        
        # Extract particulars table if missing
        if not flat.get('Particulars of the Persons covered') or flat.get('Particulars of the Persons covered') == 'null':
            particulars = extract_particulars_table(text)
            if particulars:
                flat['Particulars of the Persons covered'] = particulars
        
        # Extract GST field if missing
        if not flat.get('GST') or flat.get('GST') == 'null':
            gst_value = extract_gst_value(text)
            if gst_value:
                flat['GST'] = gst_value
        
        # Extract Stamp Duty field if missing
        if not flat.get('Stamp Duty') or flat.get('Stamp Duty') == 'null':
            stamp_duty_value = extract_stamp_duty(text)
            if stamp_duty_value:
                flat['Stamp Duty'] = stamp_duty_value
        
        # After flattening fields, add fallback mapping and regex extraction
        import re
        
        # Enhanced AI analysis for policy numbers with fallback
        if not flat.get('Policy no') or flat.get('Policy no') in [None, '', 'null']:
            # Try multiple patterns for current policy number
            policy_patterns = [
                r'(Policy\s*(no|number|#)\s*[:\-]?\s*)([A-Za-z0-9/\-]+)',
                r'(Current\s*Policy\s*(no|number|#)\s*[:\-]?\s*)([A-Za-z0-9/\-]+)',
                r'(Policy\s*Number\s*[:\-]?\s*)([A-Za-z0-9/\-]+)'
            ]
            for pattern in policy_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    flat['Policy no'] = match.group(3).strip() if len(match.groups()) > 2 else match.group(2).strip()
                    break
        
        # Enhanced AI analysis for previous policy number with fallback
        if not flat.get('Previous Policy Number') or flat.get('Previous Policy Number') in [None, '', 'null']:
            # Try multiple patterns for previous policy number
            prev_policy_patterns = [
                r'(Previous\s*Policy\s*(no|number|#)\s*[:\-]?\s*)([A-Za-z0-9/\-]+)',
                r'(Previous\s*Policy\s*Number\s*[:\-]?\s*)([A-Za-z0-9/\-]+)',
                r'(Previous\s*Policy\s*[:\-]?\s*)([A-Za-z0-9/\-]+)',
                r'(Previous\s*[:\-]?\s*)([A-Za-z0-9/\-]+)'
            ]
            for pattern in prev_policy_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    flat['Previous Policy Number'] = match.group(3).strip() if len(match.groups()) > 2 else match.group(2).strip()
                    break
        
        # Ensure Previous Policy Table shows the correct previous policy number
        if flat.get('Previous Policy Number') and flat.get('Previous Policy Number') not in [None, '', 'null']:
            # This ensures the Previous Policy Table shows the previous policy number, not the current one
            flat['Policy no (Previous Policy Table)'] = flat['Previous Policy Number']
        
        # Fallback mapping for current policy number
        if not flat.get('Policy no') and flat.get('Current Policy Number'):
            flat['Policy no'] = flat['Current Policy Number']

        return flat
    except Exception:
        # If parsing fails, return all fields as null
        return {f: None for f in fields}

def analyze_policy_with_gemini(data, insurance_type):
    prompt = (
        f"You are an expert insurance advisor. Analyze the following {insurance_type} insurance policy data (JSON):\n"
        f"{json.dumps(data, indent=2)}\n"
        f"1. List 3 Pros of this policy (compared to typical policies in the market).\n"
        f"2. List 3 Cons of this policy (compared to typical policies in the market).\n"
        f"3. Suggest 3 actionable improvements or alternatives for the customer (be specific, compare with best-in-class policies if possible).\n"
        f"4. Give 2-3 real-world examples of better insurance policies (from well-known insurers in India) with their key features and why they are better. Use only up-to-date, web-searchable information.\n"
        f"Format your answer as:\n"
        f"Pros:\n- ...\nCons:\n- ...\nSuggestions:\n- ...\nBetter Policy Examples:\n- ...\n"
        f"Only output the lists, no extra explanation."
    )
    response = model.generate_content(prompt)
    pros, cons, suggestions, examples = [], [], [], []
    current = None
    for line in (response.text or "").strip().splitlines():
        l = line.strip()
        if l.lower().startswith("pros"):
            current = pros
        elif l.lower().startswith("cons"):
            current = cons
        elif l.lower().startswith("suggestions"):
            current = suggestions
        elif l.lower().startswith("better policy examples"):
            current = examples
        elif l.startswith("-") or l.startswith("•"):
            if current is not None:
                current.append(l.lstrip("-• ").strip())
    if not pros:
        pros = ["No pros identified."]
    if not cons:
        cons = ["No cons identified."]
    if not suggestions:
        suggestions = ["No suggestions available."]
    if not examples:
        examples = ["No better policy examples found."]
    return pros[:3], cons[:3], suggestions[:3], examples[:3]