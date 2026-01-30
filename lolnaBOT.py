import gspread
from oauth2client.service_account import ServiceAccountCredentials
from telegram.ext import Application, CommandHandler, MessageHandler, ConversationHandler, filters
from datetime import datetime

# إعداد Google Sheets
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(
    r"C:\Users\user\Desktop\lolnaBOT\credentials.json", scope
)
client = gspread.authorize(creds)

# افتح الشيت (تأكد إن الاسم مطابق)
sheet = client.open("TelegramData").sheet1

# 🧪 اختبار اتصال: إضافة صف تجريبي عند تشغيل البوت
try:
    sheet.append_row(["TEST_USER", "TestRiot#111", "TestNick", "TestDiscord#0000", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    print("✅ الاتصال بـ Google Sheets شغال وتمت إضافة صف تجريبي.")
except Exception as e:
    print("❌ خطأ في الاتصال بـ Google Sheets:", e)

# مراحل المحادثة
ASK_RIOT, ASK_NICKNAME, ASK_DISCORD = range(3)

async def start(update, context):
    user_id = str(update.message.from_user.id)
    users = sheet.col_values(1)  # العمود الأول فيه user_id

    if user_id in users:
        await update.message.reply_text("⚠️ بياناتك محفوظة مسبقاً، ما في داعي تدخلها مرة ثانية.")
        return ConversationHandler.END

    await update.message.reply_text(
        "انضم لقناة التيلقرام لتلقي اشعارات أي بطولة قادمة رابط القناة\n"
        "https://t.me/+O7WvlInGhtQxNTk8\n"
        "ادخل قروب الديسكورد لتشارك بالبطولة\n"
        "https://discord.gg/rHV3vJKuyw\n\n"
        
        "أول شيء: اكتب Riot ID الخاص بك."
    )
    return ASK_RIOT

async def ask_nickname(update, context):
    riot_id = update.message.text.strip()
    if not riot_id:
        await update.message.reply_text("رجاءً اكتب Riot ID صحيح.")
        return ASK_RIOT
    context.user_data["riot_id"] = riot_id
    await update.message.reply_text("تمام 👍\nاكتب الـ اللقب اللي بدك المعلق بناديكي فيه بالستريم  :")
    return ASK_NICKNAME

async def ask_discord(update, context):
    nickname = update.message.text.strip()
    if not nickname:
        await update.message.reply_text("رجاءً اكتب Nickname صحيح.")
        return ASK_NICKNAME
    context.user_data["nickname"] = nickname
    await update.message.reply_text("آخر خطوة 🙂\nاكتب Discord ID الخاص بك:")
    return ASK_DISCORD

async def save_data(update, context):
    discord_id = update.message.text.strip()
    if not discord_id:
        await update.message.reply_text("رجاءً اكتب Discord ID صحيح.")
        return ASK_DISCORD

    user_id = str(update.message.from_user.id)

    # تحقق إذا المستخدم موجود مسبقاً
    users = sheet.col_values(1)
    if user_id in users:
        await update.message.reply_text("⚠️ بياناتك محفوظة مسبقاً، ما في داعي تدخلها مرة ثانية.")
        return ConversationHandler.END

    # حفظ البيانات في Google Sheets مع طابع زمني
    sheet.append_row([
        user_id,
        context.user_data["riot_id"],
        context.user_data["nickname"],
        discord_id,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ])

    await update.message.reply_text(
        f"✅ شكراً! بياناتك انحفظت بنجاح:\n"
        f"- Riot ID: {context.user_data['riot_id']}\n"
        f"- Nickname: {context.user_data['nickname']}\n"
        f"- Discord ID: {discord_id}"
    )
    return ConversationHandler.END

async def cancel(update, context):
    await update.message.reply_text("تم إلغاء العملية.")
    return ConversationHandler.END

def main():
    app = Application.builder().token("8461098360:AAFJHvrV96Cb963380VRm6PBbRvmJjjTpSQ").build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            ASK_RIOT: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_nickname)],
            ASK_NICKNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_discord)],
            ASK_DISCORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_data)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(conv_handler)
    print("🚀 البوت شغال الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()