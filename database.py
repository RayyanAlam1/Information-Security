"""
Hospital Database Module
Handles SQLite database operations with proper schema
"""

import sqlite3
from datetime import datetime, timedelta
import os

DATABASE_FILE = "hospital.db"

class HospitalDatabase:
    def __init__(self, db_path=DATABASE_FILE):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Initialize database with schema"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'receptionist')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Patients table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT NOT NULL,
                diagnosis TEXT NOT NULL,
                anonymized_name TEXT,
                anonymized_contact TEXT,
                is_anonymized INTEGER DEFAULT 0,
                date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_anonymized TIMESTAMP
            )
        """)

        # Logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                role TEXT,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        # GDPR Settings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS gdpr_settings (
                setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
                retention_days INTEGER DEFAULT 90,
                consent_required INTEGER DEFAULT 1,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()

        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            self._insert_sample_data(conn)

        conn.close()

    def _insert_sample_data(self, conn):
        """Insert sample data into database"""
        cursor = conn.cursor()

        # Sample users (passwords will be hashed in auth module)
        users = [
            ('admin', 'admin123', 'admin'),
            ('Dr_Bob', 'doc123', 'doctor'),
            ('Alice_recep', 'rec123', 'receptionist'),
        ]

        for username, password, role in users:
            from auth import hash_password
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, hash_password(password), role)
            )

        # Sample patients
        patients = [
            ('John Doe', '555-1234', 'Hypertension', 'ANON_1', 'XXX-XXX-1234', 1),
            ('Jane Smith', '555-5678', 'Type 2 Diabetes', 'ANON_2', 'XXX-XXX-5678', 1),
            ('Robert Wilson', '555-9012', 'Asthma', 'ANON_3', 'XXX-XXX-9012', 1),
            ('Emma Davis', '555-3456', 'Pneumonia', 'ANON_4', 'XXX-XXX-3456', 1),
            ('Michael Brown', '555-7890', 'COVID-19', 'ANON_5', 'XXX-XXX-7890', 1),
            ('Sarah Johnson', '555-2345', 'Fracture', 'ANON_6', 'XXX-XXX-2345', 1),
            ('David Miller', '555-6789', 'Migraine', 'ANON_7', 'XXX-XXX-6789', 1),
        ]

        for name, contact, diagnosis, anon_name, anon_contact, is_anon in patients:
            cursor.execute(
                """INSERT INTO patients 
                (name, contact, diagnosis, anonymized_name, anonymized_contact, is_anonymized) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (name, contact, diagnosis, anon_name, anon_contact, is_anon)
            )

        # Sample logs
        base_time = datetime.now() - timedelta(days=30)
        logs = [
            (1, 'admin', 'admin', 'login', 'User logged in', base_time + timedelta(days=1, hours=9)),
            (2, 'Dr_Bob', 'doctor', 'login', 'User logged in', base_time + timedelta(days=2, hours=8)),
            (3, 'Alice_recep', 'receptionist', 'login', 'User logged in', base_time + timedelta(days=3, hours=10)),
            (1, 'admin', 'admin', 'view_data', 'Viewed patient list - raw data', base_time + timedelta(days=1, hours=9, minutes=5)),
            (2, 'Dr_Bob', 'doctor', 'view_data', 'Viewed patient list - anonymized data', base_time + timedelta(days=2, hours=8, minutes=10)),
            (3, 'Alice_recep', 'receptionist', 'add_patient', 'Added new patient record', base_time + timedelta(days=3, hours=10, minutes=15)),
            (1, 'admin', 'admin', 'anonymize', 'Re-anonymized all patient records', base_time + timedelta(days=5, hours=14)),
            (1, 'admin', 'admin', 'export_csv', 'Exported anonymized patient data to CSV', base_time + timedelta(days=7, hours=15)),
            (2, 'Dr_Bob', 'doctor', 'view_graphs', 'Viewed activity graphs', base_time + timedelta(days=10, hours=11)),
        ]

        for user_id, username, role, action, details, ts in logs:
            cursor.execute(
                """INSERT INTO logs (user_id, username, role, action, details, timestamp) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, username, role, action, details, ts)
            )

        # GDPR Settings
        cursor.execute(
            "INSERT INTO gdpr_settings (retention_days, consent_required) VALUES (?, ?)",
            (90, 1)
        )

        conn.commit()

    def add_log(self, user_id, username, role, action, details=""):
        """Add entry to logs"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO logs (user_id, username, role, action, details, timestamp) 
                VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, username, role, action, details, datetime.now())
            )
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error adding log: {e}")

    def get_all_patients(self):
        """Get all patients"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM patients")
        patients = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return patients

    def add_patient(self, name, contact, diagnosis, anonymized_name, anonymized_contact):
        """Add new patient"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO patients 
                (name, contact, diagnosis, anonymized_name, anonymized_contact, is_anonymized, date_added) 
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (name, contact, diagnosis, anonymized_name, anonymized_contact, 1, datetime.now().replace(microsecond=0))
            )
            conn.commit()
            conn.close()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error adding patient: {e}")
            return None

    def anonymize_all_patients(self):
        """Re-anonymize all patient records"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT patient_id FROM patients")
            patients = cursor.fetchall()

            for row in patients:
                patient_id = row[0]
                anon_name = f"ANON_{patient_id}"
                cursor.execute(
                    """UPDATE patients 
                    SET anonymized_name = ?, last_anonymized = ? 
                    WHERE patient_id = ?""",
                    (anon_name, datetime.now(), patient_id)
                )

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error anonymizing patients: {e}")
            return False

    def get_all_logs(self):
        """Get all logs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM logs ORDER BY timestamp DESC")
        logs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return logs

    def get_logs_by_date_range(self, start_date, end_date):
        """Get logs within date range"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT * FROM logs 
            WHERE DATE(timestamp) BETWEEN ? AND ? 
            ORDER BY timestamp DESC""",
            (start_date, end_date)
        )
        logs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return logs

    def get_gdpr_settings(self):
        """Get GDPR settings"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM gdpr_settings ORDER BY setting_id DESC LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else {}

    def update_retention_days(self, days):
        """Update data retention days"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE gdpr_settings SET retention_days = ?, last_updated = ? WHERE setting_id = (SELECT MAX(setting_id) FROM gdpr_settings)",
                (days, datetime.now())
            )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error updating retention days: {e}")
            return False

    def get_user_by_username(self, username):
        """Get user by username"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    def get_action_summary(self):
        """Get summary of actions for graphs"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Actions per day (last 30 days)
        cursor.execute("""
            SELECT DATE(timestamp) as date, COUNT(*) as count 
            FROM logs 
            WHERE timestamp > datetime('now', '-30 days')
            GROUP BY DATE(timestamp)
            ORDER BY date
        """)
        daily_actions = [dict(row) for row in cursor.fetchall()]

        # Actions by type
        cursor.execute("""
            SELECT action, COUNT(*) as count 
            FROM logs 
            GROUP BY action
        """)
        action_types = [dict(row) for row in cursor.fetchall()]

        # Actions by role
        cursor.execute("""
            SELECT role, COUNT(*) as count 
            FROM logs 
            GROUP BY role
        """)
        actions_by_role = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return {
            'daily_actions': daily_actions,
            'action_types': action_types,
            'actions_by_role': actions_by_role
        }

# Initialize database
db = HospitalDatabase()
