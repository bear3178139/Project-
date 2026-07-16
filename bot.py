import telebot
from telebot import types
import json
import random
import os

TOKEN = "8966759746:AAF3Fvi4x1IpS84wFmNXOypTK7P-cu1AW74"
CHANNEL ="@KinoChannelo"
ADMIN_ID ="8364758177"
DATA_FILE ="participants.json"

bot = telebot.TeleBot(TOKEN)

# تحميل بيانات المشاركين
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        participants = json.load(file)
else:
    participants = {}


# حفظ البيانات
def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(participants, file, ensure_ascii=False, indent=4)


# بداية البوت
@bot.message_handler(commands=["start"])
def start(message):
    keyboard = types.InlineKeyboardMarkup()

    join_button = types.InlineKeyboardButton(
        "📢 انضم للقناة",
        url="https://t.me/KinoChannelo"
    )

    check_button = types.InlineKeyboardButton(
        "✅ تحققت من الاشتراك",
        callback_data="check"
    )

    keyboard.add(join_button)
    keyboard.add(check_button)

    bot.send_message(
        message.chat.id,
        "🎁 أهلاً بك في مسابقة كينو!\n\n"
        "اشترك في القناة أولاً ثم اضغط على زر التحقق.",
        reply_markup=keyboard
    )


# معالجة الضغط على زر التحقق
@bot.callback_query_handler(func=lambda call: call.data == "check")
def check_subscription(call):
    user_id = str(call.from_user.id)

    try:
        member = bot.get_chat_member(
            CHANNEL,
            call.from_user.id
        )

        if member.status in ["member", "administrator", "creator"]:

            if user_id in participants:
                bot.answer_callback_query(call.id)
                
                # هنا بنعدل الرسالة الأصلية ونحذف الأزرار عشان ما يضغطش تاني
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=f"✅ أنت مسجل بالفعل في المسابقة.\n\n🎟 رقم مشاركتك: {participants[user_id]}",
                    reply_markup=None # حذف الأزرار تماماً
                )
                return

            number = len(participants) + 1
            participants[user_id] = number
            save_data()

            bot.answer_callback_query(call.id)

            # هنا بنعدل الرسالة الأصلية لرسالة النجاح ونحذف الأزرار
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"🎉 تم تسجيلك بنجاح في المسابقة!\n\n🎟 رقم مشاركتك: {number}\n\n🍀 بالتوفيق!",
                reply_markup=None # حذف الأزرار تماماً
            )

        else:
            # تنبيه منبثق سريع فوق الشاشة دون إرسال رسالة شات جديدة
            bot.answer_callback_query(
                call.id, 
                text="❌ يجب الاشتراك في القناة أولاً قبل التحقق!", 
                show_alert=True # يعرض نافذة تنبيه للمستخدم
            )

    except Exception as e:
        try:
            bot.answer_callback_query(call.id)
        except:
            pass
            
        bot.send_message(
            call.message.chat.id,
            f"حدث خطأ:\n{e}"
        )


# معرفة عدد المشاركين (خاص بالآدمن)
@bot.message_handler(commands=["participants"])
def participants_count(message):
    if str(message.from_user.id) != ADMIN_ID:
        return

    bot.reply_to(
        message,
        f"👥 عدد المشاركين: {len(participants)}"
    )


# سحب الفائز (خاص بالآدمن)
@bot.message_handler(commands=["draw"])
def draw_winner(message):
    if str(message.from_user.id) != ADMIN_ID:
        return

    if len(participants) == 0:
        bot.reply_to(
            message,
            "❌ لا يوجد مشاركين حتى الآن."
        )
        return

    winner_id = random.choice(list(participants.keys()))
    winner_number = participants[winner_id]

    bot.send_message(
        message.chat.id,
        f"🎉 الفائز في المسابقة:\n\n"
        f"👤 ID: {winner_id}\n"
        f"🎟 رقم المشاركة: {winner_number}\n\n"
        f"🏆 مبروك!"
    )


# حذف جميع المشاركين (خاص بالآدمن)
@bot.message_handler(commands=["clear"])
def clear_participants(message):
    if str(message.from_user.id) != ADMIN_ID:
        return

    participants.clear()
    save_data()

    bot.reply_to(
        message,
        "🗑 تم حذف جميع المشاركين."
    )


# تشغيل البوت
print("✅ Bot is running...")
bot.infinity_polling()
