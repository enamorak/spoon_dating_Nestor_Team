from sqlalchemy import create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

SQLALCHEMY_DATABASE_URL = "sqlite:///./primatch.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def drop_all_tables():
    """Удаляет все таблицы из базы данных"""
    Base.metadata.drop_all(bind=engine)

def create_db_and_tables():
    """Создает все таблицы в базе данных"""
    # Проверяем существование файла БД
    db_exists = os.path.exists("primatch.db")
    
    if db_exists:
        # Проверяем, есть ли таблицы и все ли столбцы присутствуют
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        if existing_tables:
            # Проверяем наличие нужных столбцов в таблице users
            if 'users' in existing_tables:
                existing_columns = [col['name'] for col in inspector.get_columns('users')]
                required_columns = [
                    'id', 'email_hash', 'password_hash', 'encrypted_name',
                    'hashed_age_range', 'hashed_personality_type', 'encrypted_bio',
                    'encrypted_photo_url', 'encrypted_match_preferences'
                ]
                
                # Если каких-то столбцов не хватает, пересоздаем таблицы
                missing_columns = set(required_columns) - set(existing_columns)
                if missing_columns:
                    print(f"Обнаружены недостающие столбцы: {missing_columns}. Пересоздаем таблицы...")
                    drop_all_tables()
    
    # Создаем все таблицы (если их нет, или после удаления)
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency для получения сессии БД"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


