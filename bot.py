import os
from telegram import Update, InputFile
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

TOKEN = os.getenv("TOKEN")  # теперь токен берётся из переменной окружения
OWNER_ID = 8361899033  # твой user_id

# Словарь: message_id пересланного сообщения -> user_id отправителя
message_to_user = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_path = "Z:/Python310/Bot_TG/start_image.jpg"  # путь к картинке
    caption_text = (
        "Привет, сюда ты можешь скидывать свою шлюшку, я выложу ее на канал, "
        "подпись делай сам, удалять не буду, так что дело твоё. Также жду любые мысли и предложения https://t.me/+rsieXa5eeeY1NDMx - ссылка на этот канал😊https://t.me/+qMtdJk7g_iQ2NDIx - ссылка на чатик👅"
    )
    with open(photo_path, "rb") as photo_file:
        await update.message.reply_photo(photo=photo_file, caption=caption_text)

async def forward_to_owner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fwd = await context.bot.forward_message(
        chat_id=OWNER_ID,
        from_chat_id=update.message.chat_id,
        message_id=update.message.message_id
    )
    # Запоминаем, кто отправил исходное сообщение
    message_to_user[fwd.message_id] = update.message.chat_id
    await update.message.reply_text("Спасибо, сообщение доставлено.")

async def reply_from_owner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.chat_id != OWNER_ID:
        return  # Игнорируем чужие

    if not update.message.reply_to_message:
        await update.message.reply_text("Ты должен ответить на пересланное сообщение.")
        return

    replied_msg_id = update.message.reply_to_message.message_id
    if replied_msg_id not in message_to_user:
        await update.message.reply_text("Не могу найти пользователя для ответа.")
        return

    user_id = message_to_user[replied_msg_id]

    # Отправляем ответ (текст, фото, видео)
    if update.message.text:
        await context.bot.send_message(chat_id=user_id, text=update.message.text)
    elif update.message.photo:
        photo_file = update.message.photo[-1].file_id
        await context.bot.send_photo(chat_id=user_id, photo=photo_file, caption=update.message.caption or "")
    elif update.message.video:
        video_file = update.message.video.file_id
        await context.bot.send_video(chat_id=user_id, video=video_file, caption=update.message.caption or "")
    else:
        await update.message.reply_text("Поддерживаются только текст, фото и видео.")

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Chat(OWNER_ID) & filters.REPLY, reply_from_owner))
    app.add_handler(MessageHandler(filters.ALL, forward_to_owner))

    print("Бот запущен...")
    app.run_polling()
