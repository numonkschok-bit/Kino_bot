import os, json, asyncio, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# --- RENDER UCHUN ---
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

# --- OBUNANI TEKSHIRISH ---
async def obuna_tekshir(user_id):
    if not KANALLAR:
        return True
    for kanal in KANALLAR:
        try:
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

def admin_panel():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📊 Statistika"), KeyboardButton(text=" Kanallar")],
        [KeyboardButton(text="📩 Xabar yuborish")],
        [KeyboardButton(text="⏪ Orqaga")],
    ], resize_keyboard=True)

# --- START ---
@dp.message(Command("start"))
async def start(m: types.Message, state: FSMContext):
    await state.clear()  # 2-marta bossada ham ishlashi uchun - eng muhim qator

    if str(m.from_user.id) not in USERS:
        USERS.append(str(m.from_user.id))
        save()

    if m.from_user.id == ADMIN_ID:
        await m.answer("Salom Boss Nodir! 👑", reply_markup=admin_panel())
        return

    # Obuna tekshiruv
    if not await obuna_tekshir(m.from_user.id):
        await m.answer("⚠️ Botdan foydalanish uchun avval kanallarga obuna bo'ling!", reply_markup=obuna_tugmalari())
        return

    # Hamisha Asosiy menyu chiqadi - 1-marta ham, 2-marta ham, 10-marta ham
    await m.answer(
        "🎬 SALOM! KinoKod Botga xush kelibsiz!\n\n"
        "🎞 Kino kodini yozing va kinoni oling!\n"
        "🔍 Qidirish uchun kodni yuboring.",
        reply_markup=asosiy_menyu()
                              )

@dp.message(Command("admin"))
async def admin_cmd(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    await m.answer("Admin panelga xush kelibsiz!", reply_markup=admin_panel())

# --- ADMIN TUGMALARI - MANA SHULAR YO'Q EDI ---
@dp.message(F.text == "📊 Statistika")
async def stat(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    await m.answer(f"📊 Statistika:\n\n👤 Foydalanuvchilar: {len(USERS)} ta\n🎬 Kinolar: {len(KINOLAR)} ta\n🔐 Kanallar: {len(KANALLAR)} ta")
@dp.message(F.text.contains("Kanallar"))
async def kanallar(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
        if not KANALLAR:
        await m.answer(
            "Hozir majburiy obuna yo'q.\nQo'shish uchun tugmani bos:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="maj_kanal")]
            ])
        )
        return
    btns = []
    for i, kanal in enumerate(KANALLAR):
        btns.append([
            InlineKeyboardButton(text=f"📢 {kanal}", url=f"https://t.me/{kanal.replace('@','')}"),
            InlineKeyboardButton(text="❌ O'chirish", callback_data=f"del_kanal_{i}")
        ])
    btns.append([InlineKeyboardButton(text="➕ Yangi kanal qo'shish", callback_data="maj_kanal")])
    await m.answer("🔐 Kanallar ro'yxati:", reply_markup=InlineKeyboardMarkup(inline_keyboard=btns))
    
@dp.callback_query(F.data.startswith("del_kanal_"))
async def del_bitta(c: types.CallbackQuery):
    idx = int(c.data.replace("del_kanal_", ""))
    if idx < len(KANALLAR):
        ochirilgan = KANALLAR.pop(idx)
        save()
        await c.answer(f"{ochirilgan} o'chirildi ✅")
        await c.message.edit_text(f"✅ {ochirilgan} o'chirildi!\nQolgan kanallar: {len(KANALLAR)} ta")
    else:
        await c.answer("Bu kanal topilmadi!")

@dp.callback_query(F.data == "del_hammasi")
async def del_hammasi(c: types.CallbackQuery):
    KANALLAR.clear()
    save()
    await c.message.edit_text("✅ Hamma majburiy obuna o'chirildi!\nEndi odamlar obunasiz kino oladi.")
@dp.message(F.text == "📩 Xabar yuborish")
async def xabar_sorash(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    holat[m.from_user.id] = "xabar_kutish"
    await m.answer("Hamma odamga yuboriladigan xabarni yoz:")

@dp.message(F.text == "⏪ Orqaga")
async def orqaga(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    await m.answer("Asosiy menyu", reply_markup=admin_panel())

# --- MAJBURIY OBUNA CALLBACK ---
@dp.callback_query(F.data == "tekshir_obuna")
async def tekshir_cb(c: types.CallbackQuery):
    if await obuna_tekshir(c.from_user.id):
        await c.message.edit_text("✅ Rahmat! Obuna tasdiqlandi!\n\nEndi kino kodini yoz! Masalan: 1")
    else:
        await c.answer("❌ Hali obuna bo'lmading! Avval kanalga obuna bo'l!", show_alert=True)

@dp.callback_query(F.data.startswith("maj_"))
async def maj_tanlash(c: types.CallbackQuery):
    await c.answer()
    holat[c.from_user.id] = "kanal_kutish"
    await c.message.answer("Kanal username ni yubor: @kinonk_bot kabi")

@dp.callback_query(F.data == "orqaga_admin")
async def orqaga_cb(c: types.CallbackQuery):
    await c.message.answer("Admin panel", reply_markup=admin_panel())

# --- KINO QO'SHISH ---
@dp.message(lambda m: m.video or m.document)
async def kino_qabul(m: types.Message):
    if m.from_user.id != ADMIN_ID:
        await m.answer("Sen admin emassan! 😅")
        return
    file_id = m.video.file_id if m.video else m.document.file_id
    kutilayotgan_kino[m.from_user.id] = file_id
    await m.answer("Kino qabul qilindi! ✅\nEndi bu kinoga kod yoz! Masalan: 101")

# --- HAMMA XABAR ---
@dp.message()
async def hamma(m: types.Message):
    if not m.text: return
    uid = m.from_user.id; text = m.text.strip()

    # 1. Xabar yuborish holati
    if holat.get(uid) == "xabar_kutish":
        count = 0
        for u in USERS:
            try:
                await bot.send_message(u, f"📩 Admin xabari:\n\n{text}"); count += 1
            except: pass
        holat.pop(uid)
        await m.answer(f"Tayyor! {count} ta odamga yuborildi ✅")
        return

    # 2. Kanal qo'shish holati
    if holat.get(uid) == "kanal_kutish":
        KANALLAR.append(text); save(); holat.pop(uid)
        await m.answer(f"Majburiy obuna qo'shildi: {text} ✅")
        return

    # 3. Admin kod yozayotgan bo'lsa
    if uid == ADMIN_ID and uid in kutilayotgan_kino:
        if text in KINOLAR:
            await m.answer("Bu kod band! Boshqa kod yoz!")
            return
        KINOLAR[text] = kutilayotgan_kino[uid]; save(); del kutilayotgan_kino[uid]
        await m.answer(f"Tayyor! 🔥 Kod: {text}\nOdamlar {text} deb yozsa, shu kinoni oladi!")
        return

    # 4. Oddiy odam kino so'rasa
    if uid != ADMIN_ID:
        if not await obuna_tekshir(uid):
            await m.answer("⚠️ Avval kanalga obuna bo'l!", reply_markup=obuna_tugmalari())
            return
        if text in KINOLAR:
            await m.answer_video(KINOLAR[text], caption=f"🎬 Kod: {text}")
        else:
            await m.answer("Bunday kodli kino yo'q! 😢")

async def main(): await dp.start_polling(bot)
if __name__ == "__main__": asyncio.run(main())
