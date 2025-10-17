import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# КОНФИГУРАЦИЯ
BOT_TOKEN = "8201604401:AAGQ7REpV0ZSxWEeSSxIqFYm0dzrGveUJtE"

# Основной чат, куда пересылаем все сообщения
MAIN_CHAT_ID = -1002920389566  # Замените на ID основного чата

# Список чатов, которые слушаем (можно добавить несколько)
SOURCE_CHAT_IDS = [
    -1002976171299,  
    -1003189582593,
]

async def forward_to_main_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Пересылает сообщения из исходных чатов в основной чат"""
    try:
        message = update.message
        source_chat_id = update.effective_chat.id
        
        # Логируем полученное сообщение
        logger.info(f"📨 Получено сообщение из чата {source_chat_id}")
        
        # Создаем информационное сообщение о источнике
        try:
            source_chat = await context.bot.get_chat(source_chat_id)
            source_name = source_chat.title or "Неизвестный чат"
        except:
            source_name = f"Чат {source_chat_id}"
        
        # Пересылаем оригинальное сообщение
        
        # Добавляем подпись с источником (опционально)
        try:
            await context.bot.send_message(
                chat_id=MAIN_CHAT_ID,
                text=f"📬 Из: {source_name}",
                
            )
        except:
            pass  # Если не получилось отправить подпись - не страшно
        forwarded_msg = await message.forward(chat_id=MAIN_CHAT_ID)
        
        logger.info(f"✅ Сообщение {message.message_id} переслано в основной чат из {source_name}")
        
    except Exception as e:
        logger.error(f"❌ Ошибка при пересылке: {e}")

async def ignore_other_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Игнорирует сообщения из других чатов (кроме исходных)"""
    chat_id = update.effective_chat.id
    if chat_id not in SOURCE_CHAT_IDS and chat_id != MAIN_CHAT_ID:
        logger.debug(f"🔇 Игнорируем сообщение из чата {chat_id}")
    return  # Ничего не делаем

async def post_init(application: Application):
    """Действия после инициализации бота"""
    logger.info("🤖 Бот-аггрегатор запущен!")
    logger.info(f"📤 Основной чат: {MAIN_CHAT_ID}")
    logger.info(f"📥 Исходные чаты: {SOURCE_CHAT_IDS}")
    
    # Проверяем доступ к основному чату
    try:
        main_chat = await application.bot.get_chat(MAIN_CHAT_ID)
        logger.info(f"✅ Доступ к основному чату: {main_chat.title}")
    except Exception as e:
        logger.error(f"❌ Нет доступа к основному чату: {e}")
    
    # Проверяем доступ к исходным чатам
    for chat_id in SOURCE_CHAT_IDS:
        try:
            chat = await application.bot.get_chat(chat_id)
            logger.info(f"✅ Доступ к исходному чату {chat_id}: {chat.title}")
        except Exception as e:
            logger.error(f"❌ Нет доступа к исходному чату {chat_id}: {e}")

def main():
    """Основная функция"""
    try:
        # Создаем приложение
        application = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
        
        # Обработчик для исходных чатов - пересылаем в основной
        if SOURCE_CHAT_IDS:
            application.add_handler(MessageHandler(
                filters.Chat(chat_id=SOURCE_CHAT_IDS) & filters.ALL,
                forward_to_main_chat
            ))
        else:
            logger.warning("⚠️ Список исходных чатов пуст!")
        
        # Обработчик для всех остальных чатов - игнорируем
        application.add_handler(MessageHandler(
            ~filters.Chat(chat_id=SOURCE_CHAT_IDS) & filters.ALL,
            ignore_other_chats
        ))
        
        logger.info("🚀 Запуск бота-аггрегатора...")
        logger.info("💡 Бот слушает несколько чатов и пересылает в один основной")
        application.run_polling(drop_pending_updates=True)
        
    except Exception as e:
        logger.error(f"💥 Критическая ошибка: {e}")

if __name__ == "__main__":
    main()