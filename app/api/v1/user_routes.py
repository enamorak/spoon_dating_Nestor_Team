from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime
from app.models.database import get_db
from app.models.user_model import (
    UserRegistration, UserProfileCreation, MatchSuggestion, DBUser,
    MatchPreferences, SwipeAction, ReportRequest, Match, DBSwipe, DBReport
)
from app.services.encryption_service import EncryptionService
from app.services.matching_engine import get_confidential_suggestions, load_mock_users

router = APIRouter(prefix="/v1", tags=["users"])

# Тестовый роут для проверки работы API
@router.get("/test")
def test_endpoint():
    """Тестовый эндпоинт для проверки работы API"""
    return {"message": "API работает!", "status": "ok"}


@router.post("/register")
def register_user(user_data: UserRegistration, db: Session = Depends(get_db)):
    """
    Регистрация пользователя: хеширует email и пароль, сохраняет в БД
    """
    # Хешируем email для проверки уникальности
    email_hash = EncryptionService.hash_email(user_data.email)
    
    # Проверяем, существует ли пользователь
    existing_user = db.query(DBUser).filter(DBUser.email_hash == email_hash).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")
    
    # Хешируем пароль
    password_hash = EncryptionService.hash_password(user_data.password)
    
    # Создаем нового пользователя
    new_user = DBUser(
        email_hash=email_hash,
        password_hash=password_hash
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "message": "Пользователь успешно зарегистрирован",
        "user_id": new_user.id
    }


@router.post("/profile")
def create_profile_without_id(profile_data: UserProfileCreation, db: Session = Depends(get_db)):
    """
    Создание профиля без указания user_id: автоматически создает пользователя
    """
    # Создаем временный email на основе текущего времени
    import time
    temp_email = f"user_{int(time.time())}@temp.primatch"
    email_hash = EncryptionService.hash_email(temp_email)
    password_hash = EncryptionService.hash_password("temp_password")
    
    # Создаем нового пользователя
    user = DBUser(
        email_hash=email_hash,
        password_hash=password_hash
    )
    db.add(user)
    db.flush()  # Получаем ID
    
    # Шифруем все PII данные
    encrypted_name = EncryptionService.encrypt_data(profile_data.name)
    encrypted_bio = EncryptionService.encrypt_data(profile_data.bio) if profile_data.bio else None
    encrypted_photo_url = EncryptionService.encrypt_data(profile_data.photo_url) if profile_data.photo_url else None
    
    # Хешируем возраст для подбора
    hashed_age_range = EncryptionService.hash_age_for_match(profile_data.age)
    
    # Обновляем профиль пользователя
    user.encrypted_name = encrypted_name
    user.hashed_age_range = hashed_age_range
    user.encrypted_bio = encrypted_bio
    user.encrypted_photo_url = encrypted_photo_url
    
    db.commit()
    
    return {
        "message": "Профиль успешно создан",
        "user_id": user.id
    }


@router.post("/profile/{user_id}")
def create_profile(user_id: int, profile_data: UserProfileCreation, db: Session = Depends(get_db)):
    """
    Создание профиля: шифрует все PII данные и сохраняет в БД
    Если пользователя нет - создает его автоматически
    """
    print(f"[DEBUG] create_profile вызван с user_id={user_id}")
    print(f"[DEBUG] profile_data: name={profile_data.name}, age={profile_data.age}")
    
    # Получаем пользователя или создаем нового
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    print(f"[DEBUG] Пользователь найден: {user is not None}")
    
    if not user:
        print(f"[DEBUG] Создаем нового пользователя с user_id={user_id}")
        # Создаем нового пользователя с временным email и паролем
        # В реальном приложении здесь должна быть регистрация
        temp_email = f"user_{user_id}@temp.primatch"
        email_hash = EncryptionService.hash_email(temp_email)
        password_hash = EncryptionService.hash_password("temp_password")
        
        # Проверяем, не существует ли уже пользователь с таким email_hash
        existing = db.query(DBUser).filter(DBUser.email_hash == email_hash).first()
        if existing:
            # Если существует, используем его
            user = existing
        else:
            # Создаем нового пользователя
            user = DBUser(
                email_hash=email_hash,
                password_hash=password_hash
            )
            db.add(user)
            db.flush()  # Получаем ID без коммита
            # Если переданный user_id не совпадает с созданным, это нормально
    
    # Шифруем все PII данные
    encrypted_name = EncryptionService.encrypt_data(profile_data.name)
    encrypted_bio = EncryptionService.encrypt_data(profile_data.bio) if profile_data.bio else None
    encrypted_photo_url = EncryptionService.encrypt_data(profile_data.photo_url) if profile_data.photo_url else None
    
    # Хешируем возраст для подбора
    hashed_age_range = EncryptionService.hash_age_for_match(profile_data.age)
    
    # Обновляем профиль пользователя
    user.encrypted_name = encrypted_name
    user.hashed_age_range = hashed_age_range
    user.encrypted_bio = encrypted_bio
    user.encrypted_photo_url = encrypted_photo_url
    
    db.commit()
    
    return {
        "message": "Профиль успешно создан",
        "user_id": user.id
    }


@router.post("/preferences/{user_id}")
def set_preferences(user_id: int, preferences: MatchPreferences, db: Session = Depends(get_db)):
    """
    Установка предпочтений подбора: шифрует и сохраняет настройки пользователя
    Если пользователя нет - создает его автоматически
    """
    # Получаем пользователя или создаем нового
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    
    if not user:
        # Создаем нового пользователя с временными данными
        temp_email = f"user_{user_id}@temp.primatch"
        email_hash = EncryptionService.hash_email(temp_email)
        password_hash = EncryptionService.hash_password("temp_password")
        
        # Проверяем, не существует ли уже пользователь с таким email_hash
        existing = db.query(DBUser).filter(DBUser.email_hash == email_hash).first()
        if existing:
            user = existing
        else:
            user = DBUser(
                email_hash=email_hash,
                password_hash=password_hash
            )
            db.add(user)
            db.flush()
    
    # Проверяем валидность диапазона возраста
    if preferences.min_age >= preferences.max_age:
        raise HTTPException(status_code=400, detail="Минимальный возраст должен быть меньше максимального")
    
    if preferences.min_age < 18 or preferences.max_age > 100:
        raise HTTPException(status_code=400, detail="Возраст должен быть в диапазоне от 18 до 100")
    
    # Шифруем предпочтения
    encrypted_prefs = EncryptionService.encrypt_preferences({
        "min_age": preferences.min_age,
        "max_age": preferences.max_age
    })
    
    # Сохраняем предпочтения
    user.encrypted_match_preferences = encrypted_prefs
    db.commit()
    
    return {
        "message": "Предпочтения успешно сохранены",
        "user_id": user.id
    }


@router.get("/preferences/{user_id}")
def get_preferences(user_id: int, db: Session = Depends(get_db)):
    """
    Получение предпочтений подбора пользователя
    """
    # Проверяем существование пользователя
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        # Возвращаем пустые предпочтения вместо 404, чтобы фронтенд мог работать
        return {"min_age": None, "max_age": None}
    
    if not user.encrypted_match_preferences:
        return {"min_age": None, "max_age": None}
    
    preferences = EncryptionService.decrypt_preferences(user.encrypted_match_preferences)
    return preferences


@router.get("/suggestions/{user_id}", response_model=list[MatchSuggestion])
def get_suggestions(user_id: int, db: Session = Depends(get_db)):
    """
    Получение предложений для подбора: Zero-Trust подход с AI matching
    Возвращает только дешифрованные минимальные поля
    """
    # Проверяем существование пользователя
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    # Проверяем, заполнен ли профиль
    if not user.hashed_age_range:
        raise HTTPException(status_code=400, detail="Профиль пользователя не заполнен")
    
    # Получаем предпочтения пользователя (дешифрованные)
    preferences = {}
    if user.encrypted_match_preferences:
        preferences = EncryptionService.decrypt_preferences(user.encrypted_match_preferences)
    
    # Получаем предложения с учетом предпочтений
    suggestions = get_confidential_suggestions(user_id, preferences, db)
    
    return suggestions


@router.post("/swipe/{user_id}")
def create_swipe(user_id: int, swipe_action: SwipeAction, db: Session = Depends(get_db)):
    """
    Создание свайпа (лайк или пропуск)
    Проверяет взаимность лайка и создает мэтч если нужно
    """
    # Проверяем существование пользователей
    swiper = db.query(DBUser).filter(DBUser.id == user_id).first()
    swiped = db.query(DBUser).filter(DBUser.id == swipe_action.swiped_user_id).first()
    
    if not swiper or not swiped:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    # Проверяем, не свайпал ли уже этот пользователь
    existing_swipe = db.query(DBSwipe).filter(
        and_(
            DBSwipe.swiper_id == user_id,
            DBSwipe.swiped_id == swipe_action.swiped_user_id
        )
    ).first()
    
    if existing_swipe:
        raise HTTPException(status_code=400, detail="Вы уже свайпнули этого пользователя")
    
    # Создаем новый свайп
    new_swipe = DBSwipe(
        swiper_id=user_id,
        swiped_id=swipe_action.swiped_user_id,
        is_like=swipe_action.is_like,
        is_match=False
    )
    db.add(new_swipe)
    
    # Если это лайк, проверяем взаимность
    is_match = False
    if swipe_action.is_like:
        # Ищем обратный лайк
        mutual_swipe = db.query(DBSwipe).filter(
            and_(
                DBSwipe.swiper_id == swipe_action.swiped_user_id,
                DBSwipe.swiped_id == user_id,
                DBSwipe.is_like == True
            )
        ).first()
        
        if mutual_swipe:
            # Создаем мэтч - обновляем оба свайпа
            new_swipe.is_match = True
            mutual_swipe.is_match = True
            is_match = True
            print(f"[MATCH] Создан мэтч между пользователями {user_id} и {swipe_action.swiped_user_id}")
        else:
            print(f"[SWIPE] Пользователь {user_id} лайкнул {swipe_action.swiped_user_id}, но взаимности пока нет")
    
    db.commit()
    
    return {
        "message": "Свайп сохранен",
        "is_match": is_match
    }


@router.get("/matches/{user_id}", response_model=list[Match])
def get_matches(user_id: int, db: Session = Depends(get_db)):
    """
    Получение списка мэтчей пользователя
    Показывает всех пользователей, с которыми есть взаимный лайк
    """
    # Проверяем существование пользователя
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    # Находим все мэтчи в обоих направлениях:
    # 1. Где текущий пользователь лайкнул другого (swiper_id = user_id)
    # 2. Где другой пользователь лайкнул текущего (swiped_id = user_id)
    matches_as_swiper = db.query(DBSwipe).filter(
        and_(
            DBSwipe.is_match == True,
            DBSwipe.swiper_id == user_id
        )
    ).all()
    
    matches_as_swiped = db.query(DBSwipe).filter(
        and_(
            DBSwipe.is_match == True,
            DBSwipe.swiped_id == user_id
        )
    ).all()
    
    # Собираем уникальные ID мэтченных пользователей
    matched_user_ids = set()
    result = []
    
    # Обрабатываем мэтчи, где текущий пользователь был swiper
    for swipe in matches_as_swiper:
        matched_user_id = swipe.swiped_id
        if matched_user_id not in matched_user_ids:
            matched_user_ids.add(matched_user_id)
            matched_user = db.query(DBUser).filter(DBUser.id == matched_user_id).first()
            if matched_user and matched_user.encrypted_name:
                decrypted_name = EncryptionService.decrypt_data(matched_user.encrypted_name)
                decrypted_photo_url = EncryptionService.decrypt_data(matched_user.encrypted_photo_url) if matched_user.encrypted_photo_url else None
                
                result.append(Match(
                    id=matched_user.id,
                    user_id=matched_user.id,
                    name=decrypted_name,
                    photo_url=decrypted_photo_url,
                    matched_at=swipe.created_at if swipe.created_at else datetime.now()
                ))
    
    # Обрабатываем мэтчи, где текущий пользователь был swiped
    for swipe in matches_as_swiped:
        matched_user_id = swipe.swiper_id
        if matched_user_id not in matched_user_ids:
            matched_user_ids.add(matched_user_id)
            matched_user = db.query(DBUser).filter(DBUser.id == matched_user_id).first()
            if matched_user and matched_user.encrypted_name:
                decrypted_name = EncryptionService.decrypt_data(matched_user.encrypted_name)
                decrypted_photo_url = EncryptionService.decrypt_data(matched_user.encrypted_photo_url) if matched_user.encrypted_photo_url else None
                
                result.append(Match(
                    id=matched_user.id,
                    user_id=matched_user.id,
                    name=decrypted_name,
                    photo_url=decrypted_photo_url,
                    matched_at=swipe.created_at if swipe.created_at else datetime.now()
                ))
    
    return result


@router.post("/report/{user_id}")
def create_report(user_id: int, report_data: ReportRequest, db: Session = Depends(get_db)):
    """
    Создание жалобы на пользователя
    """
    # Проверяем существование пользователей
    reporter = db.query(DBUser).filter(DBUser.id == user_id).first()
    reported = db.query(DBUser).filter(DBUser.id == report_data.reported_user_id).first()
    
    if not reporter or not reported:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    if user_id == report_data.reported_user_id:
        raise HTTPException(status_code=400, detail="Нельзя пожаловаться на самого себя")
    
    # Шифруем причину жалобы
    encrypted_reason = EncryptionService.encrypt_data(report_data.reason)
    
    # Создаем жалобу
    new_report = DBReport(
        reporter_id=user_id,
        reported_id=report_data.reported_user_id,
        encrypted_reason=encrypted_reason
    )
    
    db.add(new_report)
    db.commit()
    
    # В продакшене здесь должна быть логика уведомления администраторов
    
    return {
        "message": "Жалоба успешно отправлена",
        "report_id": new_report.id
    }


@router.post("/mock-users")
def create_mock_users(db: Session = Depends(get_db)):
    """
    Эндпоинт для создания тестовых пользователей (для демонстрации)
    """
    created_count = load_mock_users(db)
    return {
        "message": f"Создано {created_count} тестовых пользователей"
    }
