import telebot
from telebot import apihelper

TOKEN = "8310442172:AAH4IkFfKohsPbJTKVQWfSnVu57fVVEHnmM"
bot = telebot.TeleBot(TOKEN)

user_state = {}

@bot.message_handler(commands=['start'])
def start_message(message):
    text = (
        "📋 MENYU:\n"
        "1. Bitta username tekshirish\n"
        "2. Ro'yxat orqali tekshirish\n"
        "3. 5 xonali avtomatik qidirish\n"
        "4. Pattern bo‘yicha qidirish (masalan: a????)\n"
        "5. Chiqish\n\n"
        "Tanlang (1-5):"
    )
    bot.send_message(message.chat.id, text)
    user_state[message.chat.id] = "waiting_for_choice"

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)

    if state == "waiting_for_choice":
        choice = message.text.strip()
        if choice == "1":
            bot.send_message(chat_id, "🔹 Bitta username tekshirishni tanladingiz.\nIltimos, username yuboring (masalan: @example):")
            user_state[chat_id] = "check_single"
        elif choice == "4":
            bot.send_message(chat_id, "🔹 Pattern kiriting (masalan: a???? yoki vip_***):")
            user
bot.infinity_polling(skip_pending=True)
