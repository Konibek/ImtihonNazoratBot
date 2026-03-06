import sqlite3
import os

DB_NAME = "test_system.db"

def fix_database():
    print("🔧 Bazani tuzatish boshlandi...")
    
    # Bazaga ulanish
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Jadval tuzilishini tekshirish
    cursor.execute("PRAGMA table_info(tests)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print(f"Mavjud ustunlar: {column_names}")
    
    if 'max_attempts' not in column_names:
        print("🔄 max_attempts ustuni yo'q. Bazani yangilash kerak...")
        
        # Eski jadvalni qayta nomlash
        cursor.execute("ALTER TABLE tests RENAME TO tests_old")
        
        # Yangi jadval yaratish (8 ustun)
        cursor.execute('''CREATE TABLE tests 
            (test_code TEXT PRIMARY KEY, 
             file_id TEXT, 
             file_type TEXT, 
             question_count INTEGER, 
             answer_key TEXT, 
             class_name TEXT, 
             date TEXT,
             max_attempts INTEGER DEFAULT 0)''')
        
        # Eski ma'lumotlarni ko'chirish (7 ustun)
        cursor.execute('''INSERT INTO tests 
            (test_code, file_id, file_type, question_count, answer_key, class_name, date)
            SELECT test_code, file_id, file_type, question_count, answer_key, class_name, date
            FROM tests_old''')
        
        # Eski jadvalni o'chirish
        cursor.execute("DROP TABLE tests_old")
        
        conn.commit()
        print("✅ Baza muvaffaqiyatli yangilandi! 8 ustun yaratildi.")
    else:
        print("✅ Baza allaqachon to'g'ri tuzilgan.")
    
    # Tekshirish
    cursor.execute("PRAGMA table_info(tests)")
    new_columns = cursor.fetchall()
    print(f"Yangi ustunlar: {[col[1] for col in new_columns]}")
    
    conn.close()
    print("🔧 Baza tuzatish tugadi!")

if __name__ == "__main__":
    if os.path.exists(DB_NAME):
        fix_database()
    else:
        print(f"❌ {DB_NAME} fayli topilmadi!")