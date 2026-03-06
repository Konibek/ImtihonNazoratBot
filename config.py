import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

# 🔴 10 TA ADMIN ID (to'g'ridan-to'g'ri shu yerga yozamiz)
ADMIN_IDS = [
    1671113437,  # 1-Admin (Siz)
    7646254126,  # 2-Admin
    1234567890,  # 3-Admin
    2345678901,  # 4-Admin
    3456789012,  # 5-Admin
    4567890123,  # 6-Admin
    5678901234,  # 7-Admin
    6789012345,  # 8-Admin
    7890123456,  # 9-Admin
    8901234567,  # 10-Admin
]

def is_admin(user_id):
    """User ID adminligini tekshirish"""
    return user_id in ADMIN_IDS

# Eski kodlar uchun (agar kerak bo'lsa)
ADMIN_ID = ADMIN_IDS[0] if ADMIN_IDS else 0

if not TOKEN:
    raise ValueError("BOT_TOKEN topilmadi! .env faylini tekshiring.")