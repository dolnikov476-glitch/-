import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler, ContextTypes

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# States
SERVICE, DATE, TIME = range(3)

# Services list (example)
SERVICES = [
    "Стрижка",
    "Укладка",
    "Окрашивание",
    "Маникюр",
    "Педикюр",
    "Макияж",
    "Наращивание ресниц",
    "СПА-программа"
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start the conversation and ask for service."""
    user = update.effective_user
    await update.message.reply_html(
        f"Привет, {user.mention_html()}! 👋\n"
        "Я бот для записи на бьюти-процедуры.\n"
        "Выберите услугу, на которую хотите записаться:",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(service, callback_data=service)] for service in SERVICES]
        )
    )
    return SERVICE

async def service_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle service selection."""
    query = update.callback_query
    await query.answer()
    service = query.data
    context.user_data['service'] = service
    await query.edit_message_text(
        text=f"Вы выбрали: {service}\n"
             "Теперь введите дату записи в формате ДД.ММ.ГГГГ (например, 25.12.2026):"
    )
    return DATE

async def date_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle date input."""
    date_text = update.message.text.strip()
    # Simple validation
    parts = date_text.split('.')
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        await update.message.reply_text(
            "Неверный формат даты. Пожалуйста, введите дату в формате ДД.ММ.ГГГГ (например, 25.12.2026):"
        )
        return DATE
    day, month, year = parts
    if not (1 <= int(day) <= 31 and 1 <= int(month) <= 12 and len(year) == 4):
        await update.message.reply_text(
            "Пожалуйста, введите корректную дату. Формат: ДД.ММ.ГГГГ:"
        )
        return DATE
    context.user_data['date'] = date_text
    await update.message.reply_text(
        f"Выбрана дата: {date_text}\n"
        "Теперь введите время записи в формате ЧЧ:ММ (например, 14:30):"
    )
    return TIME

async def time_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle time input."""
    time_text = update.message.text.strip()
    # Simple validation
    parts = time_text.split(':')
    if len(parts) != 2 or not all(part.isdigit() for part in parts):
        await update.message.reply_text(
            "Неверный формат времени. Пожалуйста, введите время в формате ЧЧ:ММ (например, 14:30):"
        )
        return TIME
    hour, minute = parts
    if not (0 <= int(hour) <= 23 and 0 <= int(minute) <= 59):
        await update.message.reply_text(
            "Пожалуйста, введите корректное время. Формат: ЧЧ:ММ:"
        )
        return TIME
    context.user_data['time'] = time_text
    # Summary
    user_data = context.user_data
    await update.message.reply_text(
        f"✅ Запись оформлена!\n"
        f"Услуга: {user_data['service']}\n"
        f"Дата: {user_data['date']}\n"
        f"Время: {user_data['time']}\n"
        f"Спасибо за запись! Ждем вас.",
        reply_markup=ReplyKeyboardRemove()
    )
    # Clear user data for next booking
    context.user_data.clear()
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel the conversation."""
    await update.message.reply_text(
        "Запись отменена. Если захотите записаться снова, нажмите /start.",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END

def main() -> None:
    """Run the bot."""
    # Replace with your bot token
    token = "8944040742:AAHbK028kNHTA-ZimrY5-N8Wv1Kim4js0GU"
    
    application = Application.builder().token(token).build()
    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            SERVICE: [CallbackQueryHandler(service_selected)],
            DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, date_received)],
            TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, time_received)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    application.add_handler(conv_handler)
    
    # Run the bot until the user presses Ctrl-C
    logger.info("Bot started")
    application.run_polling()

if __name__ == "__main__":
    main()