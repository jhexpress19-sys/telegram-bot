import re
import os
from telegram import Update
from telegram.constants import ChatType
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.getenv("BOT_TOKEN", "PASTE_YOUR_TOKEN_HERE")

GREET_TEXT = "Салом {name}! Раҳмат ки навиштӣ 🙂 Агар касе вақт дошта бошад, ҷавоб диҳад, хуб мешуд 🙌"
FOLLOWUP_TEXT = "Дӯстон, паёми {name} ҳоло ҳам бе ҷавоб аст. Кӣ метавонад кӯмак кунад ё ҷавоб диҳад? 🙂"
AD_WARNING = "{name}, илтимос, бе иҷозати маъмур реклама нагузоред 🙏 Паёми шумо ҳазф шуд."

AD_KEYWORDS = [r"казино", r"инвест", r"крипто", r"ставк", r"пул", r"даромад"]
URL_PATTERN = r"(https?://|www\\.)"

pending = {}

def display_name(update):
    user = update.effective_user
    return user.first_name or "дӯст"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Салом! Ман боти гурӯҳии худ ҳастам 🙂")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in [ChatType.GROUP, ChatType.SUPERGROUP]:
        return

    text = update.message.text or ""
    if re.search(URL_PATTERN, text) or any(re.search(k, text, re.I) for k in AD_KEYWORDS):
        await update.message.delete()
        await update.message.chat.send_message(AD_WARNING.format(name=display_name(update)))
        return

    chat_id = update.effective_chat.id
    msg_id = update.message.message_id
    name = display_name(update)

    async def greet(_):
        await context.bot.send_message(chat_id, GREET_TEXT.format(name=name), reply_to_message_id=msg_id)

    async def remind(_):
        await context.bot.send_message(chat_id, FOLLOWUP_TEXT.format(name=name), reply_to_message_id=msg_id)

    context.job_queue.run_once(greet, 180)
    context.job_queue.run_once(remind, 300)

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

print("Bot is running...")
app.run_polling()
