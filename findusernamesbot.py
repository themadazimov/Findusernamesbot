# username_search_bot.py
import telebot
import requests
import random
import string
import time
from telebot import types
from datetime import datetime, timedelta

TOKEN = "8310442172:AAH4IkFfKohsPbJTKVQWfSnVu57fVVEHnmM"
bot = telebot.TeleBot(TOKEN)

ADMIN_ID = 710638553                 # siz aytgan admin ID
PAY_CHANNEL = -1003410353250         # to‘lov screenshot jo'natiladigan kanal
PRICE = 20000                        # 20 000 so‘m
PREMIUM_DAYS = 30                    # 30 kun Premium

user_state = {}
premium_users = {}   # chat_id: expiry_date

# header sozlamalari
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
}

# PREMIUM TEKSHIRISH
def is_premium(chat_id):
    if chat_id not in premium_users:
        return False
    return premium_users[chat_id] > datetime.now()


# PREMIUMGA O‘TQAZISH
def activate_premium(chat_id):
    expiry = datetime.now() + timedelta(days=PREMIUM_DAYS)
    premium_users[chat_id] = expiry
    return expiry.strftime("%Y-%m-%d %H:%M")


# PREMIUM SO‘RASH FUNKSIYASI
def ask_for_payment(chat_id):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("💳 To‘lov qildim (screenshot yuboraman)", callback_data="send_ss")
    markup.add(btn)

    bot.send_message(
        chat_id,
        f"🔒 *Premium xizmat pullik.*\n\n"
        f"💰 Narx: *{PRICE} so‘m (30 kun)*\n"
        f"💳 Karta: *5614 6821 1560 4169*\n\n"
        f"To‘lovni qiling va *screenshot* yuboring.",
        reply_markup=markup,
        parse_mode="Markdown"
    )


# USER PREMIUM BO‘LMASA — MENYU BERILMAYDI
def check_access(chat_id):
    if not is_premium(chat_id):
        ask_for_payment(chat_id)
        return False
    return True


# USERNAME TEKSHIRUV FUNKSIYASI
def check_username_exists(username: str) -> bool:
    url = f"https://t.me/{username}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        text = r.text.lower()

        if r.status_code == 404:
            return False

        if "not found" in text or "invalid" in text:
            return False

        return True
    except:
        return False


# Pattern generatsiya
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


# START
@bot.message_handler(commands=['start'])
def start_message(message):
    chat_id = message.chat.id

    # PREMIUM CHECK
    if not check_access(chat_id):
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("1️⃣ Bitta tekshirish", "2️⃣ 5 xonali avtomatik qidirish", "3️⃣ Pattern bo‘yicha qidirish")
    markup.add("4️⃣ Ko‘p ism/username tekshirish")

    bot.send_message(chat_id, "📋 Quyidagi menyudan tanlang:", reply_markup=markup)
    user_state[chat_id] = "menu"


# CALLBACK – screenshot yuborish tugmasi
@bot.callback_query_handler(func=lambda call: call.data == "send_ss")
def send_ss_handler(call):
    user_state[call.message.chat.id] = "waiting_ss"
    bot.send_message(call.message.chat.id, "📸 Screenshot yuboring.")


# SCREENSHOT QABUL QILISH
@bot.message_handler(content_types=['photo'])
def handle_screenshot(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id, "")

    if state != "waiting_ss":
        return

    file_id = message.photo[-1].file_id

    bot.send_message(chat_id, "⏳ Screenshot qabul qilindi. Admin tekshiradi…")

    # ADMINGA YO'LLAYMIZ
    bot.send_photo(
        ADMIN_ID,
        file_id,
        caption=f"🧾 *Yangi to‘lov!* \n\nUser: `{chat_id}`\nTasdiqlaysizmi?",
        parse_mode="Markdown",
        reply_markup=approve_keyboard(chat_id)
    )

    user_state[chat_id] = "waiting_approve"


# ADMIN UCHUN TUGMA
def approve_keyboard(user_id):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"approve_{user_id}"))
    markup.add(types.InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_{user_id}"))
    return markup


# ADMIN TASDIQLASH
@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_"))
def approve_payment(call):
    if call.from_user.id != ADMIN_ID:
        return

    user_id = int(call.data.split("_")[1])
    expiry = activate_premium(user_id)

    bot.send_message(user_id, f"🎉 *To‘lov tasdiqlandi!* Premium faollashtirildi. Ishga tushirish uchun /start buyrug'ini bosing.\n⏰ Amal qilish muddati: *{expiry}*", parse_mode="Markdown")
    bot.send_message(ADMIN_ID, "✅ Premium faollashtirildi!")

# ADMIN RAD ETISH
@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_"))
def reject_payment(call):
    if call.from_user.id != ADMIN_ID:
        return

    user_id = int(call.data.split("_")[1])
    bot.send_message(user_id, "❌ To‘lov rad etildi. Iltimos qayta urinib ko‘ring.")
    bot.send_message(ADMIN_ID, "❌ Foydalanuvchi rad qilindi.")


# ASOSIY MESSAGE HANDLER
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    text = message.text
    state = user_state.get(chat_id)

    # PREMIUM CHECK
    if not check_access(chat_id):
        return

    if text.startswith("1"):
        bot.send_message(chat_id, "🔹 Username kiriting:")
        user_state[chat_id] = "check_single"

    elif text.startswith("2"):
        bot.send_message(chat_id, "🔍 Qidiruv boshlandi...")
        for u in generate_random_usernames(20):
            if check_username_exists(u):
                bot.send_message(chat_id, f"❌ @{u} — band")
            else:
                bot.send_message(chat_id, f"✅ @{u} — bo‘sh")
            time.sleep(0.3)
        start_message(message)

    elif text.startswith("3"):
        bot.send_message(chat_id, "Pattern kiriting:")
        user_state[chat_id] = "pattern_mode"

    elif text.startswith("4"):
        bot.send_message(chat_id, "Har bir username’ni yangi qatordan yozib yuboring.")
        user_state[chat_id] = "bulk_mode"

    elif state == "check_single":
        username = text.replace("@", "").strip()
        if check_username_exists(username):
            bot.send_message(chat_id, f"❌ @{username} — band")
        else:
            bot.send_message(chat_id, f"✅ @{username} — bo‘sh")
        start_message(message)

    elif state == "pattern_mode":
        pattern = text.strip()
        for u in generate_usernames_from_pattern(pattern, 20):
            if check_username_exists(u):
                bot.send_message(chat_id, f"❌ @{u} — band")
            else:
                bot.send_message(chat_id, f"✅ @{u} — bo‘sh")
        start_message(message)

    elif state == "bulk_mode":
        usernames = [u.replace("@", "").strip() for u in text.split("\n") if u.strip()]
        result = []
        for u in usernames:
            if check_username_exists(u):
                result.append(f"❌ @{u} — band")
            else:
                result.append(f"✅ @{u} — bo‘sh")
        bot.send_message(chat_id, "\n".join(result))
        start_message(message)


print("🤖 Bot ishga tushdi...")
bot.infinity_polling()

