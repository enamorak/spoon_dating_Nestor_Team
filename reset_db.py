"""
Скрипт для пересоздания базы данных
Удаляет существующую БД и создает новую с актуальной схемой
"""
import os
from app.models.database import drop_all_tables, create_db_and_tables, engine

def reset_database():
    """Удаляет и пересоздает базу данных"""
    print("Проверка существования базы данных...")
    
    db_file = "primatch.db"
    
    if os.path.exists(db_file):
        print(f"Найдена существующая база данных: {db_file}")
        print("Удаление всех таблиц...")
        drop_all_tables()
        print("Таблицы удалены.")
    else:
        print("База данных не найдена. Создание новой...")
    
    print("Создание таблиц с актуальной схемой...")
    create_db_and_tables()
    print("База данных успешно пересоздана!")
    print("\nВсе таблицы созданы с актуальными столбцами:")
    print("  - users (с hashed_personality_type и encrypted_match_preferences)")
    print("  - swipes (с уникальным ограничением)")
    print("  - reports")

if __name__ == "__main__":
    reset_database()


