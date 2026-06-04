
import json
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

VAULT_FILE = "storage/vault.enc"
SALT_FILE = "storage/salt.bin"

def _get_key(password: str) -> bytes:
    if not os.path.exists(SALT_FILE):
        salt = os.urandom(16)
        with open(SALT_FILE, "wb") as f:
            f.write(salt)
    else:
        with open(SALT_FILE, "rb") as f:
            salt = f.read()
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key

def load_vault(password: str) -> dict:
    if not os.path.exists(VAULT_FILE):
        return {}
    key = _get_key(password)
    fernet = Fernet(key)
    with open(VAULT_FILE, "rb") as f:
        encrypted_data = f.read()
    decrypted = fernet.decrypt(encrypted_data)
    return json.loads(decrypted.decode())

def save_vault(password: str, data: dict):
    key = _get_key(password)
    fernet = Fernet(key)
    plaintext = json.dumps(data).encode()
    encrypted = fernet.encrypt(plaintext)
    with open(VAULT_FILE, "wb") as f:
        f.write(encrypted)

def add_entry(password: str, category: str, key_name: str, value):
    vault = load_vault(password)
    if category not in vault:
        vault[category] = {}
    vault[category][key_name] = value
    save_vault(password, vault)

def search_vault(password: str, query: str) -> dict:
    vault = load_vault(password)
    results = {}
    query_lower = query.lower()
    for category, entries in vault.items():
        if query_lower in category.lower():
            results[category] = entries
        else:
            for key, val in entries.items():
                if query_lower in key.lower() or query_lower in str(val).lower():
                    results.setdefault(category, {})[key] = val
    return results

def change_vault_password(old_password: str, new_password: str):
    """
    Decrypt the vault with old_password, then re-encrypt with new_password.
    This generates a new salt for the new password.
    """
    # Load current vault data using the old password
    vault_data = load_vault(old_password)

    # Generate a new salt for the new password
    new_salt = os.urandom(16)
    with open(SALT_FILE, "wb") as f:
        f.write(new_salt)

    # Derive new key and encrypt
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=new_salt,
        iterations=100000,
    )
    new_key = base64.urlsafe_b64encode(kdf.derive(new_password.encode()))
    fernet = Fernet(new_key)
    plaintext = json.dumps(vault_data).encode()
    encrypted = fernet.encrypt(plaintext)

    with open(VAULT_FILE, "wb") as f:
        f.write(encrypted)