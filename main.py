import os
import logging
from flask import Flask, request
from telegram import Update, ChatPermissions
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# --- কনফিগারেশন ---
BOT_TOKEN = "8246453395:AAED0WNd5ZgAT2bXUKocgMtHSM25XmxRApc"
# তোর গ্রুপ বা চ্যানেলের নাম
GROUP_NAME = "Mirzapur Cyber Venom (MCV)"

app = Flask(__name__)
application = ApplicationBuilder().token(BOT_TOKEN).build()

# ১. ইংলিশ ওয়েলকাম মেসেজ
async def welcome_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for new_user in update.message.new_chat_members:
        welcome_text = (
            f"Welcome, {new_user.full_name} to {GROUP_NAME}!\n"
            f"Thank you for joining. Please maintain group discipline.\n\n"
            f"• ID: {new_user.id}\n"
            f"• User: @{new_user.username if new_user.username else 'No Username'}\n"
            f"• Please do not post any links."
        )
        await update.message.reply_text(welcome_text)

# ২. প্রোটেকশন হ্যান্ডলার
async def handle_group_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    user = update.effective_user
    msg_text = update.message.text.lower()
    user_mention = f"@{user.username}" if user.username else user.first_name

    # এডমিন চেক
    admins = await context.bot.get_chat_administrators(update.effective_chat.id)
    admin_ids = [admin.user.id for admin in admins]
    if user.id in admin_ids: return

    # লিঙ্ক ডিটেকশন
    if "http" in msg_text or "t.me/" in msg_text or "@" in msg_text:
        await update.message.delete()
        await context.bot.send_message(update.effective_chat.id, f"🛑 {user_mention}, MCV গ্রুপে লিঙ্ক শেয়ার করা নিষেধ!")
        return

    # ইনবক্স ওয়ার্নিং
    if any(word in msg_text for word in ["ইনবক্স", "inbox", "কার লাগবে"]):
        scam_msg = (f"সম্মানিত {user_mention}, ইনবক্সে লেনদেন করে বাঁশ খেলে এডমিন বা সিইও দায়ী থাকবে না! 🤣")
        await update.message.reply_text(scam_msg)

# ৩. স্টার্ট মেসেজ (তোর পছন্দের নামসহ)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"আসসালামু আলাইকুম! আমি এখন **{GROUP_NAME}** চ্যাট গ্রুপ এবং চ্যানেলকে পাহারা দিচ্ছি।")

# Vercel এর জন্য রুট সেটআপ
@app.route('/webhook', methods=['POST'])
async def webhook():
    if request.method == "POST":
        update = Update.de_json(request.get_json(force=True), application.bot)
        await application.process_update(update)
    return 'ok'

@app.route('/')
def index():
    return 'MCV Bot is Running!'

# হ্যান্ডলার অ্যাড করা
application.add_handler(CommandHandler('start', start))
application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_member))
application.add_handler(MessageHandler(filters.ChatType.GROUPS & filters.TEXT, handle_group_messages))
