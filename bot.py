import os
import json
import asyncio
import re
import html
from dotenv import load_dotenv  # Notun: .env load korar jonno
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import BotCommand

# ==================== CONFIG ====================
# .env file theke environment variables load kora hocche
load_dotenv() 

# os.getenv diye token ta fetch kora hocche
API_TOKEN = os.getenv("BOT_TOKEN") 
DB_FILE = "thumbnails.json"
SETTINGS_FILE = "settings.json"

# Token na thakle jate bot agei error dey
if not API_TOKEN:
    print("--> [FATAL ERROR] .env file e BOT_TOKEN pawa jayni! Bot bondho hocche.")
    exit()

# ==================== FONT MAPPING ====================
NORMAL_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
CUSTOM_CHARS = "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗"
FONT_MAP = str.maketrans(NORMAL_CHARS, CUSTOM_CHARS)

def apply_custom_font(text: str) -> str:
    if not text:
        return ""
    
    parts = re.split(r'(\s+)', text)
    result = []
    
    for part in parts:
        if part.startswith('@'):
            result.append(f"<b>{html.escape(part)}</b>")
        elif not part.isspace():
            translated = part.translate(FONT_MAP)
            result.append(html.escape(translated))
        else:
            result.append(part)
            
    return "".join(result)

# ==================== DATABASE ====================
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_settings(data):
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# ==================== BOT ====================
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# ==================== COMMAND LIST POPUP ====================
async def set_bot_commands(bot: Bot):
    print("--> [DEBUG] Telegram e Command menu set kora hocche...")
    commands = [
        BotCommand(command="start", description="Bot start koro"),
        BotCommand(command="view", description="Current thumbnail dekho"),
        BotCommand(command="font", description="Custom font ON/OFF koro"),
        BotCommand(command="del", description="Thumbnail delete koro")
    ]
    await bot.set_my_commands(commands)
    print("--> [DEBUG] Command menu setup done!")

# ==================== /START COMMAND ====================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    print(f"--> [DEBUG] UID {message.from_user.id} /start command diyeche.")
    welcome_text = (
        "👋 <b>Welcome to SBRips Official Bot!</b>\n\n"
        "Ei bot er maddhome apni khub sohojei apnar video te custom thumbnail ar stylish font add korte parben.\n\n"
        "⚙️ <b>Kivabe Use Korben:</b>\n"
        "1️⃣ Jekono ekta chobi pathan, seta automatic thumbnail hisebe save hobe.\n"
        "2️⃣ /font command diye font style mode ON ba OFF korun.\n"
        "3️⃣ Erpor jekono video pathale bot automatic thumbnail ar notun font style add kore debe.\n\n"
        "📌 <i>Note: Caption-e kono word '@' diye shuru hole seta font change na hoye sudhu bold hobe.</i>\n\n"
        "⚡️ <b>Powered by SBRips</b>"
    )
    try:
        await message.answer(welcome_text, parse_mode="HTML")
        print("--> [DEBUG] Welcome message pathano success!")
    except Exception as e:
        print(f"--> [ERROR] Start message e jhamela: {e}")

# ==================== AUTO THUMBNAIL ====================
@dp.message(F.photo)
async def auto_save_thumb(message: types.Message):
    uid = str(message.from_user.id)
    print(f"--> [DEBUG] UID {uid} notun chobi pathiyeche.")
    
    fid = message.photo[-1].file_id
    db = load_db()
    db[uid] = fid
    save_db(db)
    
    print(f"--> [DEBUG] Thumbnail database e save hoyeche UID {uid} er jonno.")
    await message.answer("✅ New thumbnail auto-saved!")

# ==================== /VIEW ====================
@dp.message(Command("view"))
async def cmd_view(message: types.Message):
    uid = str(message.from_user.id)
    print(f"--> [DEBUG] UID {uid} /view command diyeche.")
    db = load_db()
    
    if uid in db:
        await message.answer_photo(db[uid], caption="🖼️ Your current thumbnail")
        print("--> [DEBUG] Thumbnail dekhano hoyeche.")
    else:
        await message.answer("❌ No thumbnail set. Send a photo to set one!")
        print("--> [DEBUG] Kono thumbnail chilo na.")

# ==================== /DEL ====================
@dp.message(Command("del"))
async def cmd_del(message: types.Message):
    uid = str(message.from_user.id)
    print(f"--> [DEBUG] UID {uid} /del command diyeche.")
    db = load_db()
    
    if uid in db:
        del db[uid]
        save_db(db)
        await message.answer("🗑️ Thumbnail deleted!")
        print("--> [DEBUG] Thumbnail delete complete.")
    else:
        await message.answer("❌ Nothing to delete")
        print("--> [DEBUG] Delete korar moto kichu chilo na.")

# ==================== /FONT ====================
@dp.message(Command("font"))
async def cmd_font(message: types.Message):
    uid = str(message.from_user.id)
    print(f"--> [DEBUG] UID {uid} /font command diyeche.")
    settings = load_settings()
    
    current_status = settings.get(uid, False)
    new_status = not current_status
    settings[uid] = new_status
    save_settings(settings)
    print(f"--> [DEBUG] Font status change hoyeche: {current_status} -> {new_status}")
    
    try:
        if new_status:
            await message.answer("✅ Custom Font mode is now <b>ON</b>.\nCaption ekhon 𝐓𝐞𝐥𝐞𝐠𝐫𝐚𝐦 𝐅𝐨𝐧𝐭𝐬 e convert hobe.", parse_mode="HTML")
        else:
            await message.answer("❌ Custom Font mode is now <b>OFF</b>.\nCaption ekhon Normal thakbe.", parse_mode="HTML")
        print("--> [DEBUG] Font status message pathano success!")
    except Exception as e:
        print(f"--> [ERROR] Font message pathate error: {e}")

# ==================== VIDEO ====================
@dp.message(F.video)
async def handle_video(message: types.Message):
    uid = str(message.from_user.id)
    print(f"--> [DEBUG] UID {uid} ekta video pathiyeche.")
    db = load_db()
    settings = load_settings()
    
    if uid not in db:
        await message.answer("⚠️ Please send a photo first to set it as a thumbnail!")
        print("--> [DEBUG] Video reject kora holo karon thumbnail nei.")
        return
    
    final_caption = message.caption or ""
    font_status = settings.get(uid, False)
    print(f"--> [DEBUG] Video caption pawa geche. Font mode: {'ON' if font_status else 'OFF'}")
    
    if font_status and final_caption:
        final_caption = apply_custom_font(final_caption)
        print("--> [DEBUG] Caption e custom font apply kora hoyeche.")
    else:
        final_caption = html.escape(final_caption)
        print("--> [DEBUG] Caption normal HTML e escape kora hoyeche.")
    
    try:
        print("--> [DEBUG] Final video send kora hocche...")
        await bot.send_video(
            chat_id=message.chat.id,
            video=message.video.file_id,
            caption=final_caption,
            parse_mode="HTML",
            cover=db[uid] 
        )
        print("--> [DEBUG] Video successfully pathano hoyeche!")
    except Exception as e:
        print(f"--> [ERROR] Video send korte giye issue: {e}")

# ==================== RUN ====================
async def main():
    print("🚀 Bot start hocche...")
    await set_bot_commands(bot)
    print("🚀 Polling shuru hocche. Ekhon message pathate paren!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
