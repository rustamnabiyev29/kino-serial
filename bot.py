import telebot
from telebot import types
import os
import json

TOKEN = "8270181139:AAEk66JxI-SVt1wbxQfYGs1sYJ3X4p4TeUM"
CHANNEL = "@nabiyevvvv122222"

bot = telebot.TeleBot(TOKEN)
user_lang = {}

DB_PATH = "db.json"
if not os.path.exists(DB_PATH):
    with open(DB_PATH, "w") as f:
        json.dump({}, f)

def load_db():
    with open(DB_PATH, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_PATH, "w") as f:
        json.dump(data, f, indent=4)

texts = {
    "ru": {
        "select_lang": "Добро пожаловать! 👋\n\nВыберите язык:",
        "must_sub": "Чтобы продолжить, подпишитесь на наш канал 👇",
        "btn_sub": "✅ Подписаться",
        "btn_check": "🔄 Проверить подписку",
        "sub_done": "✅ Подписка подтверждена!\n\nОтправьте код фильма:",
        "not_found": "❌ Фильм с таким кодом не найден",
    }
}

@bot.message_handler(commands=["start"])
def start(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(text="UZ🇺🇿", callback_data="lang_uz"),
        types.InlineKeyboardButton(text="RU🇷🇺", callback_data="lang_ru"),
        types.InlineKeyboardButton(text="EN🇺🇸", callback_data="lang_en")
    )
    bot.send_message(message.chat.id, texts["ru"]["select_lang"], reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("lang_"))
def select_language(call):
    chat_id = call.message.chat.id
    lang = call.data.split("_")[1]
    user_lang[chat_id] = lang
    bot.delete_message(chat_id, call.message.message_id)
    send_subscription_request(chat_id)

def send_subscription_request(chat_id):
    lang = user_lang.get(chat_id, "ru")
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(texts[lang]["btn_sub"], url=f"https://t.me/{CHANNEL[1:]}"),
        types.InlineKeyboardButton(texts[lang]["btn_check"], callback_data="check_sub")
    )
    bot.send_message(chat_id, texts[lang]["must_sub"], reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    chat_id = call.message.chat.id
    lang = user_lang.get(chat_id, "ru")
    status = bot.get_chat_member(CHANNEL, chat_id).status
    if status in ["member", "creator", "administrator"]:
        bot.delete_message(chat_id, call.message.message_id)
        bot.send_message(chat_id, texts[lang]["sub_done"])
    else:
        bot.answer_callback_query(call.id, "❌ Вы не подписаны", show_alert=True)

@bot.message_handler(content_types=['text'])
def send_movie(message):
    chat_id = message.chat.id
    lang = user_lang.get(chat_id, "ru")

    try:
        status = bot.get_chat_member(CHANNEL, chat_id).status
        if status not in ["member", "creator", "administrator"]:
            send_subscription_request(chat_id)
            return
    except:
        send_subscription_request(chat_id)
        return

    code = message.text.strip()
    db = load_db()

    # если есть file_id — отправляем мгновенно
    if code in db:
        bot.send_video(chat_id, db[code])
        return

    video_path = os.path.join("video", f"{code}.mp4")
    print("Ищу файл:", video_path)

    if os.path.exists(video_path):
        with open(video_path, "rb") as video:
            msg = bot.send_video(chat_id, video)
            file_id = msg.video.file_id
            db[code] = file_id
            save_db(db)
    else:
        bot.send_message(chat_id, texts[lang]["not_found"])
        
@bot.message_handler(content_types=['video'])
def get_file_id(message):
    print(message.video.file_id)
    bot.send_message(message.chat.id, f"file_id:\n\n{message.video.file_id}")

bot.polling(none_stop=True)


