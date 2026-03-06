import aiosqlite

DB_NAME = "test_system.db"

async def create_db():
    """Bazadagi barcha jadvallarni yaratish"""
    async with aiosqlite.connect(DB_NAME) as db:
        # Testlar jadvali (MAX_ATTEMPTS QO'SHILGAN - 8 ta ustun)
        await db.execute('''CREATE TABLE IF NOT EXISTS tests 
            (test_code TEXT PRIMARY KEY, 
             file_id TEXT, 
             file_type TEXT, 
             question_count INTEGER, 
             answer_key TEXT, 
             class_name TEXT, 
             date TEXT,
             max_attempts INTEGER DEFAULT 0)''')  # 🔴 8-ustun
        
        # Natijalar jadvali
        await db.execute('''CREATE TABLE IF NOT EXISTS results 
            (user_id INTEGER, 
             name TEXT, 
             school TEXT, 
             class_name TEXT, 
             test_code TEXT, 
             score INTEGER, 
             percentage REAL, 
             date TEXT)''')
        
        # Foydalanuvchilar jadvali
        await db.execute('''CREATE TABLE IF NOT EXISTS users 
            (user_id INTEGER PRIMARY KEY, 
             name TEXT, 
             school TEXT, 
             class_name TEXT)''')
        
        # Urinishlar jadvali
        await db.execute('''CREATE TABLE IF NOT EXISTS attempts
            (user_id INTEGER, 
             test_code TEXT, 
             attempt_count INTEGER DEFAULT 0,
             last_attempt TEXT,
             PRIMARY KEY (user_id, test_code))''')
        
        await db.commit()
        print("✅ Baza muvaffaqiyatli yaratildi!")

async def add_test(code, f_id, f_type, count, key, class_n, date, max_attempts=0):
    """Yangi test qo'shish (max_attempts bilan)"""
    async with aiosqlite.connect(DB_NAME) as db:
        # 🔴 8 ta qiymat yuborilyapti
        await db.execute(
            "INSERT OR REPLACE INTO tests VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (code, f_id, f_type, count, key, class_n, date, max_attempts)
        )
        await db.commit()
        print(f"✅ Test qo'shildi: {code}, cheklov: {max_attempts}")

# Qolgan funksiyalar o'zgarmaydi...
# ============================================
# FOYDALANUVCHILAR BILAN ISHLASH
# ============================================

async def update_user(u_id, name, school, class_n):
    """Foydalanuvchi ma'lumotlarini saqlash yoki yangilash"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO users VALUES (?, ?, ?, ?)", 
            (u_id, name, school, class_n)
        )
        await db.commit()

async def get_user(u_id):
    """Foydalanuvchi ma'lumotlarini olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ?", 
            (u_id,)
        ) as cursor:
            return await cursor.fetchone()

# ============================================
# TESTLAR BILAN ISHLASH
# ============================================

async def add_test(code, f_id, f_type, count, key, class_n, date, max_attempts=0):
    """Yangi test qo'shish (max_attempts bilan)"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO tests VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (code, f_id, f_type, count, key, class_n, date, max_attempts)
        )
        await db.commit()
        print(f"✅ Test qo'shildi: {code}, cheklov: {max_attempts}")

async def get_test(code):
    """Test ma'lumotlarini olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM tests WHERE test_code = ?", 
            (code,)
        ) as cursor:
            return await cursor.fetchone()

async def get_all_tests():
    """Barcha testlarni olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM tests ORDER BY date DESC") as cursor:
            return await cursor.fetchall()

async def delete_test(code):
    """Testni o'chirish"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM tests WHERE test_code = ?", (code,))
        await db.commit()
        print(f"✅ Test o'chirildi: {code}")

# ============================================
# NATIJALAR BILAN ISHLASH
# ============================================

async def save_result(u_id, name, school, cls, code, score, perc, date):
    """Test natijasini saqlash"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO results VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (u_id, name, school, cls, code, score, perc, date)
        )
        await db.commit()

async def get_results(limit=50):
    """Oxirgi natijalarni olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM results ORDER BY date DESC LIMIT ?", 
            (limit,)
        ) as cursor:
            return await cursor.fetchall()

async def get_results_by_class(class_name):
    """Sinf bo'yicha natijalarni olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM results WHERE class_name = ? ORDER BY percentage DESC", 
            (class_name,)
        ) as cursor:
            return await cursor.fetchall()

async def get_results_by_test(test_code):
    """Test kodi bo'yicha natijalarni olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM results WHERE test_code = ? ORDER BY percentage DESC", 
            (test_code,)
        ) as cursor:
            return await cursor.fetchall()

async def get_user_results(u_id):
    """Foydalanuvchining barcha natijalarini olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM results WHERE user_id = ? ORDER BY date DESC", 
            (u_id,)
        ) as cursor:
            return await cursor.fetchall()

# ============================================
# URINISHLAR (ATTEMPTS) BILAN ISHLASH - YANGI!
# ============================================

async def get_attempt_count(user_id, test_code):
    """Foydalanuvchining testni necha marta ishlaganini olish"""
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute(
            "SELECT attempt_count FROM attempts WHERE user_id=? AND test_code=?",
            (user_id, test_code)
        ) as cursor:
            result = await cursor.fetchone()
            return result[0] if result else 0

async def update_attempt_count(user_id, test_code):
    """Urinishlar sonini yangilash (1 ga oshirish)"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''INSERT INTO attempts (user_id, test_code, attempt_count, last_attempt)
                          VALUES (?, ?, 1, datetime('now'))
                          ON CONFLICT(user_id, test_code) DO UPDATE SET
                          attempt_count = attempt_count + 1,
                          last_attempt = datetime('now')''',
                          (user_id, test_code))
        await db.commit()

async def reset_attempts(user_id, test_code):
    """Urinishlarni qayta o'rnatish (admin uchun)"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM attempts WHERE user_id=? AND test_code=?",
            (user_id, test_code)
        )
        await db.commit()
        print(f"✅ Urinishlar qayta o'rnatildi: user={user_id}, test={test_code}")

async def get_all_attempts():
    """Barcha urinishlarni olish (admin uchun)"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute('''
            SELECT attempts.*, users.name 
            FROM attempts 
            LEFT JOIN users ON attempts.user_id = users.user_id
            ORDER BY last_attempt DESC
        ''') as cursor:
            return await cursor.fetchall()

# ============================================
# STATISTIKA
# ============================================

async def get_statistics():
    """Umumiy statistika"""
    async with aiosqlite.connect(DB_NAME) as db:
        stats = {}
        
        # Foydalanuvchilar soni
        async with db.execute("SELECT COUNT(*) FROM users") as cursor:
            stats['users'] = (await cursor.fetchone())[0]
        
        # Testlar soni
        async with db.execute("SELECT COUNT(*) FROM tests") as cursor:
            stats['tests'] = (await cursor.fetchone())[0]
        
        # Natijalar soni
        async with db.execute("SELECT COUNT(*) FROM results") as cursor:
            stats['results'] = (await cursor.fetchone())[0]
        
        # Urinishlar soni
        async with db.execute("SELECT COUNT(*) FROM attempts") as cursor:
            stats['attempts'] = (await cursor.fetchone())[0]
        
        # O'rtacha ball
        async with db.execute("SELECT AVG(percentage) FROM results") as cursor:
            avg = await cursor.fetchone()
            stats['avg_percentage'] = round(avg[0], 1) if avg[0] else 0
        
        return stats

# ============================================
# TESTNI TEKSHIRISH VA TOZALASH
# ============================================

async def check_test_limit(user_id, test_code):
    """Foydalanuvchi testni ishlashga ruxsati borligini tekshirish"""
    test = await get_test(test_code)
    if not test:
        return False, "Test topilmadi!"
    
    max_attempts = test['max_attempts']
    
    # 0 = cheksiz
    if max_attempts == 0:
        return True, "Cheksiz urinish"
    
    attempt_count = await get_attempt_count(user_id, test_code)
    
    if attempt_count >= max_attempts:
        return False, f"Siz bu testni {max_attempts} marta ishlagansiz!"
    
    remaining = max_attempts - attempt_count
    return True, f"{remaining} ta urinish qoldi"

async def clear_database():
    """Butun bazani tozalash (faqat admin uchun!)"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM attempts")
        await db.execute("DELETE FROM results")
        await db.execute("DELETE FROM tests")
        await db.execute("DELETE FROM users")
        await db.commit()
        print("⚠️ Baza tozalandi!")