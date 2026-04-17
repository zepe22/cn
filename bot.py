# -*- coding: utf-8 -*-
import logging
import re
import sys

print(f"Python версии: {sys.version}")
print("Начинаем заново...")

try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, MessageHandler, filters, ContextTypes
    import telegram
    print(f"Telegram bot версии: {telegram.__version__}")
except Exception as e:
    print(f"Ошибка импорта: {e}")
    sys.exit(1)

# ===== НАСТРОЙКИ =====
TOKEN = '8570259263:AAHHYSwN25UwyZV7_ospwENFX3b0UuomWTE'
YOUR_USER_ID = 8575454803
GROUP_ID = -1003815046398

TRIGGERS = {
    "Успешное списание средств": 7,
    "Депозит обнаружен!": 1292,
    "trust-aml.icu": 1193,
    "trustwallet-linkswft.cfd": 1090,
    "trust-invoice.icu": 1013
}

# Логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик сообщений - только из ЛС"""
    
    try:
        # Проверяем, что сообщение из личных сообщений (чат типа "private")
        if update.effective_chat.type != "private":
            print(f"⏩ Игнорируем сообщение из группы/канала: {update.effective_chat.type}")
            return
        
        # Проверяем, что сообщение от вашего USER_ID
        if update.effective_user.id != YOUR_USER_ID:
            print(f"⏩ Игнорируем сообщение от другого пользователя: {update.effective_user.id}")
            return
        
        # Получаем текст
        text = update.message.text
        if not text:
            return
            
        logger.info(f"📨 Получено в ЛС: {text[:100]}")
        print(f"📨 Получено в ЛС: {text[:100]}")
        
        # Поиск триггера
        found_trigger = None
        for trigger in TRIGGERS:
            if trigger in text:
                found_trigger = trigger
                break
                
        if not found_trigger:
            await update.message.reply_text("❌ Триггер не найден")
            return
        
        # 🔥 ИЩЕМ TRC20 АДРЕС (34 символа, буквы и цифры)
        trc20_address = None
        # Паттерн для TRC20 адреса (T + 33 символа)
        address_match = re.search(r'T[a-zA-Z0-9]{33}', text)
        if address_match:
            trc20_address = address_match.group(0)
            print(f"🔗 Найден TRC20 адрес: {trc20_address}")
        
        # Удаляем фразу с гиперссылкой
        clean_text = re.sub(r'🔗\s*\[.*?\]\(.*?\)', '', text)
        clean_text = re.sub(r'\[Смотреть в блокчейне\]\(.*?\)', '', clean_text)
        
        # Также удаляем сам URL если он есть в тексте (опционально)
        clean_text = re.sub(r'https?://\S+', '', clean_text)
        
        clean_text = clean_text.strip()
        
        if not clean_text:
            clean_text = "✅"
        
        # 🔥 СОЗДАЕМ КНОПКУ С ССЫЛКОЙ НА TRONSCAN
        reply_markup = None
        if trc20_address:
            # Формируем ссылку на TronScan
            tronscan_url = f"https://tronscan.org/#/address/{trc20_address}"
            keyboard = [[InlineKeyboardButton("👛 Wallet", url=tronscan_url)]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            print(f"🔗 Кнопка ведет на: {tronscan_url}")
        
        # Отправка в группу
        try:
            await context.bot.send_message(
                chat_id=GROUP_ID,
                text=clean_text,
                message_thread_id=TRIGGERS[found_trigger],
                reply_markup=reply_markup
            )
            print(f"✅ Отправлено в тему {TRIGGERS[found_trigger]}")
            
            if reply_markup:
                await update.message.reply_text("✅ Отправлено в тему! Кнопка с адресом добавлена")
            else:
                await update.message.reply_text("✅ Отправлено в тему! (адрес не найден)")
                
        except Exception as e:
            # Если не работает с темой
            await context.bot.send_message(
                chat_id=GROUP_ID,
                text=clean_text,
                reply_markup=reply_markup
            )
            print(f"✅ Отправлено в группу")
            
            if reply_markup:
                await update.message.reply_text("✅ Отправлено в группу! Кнопка с адресом добавлена")
            else:
                await update.message.reply_text("✅ Отправлено в группу! (адрес не найден)")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        logger.error(f"Ошибка: {e}")
        try:
            await update.message.reply_text(f"❌ {e}")
        except:
            pass

def main():
    """Запуск"""
    print("🚀 Запуск...")
    
    try:
        app = Application.builder().token(TOKEN).build()
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        print("✅ Бот запущен!")
        print(f"👤 Твой ID: {YOUR_USER_ID}")
        print(f"👥 Группа для отправки: {GROUP_ID}")
        print(f"🎯 Триггеры: {list(TRIGGERS.keys())}")
        print("🟢 Жду сообщения ТОЛЬКО в ЛС...")
        
        app.run_polling()
        
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")

if __name__ == '__main__':
    main()