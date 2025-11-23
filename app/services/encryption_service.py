import bcrypt
import hashlib
import json
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os
from app.services.spoon_os_client import get_spoon_os_client

class EncryptionService:
    # Статический ключ для демонстрации (в продакшене должен быть в переменных окружения)
    # Теперь используется Spoon OS для безопасного хранения мастер-ключей
    _salt = b'primatch_salt_demo_12345678'
    _master_password = b'primatch_master_key_demo'
    _spoon_os = None
    
    @staticmethod
    def _get_spoon_os():
        """Получает клиент Spoon OS"""
        if EncryptionService._spoon_os is None:
            EncryptionService._spoon_os = get_spoon_os_client()
        return EncryptionService._spoon_os
    
    @staticmethod
    def _get_encryption_key():
        """Генерирует ключ шифрования из master password с использованием Spoon OS"""
        # Пытаемся получить мастер-ключ из Spoon OS
        spoon_os = EncryptionService._get_spoon_os()
        secure_key = spoon_os.get_secure_key("encryption_master")
        
        if secure_key:
            # Используем ключ из Spoon OS (он должен быть в формате base64 для Fernet)
            try:
                # Проверяем, что ключ валидный base64
                decoded = base64.urlsafe_b64decode(secure_key.encode('utf-8'))
                if len(decoded) == 32:  # Fernet требует ключ длиной 32 байта
                    return secure_key.encode('utf-8')
            except:
                pass
        
        # Fallback: генерируем ключ локально (для совместимости)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=EncryptionService._salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(EncryptionService._master_password))
        
        # Сохраняем ключ в Spoon OS для будущего использования
        try:
            spoon_os.store_secure_key("encryption_master", key.decode('utf-8'))
        except:
            pass
        
        return key
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Хеширует пароль с помощью bcrypt"""
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Проверяет пароль против хеша"""
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    
    @staticmethod
    def encrypt_data(data: str) -> str:
        """Шифрует данные с помощью AES-256 (Fernet) или через Spoon OS анклав"""
        if not data:
            return ""
        
        # Пытаемся использовать защищенный анклав Spoon OS
        spoon_os = EncryptionService._get_spoon_os()
        try:
            encrypted = spoon_os.encrypt_in_enclave(data)
            # Проверяем, что данные действительно зашифрованы (не fallback)
            if encrypted != data:
                return encrypted
        except:
            pass
        
        # Fallback: локальное шифрование
        key = EncryptionService._get_encryption_key()
        f = Fernet(key)
        encrypted = f.encrypt(data.encode('utf-8'))
        return base64.urlsafe_b64encode(encrypted).decode('utf-8')
    
    @staticmethod
    def decrypt_data(encrypted_data: str) -> str:
        """Дешифрует данные через защищенный анклав Spoon OS или локально"""
        if not encrypted_data:
            return ""
        
        # Пытаемся использовать защищенный анклав Spoon OS
        spoon_os = EncryptionService._get_spoon_os()
        try:
            decrypted = spoon_os.decrypt_in_enclave(encrypted_data)
            # Проверяем, что данные действительно дешифрованы (не fallback)
            if decrypted != encrypted_data:
                return decrypted
        except:
            pass
        
        # Fallback: локальное дешифрование
        key = EncryptionService._get_encryption_key()
        f = Fernet(key)
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
            decrypted = f.decrypt(encrypted_bytes)
            return decrypted.decode('utf-8')
        except Exception as e:
            return ""
    
    @staticmethod
    def encrypt_preferences(prefs: dict) -> str:
        """Шифрует предпочтения пользователя в JSON строку"""
        if not prefs:
            return ""
        json_str = json.dumps(prefs)
        return EncryptionService.encrypt_data(json_str)
    
    @staticmethod
    def decrypt_preferences(encrypted_prefs: str) -> dict:
        """Дешифрует предпочтения пользователя из JSON строки"""
        if not encrypted_prefs:
            return {}
        decrypted_json = EncryptionService.decrypt_data(encrypted_prefs)
        try:
            return json.loads(decrypted_json)
        except Exception as e:
            return {}
    
    @staticmethod
    def hash_age_for_match(age: int) -> str:
        """Хеширует возраст в диапазон для подбора (5-летние интервалы)"""
        # Создаем диапазон (например, 20-25, 25-30)
        lower_bound = (age // 5) * 5
        upper_bound = lower_bound + 5
        age_range = f"{lower_bound}-{upper_bound}"
        # Хешируем диапазон для конфиденциальности
        return hashlib.sha256(age_range.encode('utf-8')).hexdigest()
    
    @staticmethod
    def hash_email(email: str) -> str:
        """Хеширует email для хранения в БД"""
        return hashlib.sha256(email.lower().encode('utf-8')).hexdigest()
    
    @staticmethod
    def hash_personality_type(personality_type: str) -> str:
        """Хеширует тип личности для AI matching"""
        return hashlib.sha256(personality_type.encode('utf-8')).hexdigest()
