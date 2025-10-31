import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import start, wiki, weather, translate, profile, tts, currency, chatgpt

# ✅ Bot obyektini to‘g‘ri yaratamiz
bot = Bot(token=BOT_TOKEN)

# ✅ Dispatcher va xotira
dp = Dispatcher(storage=MemoryStorage())

# ✅ Router’larni ulaymiz
dp.include_router(start.router)
dp.include_router(wiki.router)
dp.include_router(weather.router)
dp.include_router(translate.router)
dp.include_router(profile.router)
dp.include_router(tts.router)
dp.include_router(currency.router)
dp.include_router(chatgpt.router)


# ✅ Asosiy ishga tushirish funksiyasi
async def main():
    print("🤖 Bot ishga tushdi! Salohiddin ProBot tayyor!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
