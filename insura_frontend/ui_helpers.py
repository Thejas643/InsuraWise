import streamlit as st

def render_vehicle_summary_card(selected_vehicle_type, extracted):
    st.markdown("---")
    st.subheader(f"🚗 Selected Vehicle: {selected_vehicle_type}")
    key_fields = [
        ("Policy No", extracted.get("Policy no") or extracted.get("Policy No") or extracted.get("Policy Number") or "Not Found"),
        ("Insurer", extracted.get("Insurer") or extracted.get("Insurer Name") or extracted.get("Insurance Company") or "Not Found"),
        ("Make/Model", extracted.get("Make/Model") or extracted.get("Model") or extracted.get("Vehicle/Variant Type") or "Not Found"),
        ("Registration No", extracted.get("Registration No") or "Not Found"),
        ("Period of Cover", extracted.get("Period of cover") or extracted.get("Period of Cover") or "Not Found"),
        ("Start Date", extracted.get("Start Date") or "Not Found"),
        ("End Date", extracted.get("End Date") or "Not Found"),
    ]
    summary_md = f"""
    <div style='background-color:#f0f2f6;padding:1em;border-radius:8px;'>
    <b>Vehicle Type:</b> {selected_vehicle_type}<br/>
    <b>Policy No:</b> {key_fields[0][1]}<br/>
    <b>Insurer:</b> {key_fields[1][1]}<br/>
    <b>Make/Model:</b> {key_fields[2][1]}<br/>
    <b>Registration No:</b> {key_fields[3][1]}<br/>
    <b>Period of Cover:</b> {key_fields[4][1]}<br/>
    <b>Start Date:</b> {key_fields[5][1]}<br/>
    <b>End Date:</b> {key_fields[6][1]}
    </div>
    """
    st.markdown(summary_md, unsafe_allow_html=True)
    st.markdown("---")

def render_extracted_tables(insurance_type, extracted, VEHICLE_TABLES, MEDICAL_TABLES, display_insurance_tables):
    st.subheader("📋 Extracted Tables")
    def get_value(val):
        if val is None or val == '' or val == [] or val == {}:
            return 'null'
        return val
    if insurance_type == "Vehicle":
        # For vehicle, use the same null logic
        for table_title, fields in VEHICLE_TABLES:
            st.markdown(f"#### {table_title}")
            data = {field: get_value(extracted.get(field)) for field in fields}
            st.table(data)
    else:
        # Custom rendering for medical tables with 'Full table raw' or similar
        for table_title, fields in MEDICAL_TABLES:
            st.markdown(f"#### {table_title}")
            if len(fields) == 1 and 'full table raw' in fields[0].lower():
                # Display the full raw table content if present
                raw_content = extracted.get(table_title)
                if raw_content:
                    if isinstance(raw_content, list):
                        st.table(raw_content)
                    else:
                        st.markdown(str(raw_content))
                else:
                    st.info("No data found for this section.")
            else:
                # Standard two-column table with null for missing/blank fields
                data = {field: get_value(extracted.get(field)) for field in fields}
                st.table(data) 