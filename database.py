import psycopg2
from psycopg2.extras import execute_values
from models import VehicleInsurancePolicy, MedicalInsurancePolicy

# PostgreSQL connection config
DB_CONFIG = {
    "dbname": "insurawise",
    "user": "postgres",
    "password": "thejas",  # 🔁 replace this
    "host": "localhost",
    "port": 5432
}

def connect_db():
    return psycopg2.connect(**DB_CONFIG)

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    # Table 1: vehicle_policies
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicle_policies (
            name TEXT,
            email TEXT,
            insurer TEXT,
            policy_number TEXT,
            policy_start_date DATE,
            policy_end_date DATE,
            date_of_policy DATE,
            expiry_date DATE,
            vehicle_type TEXT,
            submitted_at TEXT
        )
    ''')

    # Table 2: medical_policies
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medical_policies (
            name TEXT,
            email TEXT,
            insurer TEXT,
            policy_number TEXT,
            policy_start_date DATE,
            policy_end_date DATE,
            date_of_policy DATE,
            expiry_date DATE,
            submitted_at TEXT
        )
    ''')

    conn.commit()
    conn.close()

def save_vehicle_policy(policy: VehicleInsurancePolicy):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO vehicle_policies (
            name, email, insurer, policy_number,
            policy_start_date, policy_end_date,
            date_of_policy, expiry_date,
            vehicle_type, submitted_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ''', (
        policy.name,
        policy.email,
        policy.insurer,
        policy.policy_number,
        policy.policy_start_date,
        policy.policy_end_date,
        policy.date_of_policy,
        policy.expiry_date,
        policy.vehicle_type,
        policy.submitted_at
    ))

    conn.commit()
    conn.close()

def save_medical_policy(policy: MedicalInsurancePolicy):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO medical_policies (
            name, email, insurer, policy_number,
            policy_start_date, policy_end_date,
            date_of_policy, expiry_date,
            submitted_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    ''', (
        policy.name,
        policy.email,
        policy.insurer,
        policy.policy_number,
        policy.policy_start_date,
        policy.policy_end_date,
        policy.date_of_policy,
        policy.expiry_date,
        policy.submitted_at
    ))

    conn.commit()
    conn.close()
