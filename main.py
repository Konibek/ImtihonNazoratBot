import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TOKEN
from handlers import router
import database as db

# Xatoliklarni kuzatish uchun loglar
logging.basicConfig(level=logging.INFO)

async def main():
    # Ma'lumotlar bazasini tekshirish/yaratish
    await db.create_db()
    
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    
    # MUHIM: Handlerlarni dispatcherga ulash
    dp.include_router(router)
    
    print("🚀 Bot muvaffaqiyatli ishga tushdi...")
    
    try:
        # Eski xabarlarni o'chirib yuborish va yangilarini kutish
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("🛑 Bot to'xtatildi!")