from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models.user_model import DBUser, MatchSuggestion, DBSwipe
from app.services.encryption_service import EncryptionService
from app.services.spoon_os_client import get_spoon_os_client
from typing import List, Dict

def get_confidential_suggestions(current_user_id: int, preferences: dict, db: Session) -> List[MatchSuggestion]:
    """
    Zero-Trust подход: AI-агент (CME) для умного подбора
    1. Первый этап: Фильтрация по хешам возраста (в диапазоне предпочтений)
    2. Второй этап: AI-Matching по hashed_personality_type
    3. Исключает уже свайпнутых пользователей
    """
    # Получаем текущего пользователя
    current_user = db.query(DBUser).filter(DBUser.id == current_user_id).first()
    
    if not current_user or not current_user.hashed_age_range:
        return []
    
    # Получаем список уже свайпнутых пользователей (лайки и пропуски)
    swiped_user_ids = db.query(DBSwipe.swiped_id).filter(
        DBSwipe.swiper_id == current_user_id
    ).all()
    swiped_ids = [row[0] for row in swiped_user_ids] if swiped_user_ids else []
    
    # Первый этап: Фильтрация по возрастным диапазонам согласно предпочтениям
    matching_age_ranges = []
    if preferences and "min_age" in preferences and "max_age" in preferences:
        min_age = preferences["min_age"]
        max_age = preferences["max_age"]
        
        # Генерируем все возможные диапазоны в указанном интервале
        current_age = (min_age // 5) * 5
        while current_age < max_age:
            age_range_hash = EncryptionService.hash_age_for_match(current_age)
            matching_age_ranges.append(age_range_hash)
            current_age += 5
    else:
        # Если предпочтения не установлены, используем только возрастной диапазон текущего пользователя
        matching_age_ranges = [current_user.hashed_age_range]
    
    # Базовый запрос: пользователи с подходящими возрастными диапазонами
    query = db.query(DBUser).filter(
        DBUser.hashed_age_range.in_(matching_age_ranges),
        DBUser.id != current_user_id,
        DBUser.encrypted_name.isnot(None)  # Только с заполненным профилем
    )
    
    # Исключаем уже свайпнутых пользователей
    if swiped_ids:
        query = query.filter(~DBUser.id.in_(swiped_ids))
    
    # Получаем кандидатов
    candidates = query.all()
    
    if not candidates:
        return []
    
    # Второй этап: AI-Matching по hashed_personality_type с использованием конфиденциальных вычислений Spoon OS
    # Если у текущего пользователя есть тип личности, применяем совместимость
    if current_user.hashed_personality_type:
        # Используем конфиденциальные вычисления Spoon OS для AI matching
        spoon_os = get_spoon_os_client()
        
        # Подготавливаем данные для конфиденциальных вычислений
        current_user_data = {
            "hashed_personality_type": current_user.hashed_personality_type,
            "hashed_age_range": current_user.hashed_age_range
        }
        
        candidates_data = [
            {
                "id": candidate.id,
                "hashed_personality_type": candidate.hashed_personality_type,
                "hashed_age_range": candidate.hashed_age_range
            }
            for candidate in candidates
        ]
        
        # Вычисляем совместимость в защищенной зоне Spoon OS
        try:
            scored_candidates_result = spoon_os.calculate_compatibility(current_user_data, candidates_data)
            
            # Если результат получен от Spoon OS, используем его
            if scored_candidates_result and len(scored_candidates_result) > 0:
                # Создаем словарь для быстрого доступа к кандидатам по ID
                candidates_dict = {c.id: c for c in candidates}
                
                # Сортируем по оценке совместимости
                scored_candidates = []
                for scored_item in scored_candidates_result:
                    candidate_id = scored_item.get("id")
                    score = scored_item.get("compatibility_score", 0)
                    if candidate_id in candidates_dict:
                        scored_candidates.append((score, candidates_dict[candidate_id]))
                
                # Сортируем по убыванию оценки
                scored_candidates.sort(key=lambda x: x[0], reverse=True)
                # Берем топ кандидатов
                candidates = [candidate for score, candidate in scored_candidates[:20]]
            else:
                # Fallback: используем базовую логику совместимости
                raise Exception("Spoon OS вернул пустой результат")
        except Exception as e:
            print(f"[MatchingEngine] Ошибка конфиденциальных вычислений, используется fallback: {e}")
            # Fallback: базовая оценка совместимости
            scored_candidates = []
            for candidate in candidates:
                # Базовая оценка совместимости
                score = 0
                
                # Если типы личности совпадают - высокий балл
                if candidate.hashed_personality_type == current_user.hashed_personality_type:
                    score += 10
                
                # Если тип личности отсутствует у кандидата - средний балл
                elif not candidate.hashed_personality_type:
                    score += 5
                else:
                    # Разные типы - низкий балл, но не исключаем
                    score += 1
                
                scored_candidates.append((score, candidate))
            
            # Сортируем по убыванию оценки
            scored_candidates.sort(key=lambda x: x[0], reverse=True)
            # Берем топ кандидатов
            candidates = [candidate for score, candidate in scored_candidates[:20]]
    else:
        # Если у текущего пользователя нет типа личности, возвращаем всех кандидатов
        candidates = candidates[:20]
    
    # Дешифруем только необходимые поля через защищенные анклавы Spoon OS
    suggestions = []
    spoon_os = get_spoon_os_client()
    
    for user in candidates:
        if user.encrypted_name:
            # Используем защищенный анклав Spoon OS для дешифрования PII данных
            try:
                decrypted_name = spoon_os.decrypt_in_enclave(user.encrypted_name)
                # Проверяем, что дешифрование прошло успешно (не fallback)
                if decrypted_name == user.encrypted_name:
                    # Если это fallback, используем стандартный метод
                    decrypted_name = EncryptionService.decrypt_data(user.encrypted_name)
            except:
                # Fallback на стандартное дешифрование
                decrypted_name = EncryptionService.decrypt_data(user.encrypted_name)
            
            # Дешифруем остальные поля
            try:
                decrypted_photo_url = None
                if user.encrypted_photo_url:
                    decrypted_photo_url = spoon_os.decrypt_in_enclave(user.encrypted_photo_url)
                    if decrypted_photo_url == user.encrypted_photo_url:
                        decrypted_photo_url = EncryptionService.decrypt_data(user.encrypted_photo_url)
            except:
                decrypted_photo_url = EncryptionService.decrypt_data(user.encrypted_photo_url) if user.encrypted_photo_url else None
            
            try:
                decrypted_bio = None
                if user.encrypted_bio:
                    decrypted_bio = spoon_os.decrypt_in_enclave(user.encrypted_bio)
                    if decrypted_bio == user.encrypted_bio:
                        decrypted_bio = EncryptionService.decrypt_data(user.encrypted_bio)
            except:
                decrypted_bio = EncryptionService.decrypt_data(user.encrypted_bio) if user.encrypted_bio else None
            
            suggestions.append(MatchSuggestion(
                id=user.id,
                name=decrypted_name,
                photo_url=decrypted_photo_url,
                bio=decrypted_bio
            ))
    
    return suggestions


def load_mock_users(db: Session):
    """Создает около 25 тестовых пользователей с зашифрованными данными и разными типами личности"""
    # Типы личности для демонстрации AI matching
    personality_types = [
        "adventurous_creative",
        "calm_thoughtful",
        "energetic_social",
        "introspective_analytical"
    ]
    
    mock_users_data = [
        {
            "email": "alice@example.com",
            "password": "password123",
            "name": "Алиса",
            "age": 25,
            "bio": "Люблю путешествия и книги. Ищу единомышленников для новых приключений",
            "photo_url": "https://i.pravatar.cc/150?img=1",
            "personality_type": personality_types[0]
        },
        {
            "email": "bob@example.com",
            "password": "password123",
            "name": "Боб",
            "age": 27,
            "bio": "Программист, любитель спорта и активного отдыха",
            "photo_url": "https://i.pravatar.cc/150?img=2",
            "personality_type": personality_types[2]
        },
        {
            "email": "charlie@example.com",
            "password": "password123",
            "name": "Чарли",
            "age": 24,
            "bio": "Музыкант и художник. Творчество - моя страсть",
            "photo_url": "https://i.pravatar.cc/150?img=3",
            "personality_type": personality_types[1]
        },
        {
            "email": "diana@example.com",
            "password": "password123",
            "name": "Диана",
            "age": 26,
            "bio": "Фотограф и блогер. Запечатлеваю моменты жизни",
            "photo_url": "https://i.pravatar.cc/150?img=4",
            "personality_type": personality_types[0]
        },
        {
            "email": "eve@example.com",
            "password": "password123",
            "name": "Ева",
            "age": 28,
            "bio": "Ученый и исследователь. Люблю науку и открытия",
            "photo_url": "https://i.pravatar.cc/150?img=5",
            "personality_type": personality_types[3]
        },
        {
            "email": "frank@example.com",
            "password": "password123",
            "name": "Фрэнк",
            "age": 30,
            "bio": "Предприниматель. Строю бизнес и ищу партнера для жизни",
            "photo_url": "https://i.pravatar.cc/150?img=6",
            "personality_type": personality_types[2]
        },
        {
            "email": "grace@example.com",
            "password": "password123",
            "name": "Грейс",
            "age": 23,
            "bio": "Дизайнер интерьеров. Превращаю пространства в искусство",
            "photo_url": "https://i.pravatar.cc/150?img=7",
            "personality_type": personality_types[0]
        },
        {
            "email": "henry@example.com",
            "password": "password123",
            "name": "Генри",
            "age": 29,
            "bio": "Врач-кардиолог. Помогаю людям и ценю здоровый образ жизни",
            "photo_url": "https://i.pravatar.cc/150?img=8",
            "personality_type": personality_types[1]
        },
        {
            "email": "iris@example.com",
            "password": "password123",
            "name": "Ирис",
            "age": 22,
            "bio": "Студентка, изучаю психологию. Интересуюсь людьми и их внутренним миром",
            "photo_url": "https://i.pravatar.cc/150?img=9",
            "personality_type": personality_types[3]
        },
        {
            "email": "jack@example.com",
            "password": "password123",
            "name": "Джек",
            "age": 31,
            "bio": "Повар в ресторане. Готовлю с любовью и страстью",
            "photo_url": "https://i.pravatar.cc/150?img=10",
            "personality_type": personality_types[2]
        },
        {
            "email": "kate@example.com",
            "password": "password123",
            "name": "Кейт",
            "age": 26,
            "bio": "Маркетолог. Люблю креативные проекты и новые идеи",
            "photo_url": "https://i.pravatar.cc/150?img=11",
            "personality_type": personality_types[0]
        },
        {
            "email": "leo@example.com",
            "password": "password123",
            "name": "Лео",
            "age": 28,
            "bio": "Фитнес-тренер. Помогаю людям достигать своих целей",
            "photo_url": "https://i.pravatar.cc/150?img=12",
            "personality_type": personality_types[2]
        },
        {
            "email": "mia@example.com",
            "password": "password123",
            "name": "Миа",
            "age": 24,
            "bio": "Писательница. Создаю истории и делюсь ими с миром",
            "photo_url": "https://i.pravatar.cc/150?img=13",
            "personality_type": personality_types[1]
        },
        {
            "email": "noah@example.com",
            "password": "password123",
            "name": "Ноа",
            "age": 27,
            "bio": "Инженер-программист. Разрабатываю приложения и изучаю новые технологии",
            "photo_url": "https://i.pravatar.cc/150?img=14",
            "personality_type": personality_types[3]
        },
        {
            "email": "olivia@example.com",
            "password": "password123",
            "name": "Оливия",
            "age": 25,
            "bio": "Йога-инструктор. Нахожу баланс между телом и душой",
            "photo_url": "https://i.pravatar.cc/150?img=15",
            "personality_type": personality_types[1]
        },
        {
            "email": "paul@example.com",
            "password": "password123",
            "name": "Пол",
            "age": 32,
            "bio": "Архитектор. Проектирую здания и мечтаю о будущем",
            "photo_url": "https://i.pravatar.cc/150?img=16",
            "personality_type": personality_types[0]
        },
        {
            "email": "quinn@example.com",
            "password": "password123",
            "name": "Квинн",
            "age": 23,
            "bio": "Графический дизайнер. Создаю визуальные решения для брендов",
            "photo_url": "https://i.pravatar.cc/150?img=17",
            "personality_type": personality_types[0]
        },
        {
            "email": "ruby@example.com",
            "password": "password123",
            "name": "Руби",
            "age": 26,
            "bio": "Журналист. Рассказываю истории и ищу правду",
            "photo_url": "https://i.pravatar.cc/150?img=18",
            "personality_type": personality_types[2]
        },
        {
            "email": "sam@example.com",
            "password": "password123",
            "name": "Сэм",
            "age": 29,
            "bio": "Учитель математики. Объясняю сложное простым языком",
            "photo_url": "https://i.pravatar.cc/150?img=19",
            "personality_type": personality_types[1]
        },
        {
            "email": "tara@example.com",
            "password": "password123",
            "name": "Тара",
            "age": 27,
            "bio": "Эколог. Забочусь о планете и изучаю природу",
            "photo_url": "https://i.pravatar.cc/150?img=20",
            "personality_type": personality_types[3]
        },
        {
            "email": "victor@example.com",
            "password": "password123",
            "name": "Виктор",
            "age": 30,
            "bio": "Пилот. Летаю по миру и открываю новые горизонты",
            "photo_url": "https://i.pravatar.cc/150?img=21",
            "personality_type": personality_types[2]
        },
        {
            "email": "willa@example.com",
            "password": "password123",
            "name": "Вилла",
            "age": 25,
            "bio": "Ветеринар. Лечу животных и дарю им заботу",
            "photo_url": "https://i.pravatar.cc/150?img=22",
            "personality_type": personality_types[1]
        },
        {
            "email": "xander@example.com",
            "password": "password123",
            "name": "Ксандер",
            "age": 28,
            "bio": "Музыкальный продюсер. Создаю звуки и ритмы",
            "photo_url": "https://i.pravatar.cc/150?img=23",
            "personality_type": personality_types[0]
        },
        {
            "email": "yara@example.com",
            "password": "password123",
            "name": "Яра",
            "age": 24,
            "bio": "Социальный работник. Помогаю людям в трудных ситуациях",
            "photo_url": "https://i.pravatar.cc/150?img=24",
            "personality_type": personality_types[3]
        },
        {
            "email": "zoe@example.com",
            "password": "password123",
            "name": "Зои",
            "age": 26,
            "bio": "Актриса театра. Играю роли и живу эмоциями",
            "photo_url": "https://i.pravatar.cc/150?img=25",
            "personality_type": personality_types[2]
        },
        {
            "email": "alex@example.com",
            "password": "password123",
            "name": "Алекс",
            "age": 29,
            "bio": "Data scientist. Анализирую данные и нахожу закономерности",
            "photo_url": "https://i.pravatar.cc/150?img=26",
            "personality_type": personality_types[3]
        }
    ]
    
    created_count = 0
    for user_data in mock_users_data:
        # Проверяем, существует ли пользователь
        email_hash = EncryptionService.hash_email(user_data["email"])
        existing_user = db.query(DBUser).filter(DBUser.email_hash == email_hash).first()
        
        if not existing_user:
            # Хешируем пароль
            password_hash = EncryptionService.hash_password(user_data["password"])
            
            # Шифруем PII данные
            encrypted_name = EncryptionService.encrypt_data(user_data["name"])
            encrypted_bio = EncryptionService.encrypt_data(user_data["bio"]) if user_data.get("bio") else None
            encrypted_photo_url = EncryptionService.encrypt_data(user_data["photo_url"]) if user_data.get("photo_url") else None
            
            # Хешируем возраст для подбора
            hashed_age_range = EncryptionService.hash_age_for_match(user_data["age"])
            
            # Хешируем тип личности для AI matching
            hashed_personality_type = EncryptionService.hash_personality_type(
                user_data.get("personality_type", "default")
            )
            
            # Создаем пользователя
            new_user = DBUser(
                email_hash=email_hash,
                password_hash=password_hash,
                encrypted_name=encrypted_name,
                hashed_age_range=hashed_age_range,
                hashed_personality_type=hashed_personality_type,
                encrypted_bio=encrypted_bio,
                encrypted_photo_url=encrypted_photo_url
            )
            
            db.add(new_user)
            created_count += 1
    
    db.commit()
    return created_count
