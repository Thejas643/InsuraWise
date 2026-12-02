import psycopg2
import json
from datetime import datetime

def save_policy_to_db(extracted, insurance_type, save_path, DB_CONFIG):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        table = "medical_policies" if insurance_type == "Medical" else "policies"
        cursor.execute(f"""
            INSERT INTO {table} (name, insurer, policy_type, pdf_path, details, submitted_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            extracted.get("Name", "null"),
            extracted.get("Insurer", "null"),
            extracted.get("Policy Type", "null"),
            save_path,
            json.dumps(extracted),
            datetime.now()
        ))
        conn.commit()
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e)

def fetch_policies_from_db(table_name, DB_CONFIG):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name} ORDER BY submitted_at DESC")
        rows = cursor.fetchall()
        colnames = [desc[0] for desc in cursor.description]
        conn.close()
        return rows, colnames, None
    except Exception as e:
        return None, None, str(e)

def delete_policy_from_db(pdf_path, table_name, DB_CONFIG):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {table_name} WHERE pdf_path = %s", (pdf_path,))
        conn.commit()
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e) 