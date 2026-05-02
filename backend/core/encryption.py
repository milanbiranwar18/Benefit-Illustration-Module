from cryptography.fernet import Fernet
from django.conf import settings

def encrypt_data(text):
    if not text:
        return text
    key = settings.ENCRYPTION_KEY.encode() if isinstance(settings.ENCRYPTION_KEY, str) else settings.ENCRYPTION_KEY
    f = Fernet(key)
    return f.encrypt(str(text).encode()).decode()

def decrypt_data(text):
    if not text:
        return text
    try:
        key = settings.ENCRYPTION_KEY.encode() if isinstance(settings.ENCRYPTION_KEY, str) else settings.ENCRYPTION_KEY
        f = Fernet(key)
        return f.decrypt(str(text).encode()).decode()
    except Exception:
        return text

def mask_data(text, visible_chars=4):
    if not text:
        return text
    if len(text) <= visible_chars:
        return '*' * len(text)
    return '*' * (len(text) - visible_chars) + text[-visible_chars:]
