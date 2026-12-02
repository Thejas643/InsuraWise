import pandas as pd
import shutil
import os
from datetime import datetime

TEMPLATE_PATH = "Business Statement_Template.xlsx"

def create_excel_with_template(filtered_records, output_path="filtered_policies.xlsx"):
    if not os.path.exists(TEMPLATE_PATH):
        raise FileNotFoundError("Business Statement_Template.xlsx not found")

    # Copy the template
    shutil.copyfile(TEMPLATE_PATH, output_path)

    # Load template (write to the first sheet)
    df = pd.read_excel(output_path)
    start_row = 1  # Assuming row 0 is header

    for idx, record in enumerate(filtered_records, start=1):
        row = {
            "S.No.": idx,
            "Date": datetime.now().strftime("%d-%m-%Y %H:%M"),
            "Insured Name": record.get("name", "null"),
            "Consultant Name": "",  # Optional field
            "Contact Number": record.get("contact_number", "null"),
            "Mail ID": record.get("email", "null"),
            "Policy Type": record.get("policy_type", "null"),
            "Insurer Name": record.get("insurer", "null"),
            "Policy No": record.get("policy_number", "null"),
            "Policy Period": record.get("period_of_cover", "null"),
            "Risk Coverage": "",  # Optional field
            "Sum Insured": record.get("idv_value", "null"),
            "Net Premium (without Tax)": record.get("net_premium", "null"),
            "Tax": record.get("gst", "null"),
            "Gross Premium": record.get("total_payable", "null"),
            "Commission Amount without GST": "",  # Optional
            "Business Ref No": "",  # Optional
            "Policy Ref No": "",  # Optional
            "Customer Ref No": "",  # Optional
            "Invoice Ref No": "",  # Optional
            "Business Placed by Whom": "",  # Optional
            "Remarks": ""  # Optional
        }
        df.loc[start_row + idx - 1] = row

    df.to_excel(output_path, index=False)
    return output_path
