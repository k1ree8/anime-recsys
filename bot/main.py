import asyncio
import aiohttp
import os
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
API_URL = os.getenv("API_URL")

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start_handler(message: Message):
    welcome_text = (
        "Привет! 🎬 Я умная рекомендательная система аниме.\n\n"
        "Найди ID любимых аниме командой: <code>/find Ванпанчмен</code>\n"
        "Получи рекомендации командой: <code>/new 20, 16498, 1535</code>"
    )
    await message.answer(welcome_text, parse_mode="HTML")

@dp.message(Command("find"))
async def find_handler(message: Message):
    query = message.text.replace("/find", "").strip()
    if not query:
        await message.answer("Напиши название, например: <code>/find Атака титанов</code>", parse_mode="HTML")
        return
    
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{API_URL}search?query={query}") as response:
            data = await response.json()
            if not data:
                await message.answer("Ничего не найдено 😢")
                return
            
            text = "🔍 <b>Результаты поиска:</b>\n\n"
            for item in data:
                text += f"ID: <b>{item['anime_id']}</b> — {item['title']}\n"
            text += "\nСкопируй нужный ID и используй команду /new !"
            await message.answer(text, parse_mode="HTML")

@dp.message(Command("new"))
async def new_user_handler(message: Message):
    ids_str = message.text.replace("/new", "").strip()
    if not ids_str:
        await message.answer("Напиши ID через запятую, например: <code>/new 1535, 16498</code>", parse_mode="HTML")
        return
    
    try:
        anime_ids = [int(x.strip()) for x in ids_str.split(",")]
    except ValueError:
        await message.answer("Ошибка! Убедись, что пишешь только цифры через запятую.")
        return
    
    await message.answer("⏳ Анализирую твои вкусы...")

    async with aiohttp.ClientSession() as session:
        async with session.post(f"{API_URL}recommend", json={"anime_ids": anime_ids}) as response:
            if response.status == 200:
                data = await response.json()
                recs = data.get("recommendations", [])

                text = "🔥 <b>Твои персональные рекомендации:</b>\n\n"
                for i, rec in enumerate(recs, 1):
                    text += f"{i}. <b>{rec['title']}</b>\n🎭 <i>{rec['genres']}</i>\n\n"
                await message.answer(text, parse_mode="HTML")
            else:
                await message.answer("❌ Ошибка. Возможно, таких ID нет в базе.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())