import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TOKEN
from handlers import router
import database as db

# Loglarni sozlash
logging.basicConfig(level=logging.INFO)

async def main():
    print("🚀 Bot SQLite bazasi bilan ishga tushdi...")
    
    # Ma'lumotlar bazasini yaratish
    await db.create_db()
    
    # Bot va Dispatcher yaratish
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    
    # Handlerlarni ulash
    dp.include_router(router)
    
    print("🤖 Bot muvaffaqiyatli ishga tushdi!")
    print(f"📊 Bot username: @SUPPERTEKSHIRBOT")
    
    try:
        # Eski xabarlarni o'chirish
        await bot.delete_webhook(drop_pending_updates=True)
        # Pollingni boshlash
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot to'xtatildi!")
    except Exception as e:
        print(f"❌ Xatolik yuz berdi: {e}")