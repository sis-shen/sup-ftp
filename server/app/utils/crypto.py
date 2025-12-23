import os
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64

def generate_key(password: str, salt: bytes = None) -> tuple:
    """生成加密密钥"""
    if salt is None:
        salt = os.urandom(16)

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt

def encrypt_file(file_path: str, password: str) -> bool:
    """加密文件"""
    try:
        key, salt = generate_key(password)
        fernet = Fernet(key)

        with open(file_path, 'rb') as file:
            original = file.read()

        encrypted = fernet.encrypt(original)

        with open(file_path + '.enc', 'wb') as encrypted_file:
            encrypted_file.write(salt)
            encrypted_file.write(encrypted)

        os.remove(file_path)
        os.rename(file_path + '.enc', file_path)
        return True
    except Exception as e:
        print(f"Encryption error: {e}")
        return False

def decrypt_file(file_path: str, password: str) -> bool:
    """解密文件"""
    try:
        with open(file_path, 'rb') as encrypted_file:
            salt = encrypted_file.read(16)
            encrypted = encrypted_file.read()

        key, _ = generate_key(password, salt)
        fernet = Fernet(key)
        decrypted = fernet.decrypt(encrypted)

        with open(file_path + '.dec', 'wb') as decrypted_file:
            decrypted_file.write(decrypted)

        os.remove(file_path)
        os.rename(file_path + '.dec', file_path)
        return True
    except Exception as e:
        print(f"Decryption error: {e}")
        return False

def calculate_md5(file_path: str) -> str:
    """计算文件MD5值"""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        print(f"MD5 calculation error: {e}")
        return None

def calculate_md5_stream(file_stream) -> str:
    """计算文件流MD5值"""
    hash_md5 = hashlib.md5()
    try:
        for chunk in iter(lambda: file_stream.read(4096), b""):
            hash_md5.update(chunk)
        file_stream.seek(0)  # 重置流位置
        return hash_md5.hexdigest()
    except Exception as e:
        print(f"MD5 calculation error: {e}")
        return None
