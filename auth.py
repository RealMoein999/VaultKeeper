
import bcrypt
import os

PASS_FILE = "storage/master.key"

def setup_master_password(password):
    os.makedirs("storage", exist_ok=True)
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    with open(PASS_FILE, "wb") as f:
        f.write(hashed)

def verify_master_password(password):
    if not os.path.exists(PASS_FILE):
        return False
    with open(PASS_FILE, "rb") as f:
        stored_hash = f.read()
    return bcrypt.checkpw(password.encode(), stored_hash)

def is_first_run():
    return not os.path.exists(PASS_FILE)

def update_master_password(new_password):
    """Overwrite the stored master password hash with the new password."""
    os.makedirs("storage", exist_ok=True)
    hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())
    with open(PASS_FILE, "wb") as f:
        f.write(hashed)

def wipe_all_data():
    """Delete the entire storage folder (master key, salt, vault)."""
    import shutil
    if os.path.exists("storage"):
        shutil.rmtree("storage")