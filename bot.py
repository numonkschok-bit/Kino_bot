import os
import json
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# Renderni uyg'otish uchun sayt
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot tirik!")

def run_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(('0.0.0.0', port), Handler)
    server.serve_forever()

threading.Thread(target=run_server, daemon=True).start()

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
bot = Bot(token=TOKEN)
dp = Dispatcher()

try:
    with open("kino.json", "r") as f:
        KINOLAR = json.load(f)
except:
    KINOLAR = {}

kutilayotgan_kino = {}

def saqlash():
    with open("kino.json", "w") as f:
        json.dump(KINOLAR, f)

@dp.message(Command("start"))
async def start(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer("Salom, Boss Nodir! 👑\nKinoni tashla, men kod so'rayman!")
    else:
        await message.answer("Salom! 🎬\nKino kodini yoz! Masalan: 1")

@dp.message(lambda m: m.video or m.document)
async def kino_qabul(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Sen admin emassan! 😅")
        return
    if message.video:
        file_id = message.video.file_id
    else:
        file_id = message.document.file_id
    kutilayotgan_kino[message.from_user.id] = file_id
    await message.answer("Kino qabul qilindi! ✅\nEndi bu kinoga kod yoz! Masalan: 1")

@dp.message()
async def hamma_xabar(message: types.Message):
    user_id = message.from_user.id
    text = message.text.strip() if message.text else ""
    if user_id == ADMIN_ID and user_id in kutilayotgan_kino:
        kod = text
        KINOLAR[kod] = kutilayotgan_kino[user_id]
        saqlash()
        del kutilayotgan_kino[user_id]
        await message.answer(f"Tayyor! 🔥\nKod: {kod}\nEndi boshqalar {kod} deb yozsa, shu kinoni oladi!")
        return
    if text in KINOLAR:
        await message.answer_video(video=KINOLAR[text], caption=f"Sening kinong! 🎬 Kod: {text}")
    else:
        await message.answer("Bunday kodli kino yo'q! 😢\nKod to'g'riligini tekshir!")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
