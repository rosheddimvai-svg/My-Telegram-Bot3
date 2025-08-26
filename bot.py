import os
from fastapi import FastAPI, Request
from aiogram import Bot, Dispatcher, types

# আপনার Bot Token (Render এ environment variable হিসাবে রাখাই ভালো)
BOT_TOKEN = os.getenv("BOT_TOKEN", "8465301969:AAEbRo0YQmjyiuqWNtdbq7tWgtoj-WSRAqc")

# যেসব চ্যানেল/গ্রুপে মেম্বার হতে হবে
ALLOWED_CHANNELS = [
    -1002997475093,
    -1003012501049,
    -1002323042564
]

WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "https://your-app.onrender.com")
WEBHOOK_PATH = f"/webhook/{BOT_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"

WEBAPP_HOST = "0.0.0.0"
WEBAPP_PORT = int(os.getenv("PORT", 8000))

bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher(bot)
app = FastAPI()


async def is_user_allowed(user_id: int) -> bool:
    """
    ইউজার অন্তত একটি ALLOWED_CHANNELS এ মেম্বার কিনা চেক করবে
    """
    for channel_id in ALLOWED_CHANNELS:
        try:
            member = await bot.get_chat_member(channel_id, user_id)
            if member.status in ["member", "administrator", "creator"]:
                return True
        except Exception:
            continue
    return False


@app.on_event("startup")
async def on_startup():
    await bot.set_webhook(WEBHOOK_URL)


@app.on_event("shutdown")
async def on_shutdown():
    await bot.delete_webhook()


@app.post(WEBHOOK_PATH)
async def telegram_webhook(request: Request):
    update = await request.json()
    telegram_update = types.Update(**update)
    await dp.process_update(telegram_update)
    return {"ok": True}


# Bot Handlers
@dp.message_handler(commands=["start"])
async def start_cmd(message: types.Message):
    uid = message.from_user.id
    if await is_user_allowed(uid):
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.add(types.KeyboardButton(
            "Open Mini App",
            web_app=types.WebAppInfo(url="https://your-app.onrender.com/webapp")
        ))
        await message.answer("✅ আপনার অ্যাক্সেস আছে। নিচে বাটন ক্লিক করুন:", reply_markup=kb)
    else:
        await message.answer("🚫 দুঃখিত, আপনি অনুমোদিত চ্যানেলগুলোর মেম্বার নন।")


# শুধু টেস্টের জন্য WebApp রুট (HTML দেবে)
@app.get("/webapp")
async def webapp_page():
    return """
    <html>
      <head><title>My Mini App</title></head>
      <body>
        <h2>Welcome to Private Mini App 🚀</h2>
        <p>Only approved members can see this.</p>
      </body>
    </html>
    """


# লোকাল রান করার জন্য (Webhook এর দরকার নেই)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=WEBAPP_HOST, port=WEBAPP_PORT)
