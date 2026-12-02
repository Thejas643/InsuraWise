# insurance_tables.py
# Contains table structures for vehicle and medical insurance policies

VEHICLE_TABLES = [
    ("Generic Information", ["Name", "Insurer"]),
    ("Insured Details", ["Insured Name", "Insured Address", "Contact No", "Email", "GSTIN"]),
    ("Insured Declared Value", ["Total IDV"]),
    ("Vehicle Details", ["Registration No", "Make/Model", "Year of Manufacture", "Chassis No", "Engine No", "Vehicle/Variant Type", "Fuel Type", "Cubic Capacity"]),
    ("Schedule of Premium", ["Own Damage", "Liability", "Total OD Premium", "Total TP Premium", "Net Premium", "GST(OD+TP)", "Total Payable"]),
    ("Policy Details", ["Policy no", "Type of Policy", "Period of cover", "Start Date", "End Date", "Date of Policy", "Expiry Date"]),
    ("Third Party Validity Details", ["Validity Period", "Policy No", "Insured Company", "Previous Policy No"]),
    ("Previous Policy Table", ["NCB%(percentage)", "Policy no", "Policy period"]),
    ("Agency Details", ["Agency Code", "Agency Name"]),
]

MEDICAL_TABLES = [
    ("Gross Premium and Stamp Duty", ["Gross Premium", "Stamp Duty"]),
    ("Risk Details", ["Emp/Dependant Name", "SI No", "No of Dependants"]),
    ("Installment Details", ["Inst No", "Installment %", "Amount", "Tax", "Total", "Remarks"]),
    ("Endorsement Schedule Details", ["Endorsement No", "Endorsement Date"]),
    ("Agent/Broker Details", ["Agent/Broker", "Address"]),
    ("Sales Channel Details", ["Sales Channel Code", "Name"]),
    ("Generic Information", ["Company Name", "Insured Name", "Insured Address", "Plan Type", "Endorsement Schedule(Y/N)"]),
    ("Individual Member Details and Insurance Cover", ["Sl no", "Name", "DOB and age", "Relation", "Occupation", "Gender", "Basic Cover Sum Insured(₹)", "Cumulative Bonus"]),
    ("Nominee Details", ["Name", "Relationship with Insured"]),
    ("Optional Copayment Details", ["Co Payment%"]),
    ("Amount Details", ["Premium", "Total Premium", "CGST", "SGST/UTGST", "IGST", "GST_TDS", "Recoverable Stamp Duty", "Total Amount", "GST"]),
    ("Insurer Details", ["Insured", "Issue Office Name", "Address", "Tel/Fax/Email", "GSTIN", "Agent No"]),
    ("Policy Details", ["Policy Name/Schedule", "Policy no", "Previous Policy No", "Period of Insurance", "Date of Insurance", "Start Date", "End Date", "Unique Invoice No"]),
    ("Member Details", ["Total Members Covered", "Total Self Covered", "Total Dependent Covered"]),
    ("Co-Insurance Details", ["Insurance Company", "Share(%)"]),
    ("Premium Details", ["Net Premium", "Gross Premium"]),
    ("GST Details", ["CGST", "SGST", "UGST", "IGST"]),
    ("TPA Details", ["TPA ID", "TPA Name", "TPA Address", "Telephone No", "Entity", "Email"]),
    ("Policy Conditions/Extensions/Endorsements", ["Full table raw"]),
    ("Third Party Details", ["Third Party Administrator"]),
    ("Intermediary/Agent Details", ["Name", "Contact No", "Email", "Health ID Cards", "Industry Type"]),
    ("Intermediary Details", ["Intermediary Name", "Code", "Contact Number"]),
    ("Other Insured Person's Details and Sum Insured", ["Name", "DOB", "Base Sum Insured", "Aggregate Deductible(₹)", "Unlimited Restored Add-on (Y/N)"]),
    ("Premium Details (All)", ["Full Table Raw"]),
    ("Insured Person's Premium Details", ["Name", "Relation", "Gender", "DOB", "Premium", "GST", "Total with GST", "ABHA ID"]),
    ("SCHEDULE OF BENEFITS", ["Full Table Raw"]),
    ("Policy Holder Policy Details (Repeated)", ["Policy Holder Name", "Policy Name/Schedule", "Policy Type", "Policy no", "Previous Policy No", "Period of Insurance", "Date of Insurance", "Start Date", "End Date", "Unique Invoice No"]),
] 