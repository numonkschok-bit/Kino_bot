import os, json, asyncio, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Bot tirik!")
    def log_message(self,*a): pass
def run_server():
    HTTPServer(('0.0.0.0', int(os.environ.get("PORT",10000))), Handler).serve_forever()
threading.Thread(target=run_server, daemon=True).start()

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID","0"))
bot = Bot(token=TOKEN)
dp = Dispatcher()

try: KINOLAR=json.load(open("kino.json"))
except: KINOLAR={}
try: USERS=json.load(open("users.json"))
except: USERS=[]
try: KANALLAR=json.load(open("kanallar.json"))
except: KANALLAR=[]

kutilayotgan_kino={}
holat={}

def save():
    json.dump(KINOLAR, open("kino.json","w"), ensure_ascii=False)
    json.dump(USERS, open("users.json","w"))
    json.dump(KANALLAR, open("kanallar.json","w"))

# --- OBUNANI TEKSHIRISH FUNKSIYASI ---
async def obuna_tekshir(user_id):
    if not KANALLAR:
        return True  # Kanal qo'shilmagan bo'lsa - tekshirmaydi
    for kanal in KANALLAR:
        try:
            # @ ni olib tashlaymiz
            chat_id = kanal if kanal.startswith("@") else "@"+kanal
            member = await bot.get_chat_member(chat_id, user_id)
            if member.status in ["left", "kicked", "banned"]:
                return False
        except:
            return False
    return True

def obuna_tugmalari():
    btns=[]
    for kanal in KANALLAR:
        btns.append([InlineKeyboardButton(text=f"📢 {kanal} ga obuna bo'lish", url=f"https://t.me/{kanal.replace('@','')}")])
    btns.append([InlineKeyboardButton(text="✅ Obuna bo'ldim, tekshir", callback_data="tekshir_obuna")])
    return InlineKeyboardMarkup(inline_keyboard=btns)

# --- START ---
@dp.message(Command("start"))
async def start(m: types.Message):
    if str(m.from_user.id) not in USERS:
        USERS.append(str(m.from_user.id)); save()
    
    # ADMIN BO'LSA - PANELGA O'TADI
    if m.from_user.id == ADMIN_ID:
        await m.answer("Salom Boss! 👑\nKino qo'shish uchun kinoni menga tashla!", reply_markup=ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="🔐 Kanallar")],
            [KeyboardButton(text="📩 Xabar yuborish")],
        ], resize_keyboard=True))
        return

    # ODDIY ODAM BO'LSA - AVVAL OBUNANI TEKSHIRAMIZ
    if not await obuna_tekshir(m.from_user.id):
        await m.answer(
            "⚠️ Botdan foydalanish uchun avval kanalga obuna bo'ling!",
            reply_markup=obuna_tugmalari()
        )
        return
    await m.answer("Salom! 🎬\nKino kodini yoz! Masalan: 1")

# --- OBUNA BO'LDIM TUGMASI ---
@dp.callback_query(F.data=="tekshir_obuna")
async def tekshir_cb(c: types.CallbackQuery):
    if await obuna_tekshir(c.from_user.id):
        await c.message.edit_text("✅ Rahmat! Obuna tasdiqlandi!\n\nEndi kino kodini yoz! Masalan: 1")
    else:
        await c.answer("❌ Hali obuna bo'lmading! Avval kanalga obuna bo'l!", show_alert=True)

# --- KINO QO'SHADIGAN JOY - MANA SHU YER ---
@dp.message(lambda m: m.video or m.document)
async def kino_qabul(m: types.Message):
    if m.from_user.id != ADMIN_ID:
        await m.answer("Sen admin emassan! 😅")
        return
    file_id = m.video.file_id if m.video else m.document.file_id
    kutilayotgan_kino[m.from_user.id] = file_id
    await m.answer("Kino qabul qilindi! ✅\nEndi bu kinoga kod yoz! Masalan: 101")

@dp.message()
async def hamma(m: types.Message):
    if not m.text: return
    uid=m.from_user.id; text=m.text.strip()

    # ADMIN KOD YOZAYOTGAN BO'LSA
    if uid==ADMIN_ID and uid in kutilayotgan_kino:
        KINOLAR[text]=kutilayotgan_kino[uid]; save(); del kutilayotgan_kino[uid]
        await m.answer(f"Tayyor! 🔥\nKod: {text}\nOdamlar {text} deb yozsa, shu kinoni oladi!")
        return

    # ODDIY ODAM KINO SO'RASA - YANA OBUNANI TEKSHIRAMIZ
    if uid != ADMIN_ID:
        if not await obuna_tekshir(uid):
            await m.answer("⚠️ Avval kanalga obuna bo'l!", reply_markup=obuna_tugmalari())
            return
        if text in KINOLAR:
            await m.answer_video(KINOLAR[text], caption=f"🎬 Kod: {text}")
        else:
            await m.answer("Bunday kodli kino yo'q! 😢")

async def main(): await dp.start_polling(bot)
if __name__=="__main__": asyncio.run(main())
