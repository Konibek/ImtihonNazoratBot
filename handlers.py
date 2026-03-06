import aiosqlite
import csv
import tempfile
import os
import re
import random
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import database as db
import keyboards as kb
import utils
from config import is_admin, ADMIN_ID

router = Router()

MOTIVATIONS = [
    "🌟 Bilim — baxt keltirar, bilim — saodat!",
    "📚 Bugungi harakat — ertangi natija. Omad yor bo'lsin!",
    "🚀 Maqsadingiz sari to'xtamang, eng yaxshisi hali oldinda!"
]

class Form(StatesGroup):
    name = State()
    school = State()
    class_name = State()
    test_code = State()
    solving = State()

class AdminForm(StatesGroup):
    waiting_file = State()
    waiting_count = State()
    waiting_key = State()
    waiting_code = State()
    waiting_class = State()
    waiting_attempts = State()
    waiting_school_filter = State()
    waiting_test_filter = State()

# ============================================
# 🔴 STOP FUNKSIYASI
# ============================================
async def stop_command(message: Message, state: FSMContext):
    """STOP tugmasi bosilganda barcha amallarni bekor qilish"""
    await state.clear()
    is_admin_user = is_admin(message.from_user.id)
    quote = random.choice(MOTIVATIONS)
    await message.answer(
        f"🛑 **AMAL BEKOR QILINDI!**\n\n"
        f"👋 Salom, {message.from_user.first_name}!\n"
        f"✨ {quote}\n\n"
        f"Menyudan bo'limni tanlang:",
        reply_markup=kb.main_menu(is_admin_user)
    )

@router.message(F.text == "🛑 STOP")
async def stop_handler(message: Message, state: FSMContext):
    await stop_command(message, state)

# --- FOYDALANUVCHI ---

@router.message(CommandStart())
async def cmd_start(message: Message):
    is_admin_user = is_admin(message.from_user.id)
    quote = random.choice(MOTIVATIONS)
    await message.answer(
        f"👋 Salom, {message.from_user.first_name}!\n✨ {quote}\nMenyudan bo'limni tanlang:",
        reply_markup=kb.main_menu(is_admin_user)
    )

@router.message(F.text == "📝 TEST ISHLASH")
async def start_test_process(message: Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    if user:
        await message.answer(f"🚀 Xush kelibsiz, {user['name']}!\nTest kodini yuboring:")
        await state.set_state(Form.test_code)
    else:
        await message.answer("📝 Avval ro'yxatdan o'tamiz. Ism-familiyangizni yuboring:")
        await state.set_state(Form.name)

@router.message(Form.name)
async def get_name(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    await state.update_data(name=message.text)
    await message.answer(
        "🏫 Maktabingizni kiriting:",
        reply_markup=kb.main_menu(is_admin(message.from_user.id))
    )
    await state.set_state(Form.school)

@router.message(Form.school)
async def get_school(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    await state.update_data(school=message.text)
    await message.answer(
        "📚 Sinfingizni kiriting:",
        reply_markup=kb.main_menu(is_admin(message.from_user.id))
    )
    await state.set_state(Form.class_name)

@router.message(Form.class_name)
async def get_class(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    data = await state.get_data()
    await db.update_user(message.from_user.id, data['name'], data['school'], message.text)
    await message.answer(
        "✅ Saqlandi! Endi test kodini yuboring:",
        reply_markup=kb.main_menu(is_admin(message.from_user.id))
    )
    await state.set_state(Form.test_code)

@router.message(Form.test_code)
async def process_test_code(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    test = await db.get_test(message.text)
    if not test:
        return await message.answer(
            "❌ Xato kod! Qayta urinib ko'ring.",
            reply_markup=kb.main_menu(is_admin(message.from_user.id))
        )
    
    test_dict = dict(test)
    
    # CHEKLOVNI TEKSHIRISH
    max_attempts = test_dict.get('max_attempts', 0)
    
    if max_attempts > 0:
        attempt_count = await db.get_attempt_count(message.from_user.id, message.text)
        
        if attempt_count >= max_attempts:
            return await message.answer(
                f"❌ Siz bu testni {max_attempts} marta ishlagansiz!\n"
                f"Boshqa test kodini kiriting yoki admin bilan bog'lanib qo'shimcha urinish so'rang."
            )
    
    await state.update_data(test_data=test_dict, user_answers={})
    
    if test['file_type'] == 'photo':
        await message.answer_photo(test['file_id'], caption=f"📚 Kod: {test['test_code']}")
    else:
        await message.answer_document(test['file_id'], caption=f"📚 Kod: {test['test_code']}")
    
    await message.answer("Javoblarni belgilang:", reply_markup=kb.get_test_keyboard(test['question_count'], {}))
    await state.set_state(Form.solving)

@router.callback_query(F.data.startswith("ans_"))
async def handle_choice(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data.get('test_data'): 
        return
    
    _, q_num, choice = callback.data.split("_")
    user_ans = data.get('user_answers', {})
    user_ans[q_num] = choice
    await state.update_data(user_answers=user_ans)
    await callback.message.edit_reply_markup(reply_markup=kb.get_test_keyboard(data['test_data']['question_count'], user_ans))
    await callback.answer()

@router.callback_query(F.data == "submit_test")
async def submit_test(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_info = await db.get_user(callback.from_user.id)
    test_data = data.get('test_data')
    user_ans = data.get('user_answers', {})
    
    if not test_data: 
        return await callback.answer("Ma'lumotlar topilmadi.")
    
    # Kalitni tahlil qilish
    key_dict = {}
    pairs = re.findall(r'(\d+)\s*[-]?\s*([A-D])', test_data['answer_key'].upper())
    if pairs:
        key_dict = dict(pairs)
    else:
        key_dict = dict(re.findall(r'(\d+)([A-D])', test_data['answer_key'].upper()))
    
    # Natijani hisoblash
    score = 0
    for q_num, correct_answer in key_dict.items():
        if user_ans.get(q_num) == correct_answer:
            score += 1
    
    total = int(test_data['question_count'])
    perc = (score / total) * 100 if total > 0 else 0
    
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    await db.save_result(callback.from_user.id, user_info['name'], user_info['school'], 
                         user_info['class_name'], test_data['test_code'], score, perc, date_str)
    
    # URINISHNI HISOBGA OLISH
    await db.update_attempt_count(callback.from_user.id, test_data['test_code'])

    # Diplom yaratish
    if perc >= 90:
        rank = 1
    elif perc >= 80:
        rank = 2
    elif perc >= 70:
        rank = 3
    else:
        rank = 4
    
    doc_path = utils.generate_document(
        user_data={
            'name': user_info['name'],
            'school': user_info['school'],
            'class_name': user_info['class_name']
        },
        test_data={
            'test_code': test_data['test_code'],
            'class_name': test_data['class_name'],
            'date': test_data['date'],
            'question_count': test_data['question_count']
        },
        rank=rank,
        score=score,
        percent=perc
    )
    
    # Qancha urinish qolganini ko'rsatish
    max_attempts = test_data.get('max_attempts', 0)
    if max_attempts > 0:
        attempt_count = await db.get_attempt_count(callback.from_user.id, test_data['test_code'])
        remaining = max_attempts - attempt_count
        attempt_text = f"\n\n📊 Qolgan urinishlar: {remaining}/{max_attempts}"
    else:
        attempt_text = "\n\n📊 Cheksiz urinish"
    
    result_text = f"✅ Test yakunlandi!\n\n👤 O'quvchi: {user_info['name']}\n📊 Natija: {score}/{total}\n📈 Foiz: {perc:.1f}%\n🏫 Sinf: {user_info['class_name']}\n📋 Test kodi: {test_data['test_code']}{attempt_text}"
    
    # Rasmni yuborish
    if doc_path and os.path.exists(doc_path):
        try:
            await callback.message.answer_photo(
                FSInputFile(doc_path), 
                caption=result_text
            )
        except Exception as e:
            print(f"Rasm yuborishda xato: {e}")
            await callback.message.answer(result_text + "\n\n⚠️ Sertifikat yuborishda xatolik")
    else:
        await callback.message.answer(result_text + "\n\n⚠️ Sertifikat yaratilmadi (shablon topilmadi)")
    
    await state.clear()
    await callback.answer()

@router.message(F.text == "🔄 TAXRIRLASH")
async def edit_profile(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    await message.answer("🔄 Ism-familiyangizni yuboring:")
    await state.set_state(Form.name)

@router.message(F.text == "👨‍💻 ADMINGA MUROJAT")
async def contact_admin(message: Message):
    await message.answer("Admin bilan bog'lanish: @Birlikyoshlaryetakchisi")

@router.message(F.text == "👤 PROFIL")
async def show_profile(message: Message):
    user = await db.get_user(message.from_user.id)
    if user:
        text = f"👤 Ism: {user['name']}\n🏫 Maktab: {user['school']}\n📚 Sinf: {user['class_name']}"
    else:
        text = "Profilingiz topilmadi. Iltimos, ro'yxatdan o'ting."
    await message.answer(text)

# --- ADMIN ---

@router.message(F.text == "⚙️ BOSHQARUV (ADMIN)")
async def admin_panel(message: Message):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if is_admin(message.from_user.id):
        await message.answer("⚙️ Admin boshqaruv paneli:", reply_markup=kb.admin_test_menu())
    else:
        await message.answer("Bu bo'lim faqat adminlar uchun!")

@router.callback_query(F.data == "add_full_test")
async def add_test_step1(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    await callback.message.answer("📁 Test faylini yuboring (rasm yoki PDF):")
    await state.set_state(AdminForm.waiting_file)
    await callback.answer()

@router.message(AdminForm.waiting_file, F.photo | F.document)
async def add_test_step2(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    if message.photo:
        f_id = message.photo[-1].file_id
        f_type = 'photo'
    else:
        f_id = message.document.file_id
        f_type = 'doc'
    await state.update_data(f_id=f_id, f_type=f_type)
    await message.answer("🔢 Savollar sonini kiriting (masalan: 20):")
    await state.set_state(AdminForm.waiting_count)

@router.message(AdminForm.waiting_count)
async def add_test_step3(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    try:
        count = int(message.text)
        await state.update_data(count=count)
        await message.answer("🔑 Kalitni kiriting (masalan: 1A2B3C4D yoki 1-A,2-B formatida):")
        await state.set_state(AdminForm.waiting_key)
    except ValueError:
        await message.answer("❌ Iltimos, son kiriting!")

@router.message(AdminForm.waiting_key)
async def add_test_step4(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    await state.update_data(key=message.text.upper())
    await message.answer("🆔 Test kodini kiriting (masalan: MATH2024):")
    await state.set_state(AdminForm.waiting_code)

@router.message(AdminForm.waiting_code)
async def add_test_step5(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    await state.update_data(code=message.text)
    await message.answer("🏫 Sinfni kiriting (masalan: 9-A):")
    await state.set_state(AdminForm.waiting_class)

@router.message(AdminForm.waiting_class)
async def add_test_step6(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    await state.update_data(class_name=message.text)
    
    await message.answer(
        "📊 **Nechta marta ishlash mumkin?**\n\n"
        "0 - Cheksiz\n"
        "1 - 1 marta\n"
        "2 - 2 marta\n"
        "3 - 3 marta\n"
        "va hokazo...\n\n"
        "Faqat son yuboring:"
    )
    await state.set_state(AdminForm.waiting_attempts)

@router.message(AdminForm.waiting_attempts)
async def add_test_final(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    
    try:
        max_attempts = int(message.text)
        if max_attempts < 0:
            await message.answer("❌ Manfiy son kiritmang! 0 yoki musbat son kiriting.")
            return
        
        d = await state.get_data()
        
        await db.add_test(
            d['code'], 
            d['f_id'], 
            d['f_type'], 
            d['count'], 
            d['key'], 
            d['class_name'], 
            datetime.now().strftime("%Y-%m-%d"),
            max_attempts
        )
        
        if max_attempts == 0:
            attempt_text = "♾️ Cheksiz"
        elif max_attempts == 1:
            attempt_text = "🔴 1 marta"
        else:
            attempt_text = f"🟡 {max_attempts} marta"
        
        await message.answer(
            f"✅ Test saqlandi!\n\n"
            f"📋 Kod: {d['code']}\n"
            f"🏫 Sinf: {d['class_name']}\n"
            f"📊 Cheklov: {attempt_text}\n"
            f"❓ Savollar: {d['count']} ta"
        )
        
        await state.clear()
        
    except ValueError:
        await message.answer("❌ Iltimos, faqat son yuboring! Masalan: 0, 1, 2, ...")

# ============================================
# 📊 ADMIN UCHUN NATIJALAR BO'LIMI
# ============================================

@router.callback_query(F.data == "view_results")
async def view_results(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT * FROM results 
                ORDER BY date DESC 
                LIMIT 20
            """) as cursor:
                results = await cursor.fetchall()
        
        if not results:
            await callback.message.answer("📊 Hali hech qanday natija yo'q.")
            await callback.answer()
            return
        
        msg = "📊 **OXIRGI 20 NATIJA:**\n\n"
        
        for r in results:
            msg += f"👤 {r['name']}\n"
            msg += f"🏫 {r['school']}, {r['class_name']}\n"
            msg += f"📋 Test: {r['test_code']}\n"
            msg += f"📊 Natija: {r['score']} ta to'g'ri ({r['percentage']:.1f}%)\n"
            msg += f"📅 {r['date']}\n"
            msg += "─" * 20 + "\n"
        
        if len(msg) > 4096:
            for i in range(0, len(msg), 4096):
                await callback.message.answer(msg[i:i+4096])
        else:
            await callback.message.answer(msg)
            
    except Exception as e:
        await callback.message.answer(f"❌ Xatolik: {e}")
    
    await callback.answer()


@router.callback_query(F.data == "view_archive")
async def view_archive(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            async with conn.execute("SELECT DISTINCT class_name FROM results") as cursor:
                classes = await cursor.fetchall()
        
        if not classes:
            await callback.message.answer("📊 Hali hech qanday natija yo'q.")
            await callback.answer()
            return
        
        buttons = []
        for class_row in classes:
            class_name = class_row[0]
            if class_name:
                buttons.append([InlineKeyboardButton(
                    text=f"📚 {class_name}", 
                    callback_data=f"class_{class_name}"
                )])
        
        buttons.append([InlineKeyboardButton(text="🔙 ORQAGA", callback_data="back_to_admin")])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        await callback.message.answer("📚 Sinfni tanlang:", reply_markup=keyboard)
        
    except Exception as e:
        await callback.message.answer(f"❌ Xatolik: {e}")
    
    await callback.answer()


@router.callback_query(F.data.startswith("class_"))
async def show_class_results(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    class_name = callback.data.replace("class_", "")
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT * FROM results 
                WHERE class_name = ? 
                ORDER BY percentage DESC 
                LIMIT 20
            """, (class_name,)) as cursor:
                results = await cursor.fetchall()
        
        if not results:
            await callback.message.answer(f"📊 {class_name} sinfida natijalar yo'q.")
            await callback.answer()
            return
        
        msg = f"📊 **{class_name} SINFI NATIJALARI (TOP 20):**\n\n"
        
        for i, r in enumerate(results, 1):
            msg += f"{i}. 👤 {r['name']}\n"
            msg += f"   📊 {r['score']} ta to'g'ri ({r['percentage']:.1f}%)\n"
            msg += f"   📅 {r['date']}\n"
            msg += f"   📋 {r['test_code']}\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Sinfga qaytish", callback_data="view_archive")]
        ])
        
        if len(msg) > 4096:
            for i in range(0, len(msg), 4096):
                await callback.message.answer(msg[i:i+4096])
        else:
            await callback.message.answer(msg, reply_markup=keyboard)
        
    except Exception as e:
        await callback.message.answer(f"❌ Xatolik: {e}")
    
    await callback.answer()


@router.callback_query(F.data == "export_results")
async def export_results(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("SELECT * FROM results ORDER BY date DESC") as cursor:
                results = await cursor.fetchall()
        
        if not results:
            await callback.message.answer("📊 Eksport qilish uchun natijalar yo'q.")
            await callback.answer()
            return
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Ism', 'Maktab', 'Sinf', 'Test kodi', 'Ball', 'Foiz', 'Sana'])
            for r in results:
                writer.writerow([
                    r['name'], 
                    r['school'], 
                    r['class_name'], 
                    r['test_code'], 
                    r['score'],
                    f"{r['percentage']:.1f}",
                    r['date']
                ])
            temp_file = f.name
        
        await callback.message.answer_document(
            FSInputFile(temp_file),
            caption="📊 Barcha natijalar CSV formatida"
        )
        
        os.unlink(temp_file)
        
    except Exception as e:
        await callback.message.answer(f"❌ Eksport qilishda xatolik: {e}")
    
    await callback.answer()


@router.callback_query(F.data == "back_to_admin")
async def back_to_admin(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    await callback.message.edit_text(
        "⚙️ Admin boshqaruv paneli:",
        reply_markup=kb.admin_test_menu()
    )
    await callback.answer()


# ============================================
# 🔍 FILTRLI QIDIRUV
# ============================================

@router.callback_query(F.data == "filter_menu")
async def filter_menu_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏫 Maktab bo'yicha", callback_data="filter_school")],
        [InlineKeyboardButton(text="📚 Sinf bo'yicha", callback_data="filter_class")],
        [InlineKeyboardButton(text="📋 Test kodi bo'yicha", callback_data="filter_test")],
        [InlineKeyboardButton(text="🔙 ORQAGA", callback_data="back_to_admin")]
    ])
    
    await callback.message.edit_text(
        "🔍 **Qidiruv filtrini tanlang:**\n\n"
        "Qaysi bo'yicha qidirmoqchisiz?",
        reply_markup=keyboard
    )
    await callback.answer()


# Maktab bo'yicha filtr
@router.callback_query(F.data == "filter_school")
async def filter_school_handler(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    await callback.message.edit_text(
        "🏫 **Maktab nomini kiriting:**\n\n"
        "Masalan: 1-sonli maktab"
    )
    await state.set_state(AdminForm.waiting_school_filter)
    await callback.answer()


@router.message(F.text)
async def show_school_results(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    
    # State ni tekshirish
    current_state = await state.get_state()
    if current_state != AdminForm.waiting_school_filter.state:
        return
    
    school = message.text
    await state.clear()
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT * FROM results 
                WHERE school LIKE ? 
                ORDER BY date DESC LIMIT 30
            """, (f'%{school}%',)) as cursor:
                results = await cursor.fetchall()
        
        if not results:
            await message.answer(f"📊 '{school}' maktabidan natijalar topilmadi.")
            return
        
        msg = f"📊 **{school} MAKTABI NATIJALARI:**\n\n"
        for r in results:
            msg += f"👤 {r['name']} | {r['class_name']}\n"
            msg += f"📊 {r['score']} ball | {r['percentage']:.1f}%\n"
            msg += f"📋 {r['test_code']} | 📅 {r['date']}\n"
            msg += "─" * 30 + "\n"
        
        if len(msg) > 4096:
            for i in range(0, len(msg), 4096):
                await message.answer(msg[i:i+4096])
        else:
            await message.answer(msg)
            
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


# Sinf bo'yicha filtr
@router.callback_query(F.data == "filter_class")
async def filter_class_handler(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            async with conn.execute("SELECT DISTINCT class_name FROM results") as cursor:
                classes = await cursor.fetchall()
        
        if not classes:
            await callback.message.edit_text("📊 Hali hech qanday natija yo'q.")
            await callback.answer()
            return
        
        buttons = []
        for class_row in classes:
            class_name = class_row[0]
            if class_name:
                buttons.append([InlineKeyboardButton(
                    text=f"📚 {class_name}", 
                    callback_data=f"class_filter_{class_name}"
                )])
        
        buttons.append([InlineKeyboardButton(text="🔙 ORQAGA", callback_data="filter_menu")])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        await callback.message.edit_text("📚 **Sinfni tanlang:**", reply_markup=keyboard)
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {e}")
    
    await callback.answer()


@router.callback_query(F.data.startswith("class_filter_"))
async def show_class_filter_results(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    class_name = callback.data.replace("class_filter_", "")
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT * FROM results 
                WHERE class_name = ? 
                ORDER BY percentage DESC 
                LIMIT 30
            """, (class_name,)) as cursor:
                results = await cursor.fetchall()
        
        if not results:
            await callback.message.edit_text(f"📊 {class_name} sinfida natijalar yo'q.")
            await callback.answer()
            return
        
        msg = f"📊 **{class_name} SINFI NATIJALARI:**\n\n"
        for i, r in enumerate(results, 1):
            msg += f"{i}. 👤 {r['name']}\n"
            msg += f"   📊 {r['score']} ball | {r['percentage']:.1f}%\n"
            msg += f"   🏫 {r['school']} | 📅 {r['date']}\n"
            msg += f"   📋 {r['test_code']}\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Filtrga qaytish", callback_data="filter_menu")]
        ])
        
        if len(msg) > 4096:
            for i in range(0, len(msg), 4096):
                await callback.message.answer(msg[i:i+4096])
        else:
            await callback.message.edit_text(msg, reply_markup=keyboard)
        
    except Exception as e:
        await callback.message.edit_text(f"❌ Xatolik: {e}")
    
    await callback.answer()


# Test kodi bo'yicha filtr
@router.callback_query(F.data == "filter_test")
async def filter_test_handler(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return await callback.answer("Ruxsat yo'q!")
    
    await callback.message.edit_text(
        "📋 **Test kodini kiriting:**\n\n"
        "Masalan: MATH2024"
    )
    await state.set_state(AdminForm.waiting_test_filter)
    await callback.answer()


@router.message(F.text)
async def show_test_results(message: Message, state: FSMContext):
    # 🔴 STOP TEKSHIRISH
    if message.text == "🛑 STOP":
        await stop_command(message, state)
        return
    
    if not is_admin(message.from_user.id):
        return
    
    # State ni tekshirish
    current_state = await state.get_state()
    if current_state != AdminForm.waiting_test_filter.state:
        return
    
    test_code = message.text
    await state.clear()
    
    try:
        async with aiosqlite.connect(db.DB_NAME) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT * FROM results 
                WHERE test_code = ? 
                ORDER BY percentage DESC 
                LIMIT 30
            """, (test_code,)) as cursor:
                results = await cursor.fetchall()
        
        if not results:
            await message.answer(f"📊 '{test_code}' test kodiga natijalar topilmadi.")
            return
        
        msg = f"📊 **TEST KODI: {test_code}**\n\n"
        for i, r in enumerate(results, 1):
            msg += f"{i}. 👤 {r['name']} | {r['class_name']}\n"
            msg += f"   📊 {r['score']} ball | {r['percentage']:.1f}%\n"
            msg += f"   🏫 {r['school']} | 📅 {r['date']}\n\n"
        
        if len(msg) > 4096:
            for i in range(0, len(msg), 4096):
                await message.answer(msg[i:i+4096])
        else:
            await message.answer(msg)
            
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")