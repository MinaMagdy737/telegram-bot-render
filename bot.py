import os
import random
import asyncio
from pyrogram import Client, filters
from pyrogram.raw import functions

# جلب التوكن من Environment Variables
BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in Environment Variables!")

# إعدادات البوت
app = Client("my_bot", bot_token=BOT_TOKEN)

# جلب جميع الإعدادات من Environment Variables
try:
    admin_id = int(os.environ["ADMIN_ID"])
    group_id = int(os.environ["GROUP_ID"])
    controller_id = int(os.environ["CONTROLLER_ID"])
except KeyError as e:
    raise ValueError(f"Environment variable {e} is not set!")

stop_char = os.environ.get("STOP_CHAR", "s")    # حرف الإيقاف، افتراضي "s"
start_char = os.environ.get("START_CHAR", "r")  # حرف التشغيل، افتراضي "r"
response_text = os.environ.get("RESPONSE_TEXT", "a")  # النص المرسل، افتراضي "a"

bot_active = True
peer_cache = None

# تحكم من الخاص
@app.on_message(filters.private & filters.user(controller_id))
async def control_handler(client, message):
    global bot_active
    text = (message.text or "").lower()
    if text == stop_char:
        bot_active = False
        await message.reply("❌ تم إيقاف الإرسال")
    elif text == start_char:
        bot_active = True
        await message.reply("✅ تم تفعيل الإرسال")

# إرسال عند أي رسالة من الادمن في الجروب
@app.on_message(filters.chat(group_id) & filters.user(admin_id))
async def group_handler(client, message):
    global bot_active, peer_cache
    if not bot_active:
        return

    if peer_cache is None:
        peer_cache = await client.resolve_peer(group_id)

    await client.invoke(
        functions.messages.SendMessage(
            peer=peer_cache,
            message=response_text,
            random_id=random.randint(1, 2**63 - 1),
            no_webpage=True,
            silent=True,
            background=True,
            clear_draft=True
        )
    )

# تشغيل البوت
app.run()
