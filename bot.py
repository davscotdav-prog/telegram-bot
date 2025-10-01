from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
import sqlite3
import os

API_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

conn = sqlite3.connect("videos.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS videos (keyword TEXT, file_id TEXT)")
conn.commit()

@dp.message_handler(content_types=['video'])
async def handle_video(message: types.Message):
    chat_member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    if chat_member.is_chat_admin():
        file_id = message.video.file_id
        keyword = f"video{message.message_id}"
        c.execute("INSERT INTO videos VALUES (?, ?)", (keyword, file_id))
        conn.commit()
        deep_link = f"https://t.me/{(await bot.me).username}?start={keyword}"
        await message.reply(f"Video saved ✅\nHere’s the link: {deep_link}")
    else:
        await message.reply("❌ Only admins can upload videos.")

@dp.message_handler(commands=['start'])
async def start_command(message: types.Message):
    args = message.get_args()
    if args:
        c.execute("SELECT file_id FROM videos WHERE keyword=?", (args,))
        row = c.fetchone()
        if row:
            await message.answer_video(row[0])
        else:
            await message.reply("⚠️ Invalid or expired link.")
    else:
        await message.reply("👋 Hello! Send me a special video link to get started.")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
