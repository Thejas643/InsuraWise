# --- Streamlit Frontend App: Refactored for Medical + Vehicle Insurance ---
import streamlit as st
import pandas as pd
import json
import os
import psycopg2
import io
from datetime import datetime
from pdf_utils import extract_text_from_pdf
from gemini_ai import extract_fields_from_text, analyze_policy_with_gemini
from layout_tables import display_insurance_tables
from insurance_tables import VEHICLE_TABLES, MEDICAL_TABLES
from ui_helpers import render_vehicle_summary_card, render_extracted_tables
from db_helpers import save_policy_to_db, fetch_policies_from_db, delete_policy_from_db
from vehicle_utils import infer_vehicle_type, filter_by_vehicle_type

# PostgreSQL Config
DB_CONFIG = {
    "dbname": "insurawise",
    "user": "postgres",
    "password": "thejas",  # 🔐 Your DB password
    "host": "localhost",
    "port": "5432"
}

# Helper to load field structure JSON
FIELD_JSON_PATHS = {
    "Car": "insura_frontend/car_fields.json",
    "Bike": "insura_frontend/bike_fields.json",
    "Scooter": "insura_frontend/scooter_fields.json",
    "Medical": "insura_frontend/medical_fields.json"
}

def load_field_structure(insurance_type, vehicle_type=None):
    if insurance_type == "Vehicle" and vehicle_type:
        path = FIELD_JSON_PATHS.get(vehicle_type)
    elif insurance_type == "Medical":
        path = FIELD_JSON_PATHS["Medical"]
    else:
        return {}
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception:
        return {}

# Session setup
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if st.session_state.authenticated:
    if st.sidebar.button("🔓 Log out"):
        st.session_state.clear()
        st.rerun()

# ========== LOGIN ==========
if not st.session_state.authenticated:
    st.title("🔐 InsuraWise Login")
    user_type = st.selectbox("Login as", ["User", "Manager"])
    username = st.text_input("Email / ID")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if user_type == "User" and username == "add@gmail.com":
            st.session_state.authenticated = True
            st.session_state.user_type = "user"
            st.rerun()
        elif user_type == "Manager" and username == "admin" and password == "admin123":
            st.session_state.authenticated = True
            st.session_state.user_type = "manager"
            st.rerun()
        else:
            st.error("Invalid credentials")
    st.stop()

# ========== USER DASHBOARD ==========
if st.session_state.authenticated and st.session_state.user_type == "user":
    st.title("📄 Upload Insurance PDF")

    insurance_type = st.radio("Select Insurance Type", ["Vehicle", "Medical"])
    selected_vehicle_type = None
    if insurance_type == "Vehicle":
        selected_vehicle_type = st.selectbox("Select Vehicle Type", ["Car", "Bike", "Scooter"])
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    if uploaded_file and st.button("Extract & Analyze"):
        # Save PDF locally
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        pdf_filename = f"{timestamp}_{uploaded_file.name}"
        os.makedirs("uploaded_pdfs", exist_ok=True)
        save_path = os.path.join("uploaded_pdfs", pdf_filename)

        file_bytes = uploaded_file.read()
        with open(save_path, "wb") as f:
            f.write(file_bytes)

        # Extract raw text
        raw_text = extract_text_from_pdf(save_path)

        # Process via Gemini
        with st.spinner("🧠 Extracting with Gemini..."):
            extracted = extract_fields_from_text(raw_text, insurance_type.lower())
            # Add user-selected vehicle type to extracted data for vehicle insurance
            if insurance_type == "Vehicle" and selected_vehicle_type:
                extracted["User Selected Vehicle Type"] = selected_vehicle_type

        # Display Selected Vehicle Policy Details (above tables)
        if insurance_type == "Vehicle" and selected_vehicle_type:
            render_vehicle_summary_card(selected_vehicle_type, extracted)

        # Display Tables (tabular, left: field, right: value)
        render_extracted_tables(insurance_type, extracted, VEHICLE_TABLES, MEDICAL_TABLES, display_insurance_tables)

        # Gemini Policy Analysis
        with st.spinner("⚙️ Gemini AI Analysis..."):
            pros, cons, suggestions, examples = analyze_policy_with_gemini(extracted, insurance_type)

        st.subheader("✅ Gemini AI Analysis")
        st.markdown(f"**Pros:**\n- " + "\n- ".join(pros))
        st.markdown(f"**Cons:**\n- " + "\n- ".join(cons))
        st.markdown(f"**Suggestions:**\n- " + "\n- ".join(suggestions))
        st.markdown(f"**Better Policy Examples:**\n- " + "\n- ".join(examples))

        # Save to PostgreSQL
        success, db_error = save_policy_to_db(extracted, insurance_type, save_path, DB_CONFIG)
        if success:
            st.success("✅ Policy saved to database!")
        else:
            st.error(f"❌ DB Error: {db_error}")

# ========== MANAGER DASHBOARD ==========
elif st.session_state.authenticated and st.session_state.user_type == "manager":
    st.title("📊 Manager Dashboard")
    view_type = st.radio("View Data Type", ["Vehicle", "Medical"])

    table_name = "policies" if view_type == "Vehicle" else "medical_policies"
    try:
        rows, colnames, db_error = fetch_policies_from_db(table_name, DB_CONFIG)
        if db_error:
            st.error(f"❌ DB Error: {db_error}")
            st.stop()
        df = pd.DataFrame(rows, columns=colnames)

        if df.empty:
            st.warning("No data available.")
            st.stop()

        st.subheader("🔍 Filter Policies")
        filtered = df
        if view_type == "Vehicle":
            # Get unique insurer names for dropdown/autocomplete
            insurer_names = set()
            for details in df["details"]:
                try:
                    d = details if isinstance(details, dict) else json.loads(details)
                    insurer = d.get("Insurer", "null")
                    if insurer and insurer != "null":
                        insurer_names.add(insurer)
                except Exception:
                    continue
            insurer_names = sorted(insurer_names)
            selected_insurer = st.selectbox("Select Insurer", ["All"] + insurer_names)
            vehicle_category = st.selectbox("Vehicle Category", ["All", "Car", "Scooter", "Bike"])
            def match_vehicle_type(details):
                return filter_by_vehicle_type(details, vehicle_category)
            def match_insurer(details):
                try:
                    d = details if isinstance(details, dict) else json.loads(details)
                    if selected_insurer == "All":
                        return True
                    return d.get("Insurer", "null") == selected_insurer
                except Exception:
                    return False

            # NEW: Apply filters independently
            if selected_insurer == "All" and vehicle_category == "All":
                filtered = filtered
            elif selected_insurer == "All":
                filtered = filtered[filtered["details"].apply(match_vehicle_type)]
            elif vehicle_category == "All":
                filtered = filtered[filtered["details"].apply(match_insurer)]
            else:
                filtered = filtered[filtered["details"].apply(lambda x: match_vehicle_type(x) and match_insurer(x))]

        else:  # Medical
            policy_query = st.text_input("Search Policy (Insurer/Policy Type)")
            if policy_query:
                filtered = filtered[
                    filtered["insurer"].str.contains(policy_query, case=False, na=False) |
                    filtered["policy_type"].str.contains(policy_query, case=False, na=False)
                ]

        # Display filtered policies
        selected_indices = []
        for idx, r in filtered.iterrows():
            st.markdown(f"---\n### 🧾 Policy {idx + 1}")
            st.markdown(f"- **Name:** {r['name']}")
            # Policy Type: show 'Type of Policy' from details
            try:
                details = r["details"] if isinstance(r["details"], dict) else json.loads(r["details"])
                policy_type = (
                    details.get("Type of Policy") or
                    details.get("Policy Type") or
                    r["policy_type"] or
                    "Not Found"
                )
            except Exception:
                details = {}
                policy_type = r["policy_type"]
            st.markdown(f"- **Policy Type:** {policy_type}")
            # Insurer: check all possible field variants
            insurer = (
                details.get("Insurer") or
                details.get("Insurer Name") or
                details.get("Insurance Company") or
                details.get("Company Name") or
                "Not Found"
            )
            st.markdown(f"- **Insurer:** {insurer}")
            # Vehicle Type detection (for vehicle policies, never Unknown)
            if view_type == "Vehicle":
                # Try all possible fields for make/model/type
                make_model = (
                    details.get("Make/Model") or
                    details.get("Model") or
                    details.get("Vehicle/Variant Type") or
                    ""
                ).lower().replace(" ", "")
                type_of_policy = (
                    details.get("Type of Policy") or
                    details.get("Policy Type") or
                    ""
                ).lower().replace(" ", "")
                model_map = {
                    "activa": "Scooter",
                    "dio": "Scooter",
                    "splendor": "Bike",
                    "shine": "Bike",
                    "pulsar": "Bike",
                    "access": "Scooter",
                    "swift": "Car",
                    "alto": "Car",
                    "wagonr": "Car",
                    "baleno": "Car",
                    "innova": "Car",
                    "creta": "Car",
                    "bullet": "Bike",
                    "classic": "Bike",
                    "apache": "Bike",
                    "jupiter": "Scooter",
                    "ntorq": "Scooter",
                    "gixxer": "Bike",
                    "fascino": "Scooter",
                    "destini": "Scooter",
                    "grazia": "Scooter",
                    "unicorn": "Bike",
                    "xuv": "Car",
                    "scorpio": "Car",
                    "verna": "Car",
                    "city": "Car",
                    "civic": "Car",
                    "elantra": "Car",
                    "dzire": "Car",
                    "ertiga": "Car",
                    "ciaz": "Car",
                    "santro": "Car",
                    "tiago": "Car",
                    "nexon": "Car",
                    "harrier": "Car",
                    "safari": "Car",
                    "fortuner": "Car",
                    "eco": "Car",
                    "omni": "Car",
                    "thar": "Car",
                    "venue": "Car",
                    "magnite": "Car",
                    "kiger": "Car",
                    "seltos": "Car",
                    "sonet": "Car",
                    "altroz": "Car",
                    "ignis": "Car",
                    "brezza": "Car",
                    "ciaz": "Car",
                    "dzire": "Car",
                    "ciaz": "Car",
                    "dzire": "Car",
                }
                inferred_type = None
                # Direct keyword match
                if any(x in make_model for x in ["car", "hatchback", "sedan"]):
                    inferred_type = "Car"
                elif "scooter" in make_model:
                    inferred_type = "Scooter"
                elif any(x in make_model for x in ["bike", "motorcycle", "twowheeler", "twowheeler"]):
                    inferred_type = "Bike"
                elif any(x in type_of_policy for x in ["car", "hatchback", "sedan"]):
                    inferred_type = "Car"
                elif "scooter" in type_of_policy:
                    inferred_type = "Scooter"
                elif any(x in type_of_policy for x in ["bike", "motorcycle", "twowheeler", "twowheeler"]):
                    inferred_type = "Bike"
                else:
                    # Model mapping
                    for model, vtype in model_map.items():
                        if model in make_model:
                            inferred_type = vtype
                            break
                # Fallback: if still not found, use cubic capacity or two-wheeler/four-wheeler logic
                if not inferred_type:
                    cc = (
                        details.get("Cubic Capacity") or
                        details.get("CC") or
                        ""
                    ).lower()
                    if any(x in cc for x in ["cc", "110", "125", "150", "160", "180", "200", "220", "350", "500"]):
                        inferred_type = "Bike"
                    elif any(x in cc for x in ["800", "1000", "1200", "1300", "1400", "1500", "1600", "2000", "2500", "3000"]):
                        inferred_type = "Car"
                    else:
                        # If nothing matches, use two/four-wheeler clues
                        if "two" in make_model or "two" in type_of_policy:
                            inferred_type = "Bike"
                        elif "four" in make_model or "four" in type_of_policy:
                            inferred_type = "Car"
                        else:
                            # As a last fallback, if policy type or make/model contains 'package' or 'own damage' and not 'car', assume Bike
                            if ("package" in type_of_policy or "owndamage" in type_of_policy) and "car" not in type_of_policy:
                                inferred_type = "Bike"
                            else:
                                inferred_type = "Car"  # Default to Car
                st.markdown(f"- **Vehicle Type:** {inferred_type}")
                # Debug output (optional, comment out after testing)
                # st.write("DEBUG DETAILS:", details)
            st.markdown(f"- **Date/Time Uploaded:** {r['submitted_at']}")
            try:
                with open(r["pdf_path"], "rb") as f:
                    st.download_button("📄 Download PDF", f.read(), file_name=os.path.basename(r["pdf_path"]), mime="application/pdf", key=f"pdf_{idx}")
            except:
                st.error("❌ PDF not found")
            # Select for Excel
            if st.checkbox(f"Select for Excel Download", key=f"select_{idx}"):
                selected_indices.append(idx)
            # Delete option
            if st.button(f"🗑️ Delete Policy", key=f"delete_{idx}"):
                success, del_error = delete_policy_from_db(r["pdf_path"], table_name, DB_CONFIG)
                if success:
                    st.success("Policy deleted. Please refresh.")
                else:
                    st.error(f"Delete failed: {del_error}")
            # Expander for all details (single table, no table names, linear S.No.)
            with st.expander("Other Details"):
                # Show all fields in a single table with S.No.
                if isinstance(details, dict):
                    rows = []
                    for i, (k, v) in enumerate(details.items(), 1):
                        rows.append((i, k, v if v not in [None, "", [], {}] else "null"))
                    import pandas as pd
                    df_details = pd.DataFrame(rows, columns=["S.No.", "Field", "Value"])
                    st.table(df_details)
                else:
                    st.text(details)

        # Download filtered or selected as Excel
        if st.button("📥 Download Filtered as Excel") or selected_indices:
            excel_data = []
            indices = selected_indices if selected_indices else filtered.index.tolist()
            for idx in indices:
                r = filtered.loc[idx]
                details_raw = r["details"]
                if details_raw is None:
                    continue  # skip this row
                try:
                    details = details_raw if isinstance(details_raw, dict) else json.loads(details_raw)
                except Exception:
                    continue  # skip if details cannot be parsed
                flat = {k: v for k, v in details.items()}
                flat["Name"] = r["name"]
                flat["Insurer"] = details.get("Insurer", "null")
                flat["Policy Type"] = details.get("Type of Policy", r["policy_type"])
                dt = r["submitted_at"]
                if hasattr(dt, "strftime"):
                    flat["Date/Time Uploaded"] = dt.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    flat["Date/Time Uploaded"] = str(dt)
                excel_data.append(flat)
            df_export = pd.DataFrame(excel_data)
            output = io.BytesIO()
            st.download_button("📤 Download Excel", data=output.getvalue(), file_name=f"{view_type.lower()}_policies_filtered.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as e:
        st.error(f"❌ DB Error: {e}")

# --- Helper File Requirements ---
# layout_tables.py: must provide display_insurance_tables(data: dict, table_structure: list) that renders tables in two-column format (field, value) for each table in table_structure.
# pdf_utils.py: must provide extract_text_from_pdf(pdf_path: str) -> str (returns OCR text from PDF).
# gemini_ai.py: must provide:
#   - extract_fields_from_text(text: str, insurance_type: str) -> dict (returns dict with all fields for the insurance type)
#   - analyze_policy_with_gemini(data: dict, insurance_type: str) -> (list, list, list) (returns pros, cons, suggestions as lists of strings)