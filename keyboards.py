from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def main_menu(is_admin=False):
    kb = [
        [KeyboardButton(text="📝 TEST ISHLASH")],
        [KeyboardButton(text="👤 PROFIL"), KeyboardButton(text="🔄 TAXRIRLASH")],
        [KeyboardButton(text="👨‍💻 ADMINGA MUROJAT")],
        [KeyboardButton(text="🛑 STOP")]  # 🔴 STOP TUGMASI QO'SHILDI
    ]
    if is_admin:
        kb.insert(0, [KeyboardButton(text="⚙️ BOSHQARUV (ADMIN)")])
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def admin_test_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Yangi test va kalit", callback_data="add_full_test")],
        [InlineKeyboardButton(text="🗄 Arxiv (Sinf/Sana)", callback_data="view_archive")],
        [InlineKeyboardButton(text="📊 Natijalarni ko'rish", callback_data="view_results")],
        [InlineKeyboardButton(text="📥 Natijalarni eksport", callback_data="export_results")],
        [InlineKeyboardButton(text="🔍 Filtrli qidiruv", callback_data="filter_menu")],  # 🔴 YANGI
    ])

def get_test_keyboard(count, user_ans):
    kb = []
    for i in range(1, count + 1):
        ans = user_ans.get(str(i), " ")
        row = [
            InlineKeyboardButton(text=f"{i}-{'✅' if ans=='A' else 'A'}", callback_data=f"ans_{i}_A"),
            InlineKeyboardButton(text=f"{i}-{'✅' if ans=='B' else 'B'}", callback_data=f"ans_{i}_B"),
            InlineKeyboardButton(text=f"{i}-{'✅' if ans=='C' else 'C'}", callback_data=f"ans_{i}_C"),
            InlineKeyboardButton(text=f"{i}-{'✅' if ans=='D' else 'D'}", callback_data=f"ans_{i}_D")
        ]
        kb.append(row)
    kb.append([InlineKeyboardButton(text="📥 JAVOBLARNI YUBORISH", callback_data="submit_test")])
    return InlineKeyboardMarkup(inline_keyboard=kb)