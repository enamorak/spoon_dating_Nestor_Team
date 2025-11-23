"""
Клиент для работы с Spoon OS API
Обеспечивает конфиденциальные вычисления и защищенные анклавы
"""
import requests
import os
from typing import Optional, Dict, Any, List
import json


class SpoonOSClient:
    """Клиент для взаимодействия с Spoon OS API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Инициализация клиента Spoon OS
        
        Args:
            api_key: API ключ для Spoon OS. Если не указан, берется из переменной окружения
        """
        self.api_key = api_key or os.getenv("SPOON_OS_API_KEY", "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")
        self.base_url = os.getenv("SPOON_OS_BASE_URL", "https://api.spoonos.com/v1")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        # Проверяем доступность API один раз при инициализации
        self._api_available = self._check_api_availability()
        if not self._api_available:
            print("[SpoonOS] API недоступен, используется локальный fallback режим")
    
    def _check_api_availability(self) -> bool:
        """
        Проверяет доступность Spoon OS API
        
        Returns:
            True если API доступен, False иначе
        """
        # Проверяем через переменную окружения, можно ли использовать API
        use_api = os.getenv("SPOON_OS_ENABLED", "true").lower() == "true"
        if not use_api:
            return False
        
        # Пытаемся выполнить простой DNS lookup и подключение для проверки доступности
        try:
            # Пытаемся подключиться к базовому URL с коротким timeout
            import socket
            from urllib.parse import urlparse
            
            parsed = urlparse(self.base_url)
            hostname = parsed.hostname
            if not hostname:
                return False
            
            # Проверяем DNS resolution
            socket.gethostbyname(hostname)
            return True
        except (socket.gaierror, requests.exceptions.RequestException, Exception):
            # Если не удалось разрешить DNS или подключиться, считаем API недоступным
            return False
    
    def _make_request(self, endpoint: str, method: str = "POST", data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Выполняет HTTP запрос к Spoon OS API
        
        Args:
            endpoint: Конечная точка API
            method: HTTP метод
            data: Данные для отправки
            
        Returns:
            Ответ от API в виде словаря
        """
        # Если API недоступен, сразу возвращаем ошибку без попытки подключения
        if not self._api_available:
            return {"error": "API недоступен", "result": None}
        
        url = f"{self.base_url}/{endpoint}"
        try:
            if method == "POST":
                response = requests.post(url, headers=self.headers, json=data, timeout=5)
            elif method == "GET":
                response = requests.get(url, headers=self.headers, params=data, timeout=5)
            else:
                raise ValueError(f"Неподдерживаемый метод: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            # В случае ошибки API, помечаем как недоступный и возвращаем ошибку
            self._api_available = False
            return {"error": "API недоступен", "result": None}
    
    def decrypt_in_enclave(self, encrypted_data: str) -> str:
        """
        Дешифрует данные в защищенном анклаве (TEE)
        
        Args:
            encrypted_data: Зашифрованные данные
            
        Returns:
            Дешифрованные данные (или исходные, если используется fallback)
        """
        if not self._api_available:
            return encrypted_data
        
        try:
            result = self._make_request(
                "enclave/decrypt",
                data={"encrypted_data": encrypted_data}
            )
            
            if result.get("error"):
                return encrypted_data
            
            return result.get("decrypted_data", encrypted_data)
        except Exception:
            return encrypted_data
    
    def encrypt_in_enclave(self, plain_data: str) -> str:
        """
        Шифрует данные в защищенном анклаве (TEE)
        
        Args:
            plain_data: Открытые данные
            
        Returns:
            Зашифрованные данные (или исходные, если используется fallback)
        """
        if not self._api_available:
            return plain_data
        
        try:
            result = self._make_request(
                "enclave/encrypt",
                data={"plain_data": plain_data}
            )
            
            if result.get("error"):
                return plain_data
            
            return result.get("encrypted_data", plain_data)
        except Exception:
            return plain_data
    
    def calculate_compatibility(self, current_user_data: Dict, candidates_data: List[Dict]) -> List[Dict]:
        """
        Вычисляет совместимость пользователей в защищенной зоне конфиденциальных вычислений
        
        Args:
            current_user_data: Данные текущего пользователя
            candidates_data: Список данных кандидатов
            
        Returns:
            Список кандидатов с оценками совместимости
        """
        if not self._api_available:
            return candidates_data
        
        try:
            result = self._make_request(
                "confidential-compute/compatibility",
                data={
                    "current_user": current_user_data,
                    "candidates": candidates_data
                }
            )
            
            if result.get("error"):
                return candidates_data
            
            return result.get("scored_candidates", candidates_data)
        except Exception:
            return candidates_data
    
    def get_secure_key(self, key_name: str) -> Optional[str]:
        """
        Получает безопасный ключ из хранилища Spoon OS
        
        Args:
            key_name: Имя ключа
            
        Returns:
            Значение ключа или None если не найден
        """
        if not self._api_available:
            return None
        
        try:
            result = self._make_request(
                "keys/get",
                method="GET",
                data={"key_name": key_name}
            )
            
            if result.get("error"):
                return None
            
            return result.get("key_value")
        except Exception:
            return None
    
    def store_secure_key(self, key_name: str, key_value: str) -> bool:
        """
        Сохраняет ключ в безопасное хранилище Spoon OS
        
        Args:
            key_name: Имя ключа
            key_value: Значение ключа
            
        Returns:
            True если успешно сохранено
        """
        if not self._api_available:
            return False
        
        try:
            result = self._make_request(
                "keys/store",
                data={
                    "key_name": key_name,
                    "key_value": key_value
                }
            )
            
            if result.get("error"):
                return False
            
            return result.get("success", False)
        except Exception:
            return False


# Глобальный экземпляр клиента
_spoon_os_client: Optional[SpoonOSClient] = None


def get_spoon_os_client() -> SpoonOSClient:
    """Получает глобальный экземпляр клиента Spoon OS"""
    global _spoon_os_client
    if _spoon_os_client is None:
        _spoon_os_client = SpoonOSClient()
    return _spoon_os_client

