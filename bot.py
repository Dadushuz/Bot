"""
Telegram shaxsiy yordamchi bot.
Ishga tushirish: python bot.py
Kerakli environment o'zgaruvchilari uchun .env.example fayliga qarang.
"""
import os
import logging
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import database as db
import claude_agent

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalomu alaykum! Men sizning shaxsiy yordamchingizman.\n\n"
        "Menga oddiy tilda yozing:\n"
        "• \"Ertaga bozorga borish kerak\" — vazifa qo'shaman\n"
        "• \"Vazifalarim nima?\" — ro'yxatni ko'rsataman\n"
        "• \"2 soatdan keyin dorini ichishni eslat\" — eslatma qo'yaman\n\n"
        "Buyruqlar: /tasks — vazifalar ro'yxati, /reminders — eslatmalar ro'yxati"
    )


async def tasks_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    tasks = db.list_tasks(user_id)
    if not tasks:
        await update.message.reply_text("Hozircha vazifalar yo'q ✅")
        return
    lines = [f"#{t['id']} — {t['title']}" for t in tasks]
    await update.message.reply_text("Sizning vazifalaringiz:\n" + "\n".join(lines))


async def reminders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    reminders = db.list_reminders(user_id)
    if not reminders:
        await update.message.reply_text("Faol eslatmalar yo'q ✅")
        return
    lines = [f"⏰ {r['remind_at']} — {r['text']}" for r in reminders]
    await update.message.reply_text("Sizning eslatmalaringiz:\n" + "\n".join(lines))


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    user_text = update.message.text

    await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    try:
        reply = claude_agent.handle_message(user_id, chat_id, user_text)
    except Exception as e:
        logger.exception("Agent xatosi")
        reply = "Kechirasiz, xatolik yuz berdi. Birozdan keyin qayta urinib ko'ring."
    await update.message.reply_text(reply)


async def check_reminders(app: Application):
    """Har daqiqada eslatmalarni tekshirib, vaqti kelganlarini yuboradi."""
    now_iso = datetime.now().isoformat()
    due = db.get_due_reminders(now_iso)
    for r in due:
        try:
            await app.bot.send_message(chat_id=r["chat_id"], text=f"⏰ Eslatma: {r['text']}")
            db.mark_reminder_sent(r["id"])
        except Exception:
            logger.exception(f"Eslatma yuborilmadi: {r['id']}")


def main():
    db.init_db()

    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("tasks", tasks_cmd))
    application.add_handler(CommandHandler("reminders", reminders_cmd))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_reminders, "interval", seconds=60, args=[application])
    scheduler.start()

    logger.info("Bot ishga tushdi...")
    application.run_polling()


if __name__ == "__main__":
    main()
