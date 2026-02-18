"""
Encryption and Anonymization Module
Uses Fernet (AES-128 CBC) for reversible encryption
"""

from cryptography.fernet import Fernet
import os
import re

# Generate or load encryption key
ENCRYPTION_KEY_FILE = "encryption.key"

def get_or_create_encryption_key():
    """Get existing encryption key or create new one"""
    if os.path.exists(ENCRYPTION_KEY_FILE):
        with open(ENCRYPTION_KEY_FILE, 'rb') as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        with open(ENCRYPTION_KEY_FILE, 'wb') as f:
            f.write(key)
        return key

# Initialize Fernet cipher
ENCRYPTION_KEY = get_or_create_encryption_key()
cipher = Fernet(ENCRYPTION_KEY)

def encrypt_data(data):
    """Encrypt data using Fernet"""
    try:
        if isinstance(data, str):
            data = data.encode()
        encrypted = cipher.encrypt(data)
        return encrypted.decode()
    except Exception as e:
        print(f"Encryption error: {e}")
        return data

def decrypt_data(encrypted_data):
    """Decrypt data using Fernet"""
    try:
        if isinstance(encrypted_data, str):
            encrypted_data = encrypted_data.encode()
        decrypted = cipher.decrypt(encrypted_data)
        return decrypted.decode()
    except Exception as e:
        print(f"Decryption error: {e}")
        return encrypted_data

def anonymize_name(name, patient_id):
    """Anonymize patient name"""
    return f"ANON_{patient_id}"

def anonymize_contact(contact):
    """Anonymize contact information"""
    # Keep only last 4 digits
    digits = re.sub(r'\D', '', contact)  # Extract only digits
    if len(digits) >= 4:
        last_four = digits[-4:]
        return f"XXX-XXX-{last_four}"
    return "XXX-XXX-XXXX"

def anonymize_patient(patient):
    """Anonymize patient record"""
    return {
        'patient_id': patient['patient_id'],
        'name': anonymize_name(patient['name'], patient['patient_id']),
        'contact': anonymize_contact(patient['contact']),
        'diagnosis': patient['diagnosis'],
        'date_added': patient['date_added']
    }

def should_show_raw_data(user_role):
    """Determine if user should see raw (non-anonymized) data"""
    return user_role == 'admin'

def should_show_data(user_role):
    """Determine if user should see patient data at all"""
    return user_role in ['admin', 'doctor']
