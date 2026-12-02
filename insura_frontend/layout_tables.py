# insura_frontend/layout_tables.py
import pandas as pd

def display_insurance_tables(data: dict, table_structure: list):
    import streamlit as st
    for table_name, fields in table_structure:
        st.markdown(f"#### {table_name}")
        # Special handling for full-table fields
        if table_name in ["Premium Details (All)", "SCHEDULE OF BENEFITS"]:
            value = data.get(table_name, "Information not found")
            if value == "Information not found":
                st.info("Information not found")
            elif value.strip().startswith("|"):  # Markdown table
                st.markdown(value)
            elif "," in value:  # CSV table
                try:
                    from io import StringIO
                    df = pd.read_csv(StringIO(value))
                    st.dataframe(df)
                except Exception:
                    st.text(value)
            else:
                st.text(value)
            continue
        # Default: two-column field-value table
        rows = []
        for field in fields:
            value = data.get(field, None)
            if value in [None, "", [], {}]:
                value = "null"
            rows.append((field, value))
        st.table(rows)