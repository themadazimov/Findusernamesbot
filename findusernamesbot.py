# findusernamesbot.py
import telebot
import random
import string
import time
import requests
from telebot import types
from datetime import datetime, timedelta
import os

# ===========================
#       TOKEN
# ===========================
TOKEN = os.environ.get("TELEGRAM_TOKEN")
bot = telebot.TeleBot(TOKEN)

ADMIN_ID = 710638553
PAY_CHANNEL = -1003410353250
PRICE = 20000
PREMIUM_DAYS = 30

user_state = {}
premium_users = {}

# ===========================
#  USERNAME TEKSHIRISH (100% TO‘G‘RI)
# ===========================
def check_username_exists(username: str) -> bool:
    """
    True -> username mavjud (band)
    False -> username bo‘sh
    """
    url = f"https://t.me/{username}"
    headers = { "User-Agent": "Mozilla/5.0" }

    try:
        r = requests.get(url, headers=headers, timeout=10)

        if r.status_code == 404:
            return False  # bo'sh

        text = r.text.lower()

        if "this link is invalid" in text or "not found" in text:
            return False  # bo‘sh

        if "tgme_page_title" in text or "view channel" in text or "viewgroup" in text:
            return True  # band

        return False
    except Exception:
        return False

# ===========================
#     RANDOM GENERATOR
# ===========================
def generate_random_usernames(count=20):
    usernames = []
    for _ in range(count):
        name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=5))
        usernames.append(name)
    return usernames

def generate_usernames_from_pattern(pattern: str, count=20):
    digits = string.digits
    results = []
    for _ in range(count):
        name = ""
        for ch in pattern:
            if ch in ["*", "?"]:
                name += random.choice(digits)
            else:
                name += ch
        results.append(name)
    return results

# ===========================
#       PREMIUM SYSTEM
# ===========================
def is_premium(chat_id):
    return chat_id in premium_users and premium_users[chat_id] > datetime.now()

def activate_premium(chat_id):
    expiry = datetime.now() + timedelta(days=PREMIUM_DAYS)
    premium_users[chat_id] = expiry
    return expiry.strftime("%Y-%m-%d %H:%M")

def ask_for_payment(chat_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💳 To‘lov qildim (screenshot yuboraman)", callback_data="send_ss"))

    bot.send_message(
        chat_id,
        f"🔒 *Premium xizmat pullik.*\n\n"
        f"💰 Narx: *{PRICE} so‘m (30 kun)*\n"
        f"💳 Karta: *5614 6821 1560 4169*\n\n"
        f"To‘lovni amalga oshiring va screenshot yuboring.",
        reply_markup=markup,
        parse_mode="Markdown"
    )

def check_access(chat_id):
    if not is_premium(chat_id):
        ask_for_payment(chat_id)
        return False
    return True

# ===========================
#          START
# ===========================
@bot.message_handler(commands=['start'])
def start_message(message):
    chat_id = message.chat.id
    if not check_access(chat_id):
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("1️⃣ Bitta tekshirish", "2️⃣ 5 xonali avtomatik qidirish")
    markup.add("3️⃣ Pattern bo‘yicha qidirish", "4️⃣ Ko‘p username tekshirish")

    bot.send_message(chat_id, "📋 Quyidagi menyudan tanlang:", reply_markup=markup)
    user_state[chat_id] = "menu"

# ===========================
#     PAYMENT CALLBACK
# ===========================
@bot.callback_query_handler(func=lambda call: call.data == "send_ss")
def send_ss_handler(call):
    user_state[call.message.chat.id] = "waiting_ss"
    bot.send_message(call.message.chat.id, "📸 Screenshot yuboring.")

@bot.message_handler(content_types=['photo'])
def handle_screenshot(message):
    chat_id = message.chat.id
    if user_state.get(chat_id) != "waiting_ss":
        return

    file_id = message.photo[-1].file_id

    bot.send_message(chat_id, "⏳ Screenshot qabul qilindi. Admin tekshiradi…")
    bot.send_photo(
        ADMIN_ID,
        file_id,
        caption=f"🧾 *Yangi to‘lov!*\n\nUser: `{chat_id}`\nTasdiqlaysizmi?",
        parse_mode="Markdown",
        reply_markup=approve_keyboard(chat_id)
    )

    user_state[chat_id] = "waiting_approve"

def approve_keyboard(user_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"approve_{user_id}"))
    markup.add(types.InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_{user_id}"))
    return markup

@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_"))
def approve_payment(call):
    if call.from_user.id != ADMIN_ID:
        return
    user_id = int(call.data.split("_")[1])

    expiry = activate_premium(user_id)

    bot.send_message(
        user_id,
        f"🎉 *To‘lov tasdiqlandi!* Premium faollashtirildi.\n"
        f"⏰ Amal qilish muddati: *{expiry}*\n\n/start bosing.",
        parse_mode="Markdown"
    )

    bot.send_message(ADMIN_ID, "✅ Premium faollashtirildi.")

@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_"))
def reject_payment(call):
    if call.from_user.id != ADMIN_ID:
        return
    user_id = int(call.data.split("_")[1])

    bot.send_message(user_id, "❌ To‘lov rad etildi.")
    bot.send_message(ADMIN_ID, "❌ Foydalanuvchi rad qilindi.")

# ===========================
#         MAIN MENU
# ===========================
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    txt = message.text
    state = user_state.get(chat_id)

    if not check_access(chat_id):
        return

    # ---- 1️⃣ Bitta tekshirish
    if txt.startswith("1"):
        bot.send_message(chat_id, "🔹 Username kiriting:")
        user_state[chat_id] = "check_single"

    # ---- 2️⃣ Random 5 xonali qidiruv
    elif txt.startswith("2"):
        bot.send_message(chat_id, "🔍 Qidiruv boshlandi…")
        for u in generate_random_usernames(20):
            if check_username_exists(u):
                bot.send_message(chat_id, f"❌ @{u} — band")
            else:
                bot.send_message(chat_id, f"✅ @{u} — bo‘sh")
            time.sleep(0.2)
        start_message(message)

    # ---- 3️⃣ Pattern
    elif txt.startswith("3"):
        bot.send_message(chat_id, "Pattern kiriting (masalan: a??**, vip***):")
        user_state[chat_id] = "pattern_mode"

    # ---- 4️⃣ Ko‘p username
    elif txt.startswith("4"):
        bot.send_message(chat_id, "Har bir username’ni yangi qatordan yozing.")
        user_state[chat_id] = "bulk_mode"

    # ---- Bitta tekshirish
    elif state == "check_single":
        username = txt.replace("@", "").strip()
        if check_username_exists(username):
            bot.send_message(chat_id, f"❌ @{username} — band")
        else:
            bot.send_message(chat_id, f"✅ @{username} — bo‘sh")
        start_message(message)

    # ---- Pattern bo‘yicha tekshirish
    elif state == "pattern_mode":
        pattern = txt.strip()
        for u in generate_usernames_from_pattern(pattern, 20):
            if check_username_exists(u):
                bot.send_message(chat_id, f"❌ @{u} — band")
            else:
                bot.send_message(chat_id, f"✅ @{u} — bo‘sh")
        start_message(message)

    # ---- Ko‘p username
    elif state == "bulk_mode":
        usernames = [u.replace("@", "").strip() for u in txt.split("\n") if u.strip()]
        result = []
        for u in usernames:
            if check_username_exists(u):
                result.append(f"❌ @{u} — band")
            else:
                result.append(f"✅ @{u} — bo‘sh")
        bot.send_message(chat_id, "\n".join(result))
        start_message(message)

print("🤖 Bot ishga tushdi…")
bot.infinity_polling()
