# ============================================
# КОНФИГУРАЦИЯ ТЕЛЕГРАМ РЕТРАНСЛЯТОРА
# С АДРЕСОМ И ХОСТНЕЙМОМ
# ============================================

# === 1. ДАННЫЕ АККАУНТА (ЗАПОЛНИ ОБЯЗАТЕЛЬНО) ===
API_ID = 33089644  # Твой API ID с my.telegram.org
API_HASH = '116c65597be37837710c78c2e84c75d9'  # Твой API hash
PHONE_NUMBER = '+18129942798'  # Твой номер телефона

# === 2. ИСХОДНЫЙ ЧАТ (откуда пересылаем) ===
SOURCE_CHAT = '@NCtronbot'  # Например: '@some_channel' или ID

# === 3. ЦЕЛЕВОЙ ЧАТ (куда пересылаем) ===
TARGET_CHANNEL = '@NightmareNotificationsBot'  # Например: '@my_channel' или ID

# ============================================
# ШАБЛОНЫ СООБЩЕНИЙ
# ============================================

# Регулярка для поиска Tron адресов
TRON_ADDRESS_PATTERN = r'T[a-zA-Z0-9]{33}'

# Игнорируемые адреса (токены)
IGNORED_ADDRESSES = [
    'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t',  # USDT Token
]

# ===== ШАБЛОНЫ =====
MESSAGE_TEMPLATES = [
    # 1. Wallet Connected
    {
        'trigger': r'Wallet Connected',
        'template': """
🔗 **Новое подключение**

📍 Адрес: `{address}`
🌐 Домен: {hostname}
🔗 [Смотреть в блокчейне]({blockchain_link})

""",
        'patterns': {
            'address': r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})',
            'hostname': r'Hostname:\s*`?\s*([^\n`]+)',
        }
    },
    
    # 2. Insufficient TRX for Gas
    {
        'trigger': r'Insufficient TRX for Gas',
        'template': """
⚠️ **Недостаточно TRX**

💰 Сумма: {amount} {currency}
📍 Адрес: `{address}`
🌐 Домен: {hostname}
🔗 [Смотреть в блокчейне]({blockchain_link})

""",
        'patterns': {
            'amount': r'(\d+[\.,]?\d*)\s*(USDT|TRX)',
            'address': r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})',
            'hostname': r'Hostname:\s*`?\s*([^\n`]+)',
        }
    },
    
    # 3. User Tokens Withdrawn
    {
        'trigger': r'User Tokens Withdrawn',
        'template': """
💸 **Успешное списание средств**

💰 Сумма: {amount} {currency}
📍 Адрес: `{address}`
🔗 [Смотреть в блокчейне]({blockchain_link})

""",
        'patterns': {
            'amount': r'(\d+[\.,]?\d*)\s*(USDT|TRX)',
            'address': r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})',
            'hostname': r'Hostname:\s*`?\s*([^\n`]+)',
        }
    },
    
    # 4. Deposit Found
    {
        'trigger': r'Deposit Found',
        'template': """
✅ **Депозит обнаружен!**

💰 Сумма: {amount} {currency}
📍 Адрес: `{address}`
🔗 [Смотреть в блокчейне]({blockchain_link})

""",
        'patterns': {
            'amount': r'(\d+[\.,]?\d*)\s*(USDT|TRX)',
            'address': r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})',
            'hostname': r'Hostname:\s*`?\s*([^\n`]+)',
        }
    },
    
    # 5. New Approve Created
{
    'trigger': r'New Approve Created',
    'template': """
🔓 **Разрешение на списание средств получено!**

💰 Лимит авто-списания: {amount} {currency}
📍 Адрес: `{address}`
🌐 Домен: {hostname}
🔗 [Смотреть в блокчейне]({blockchain_link})

""",
    'patterns': {
        'amount': r'Withdraw Minimal:\s*\$?([\d,]+\.?\d*)',
        'currency': r'Token:\s*(\w+)\s*\(',
        'address': r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})',
        'hostname': r'Hostname:\s*`?\s*([^\n`]+)',
    }
},
    
    # 6. Approve Already Exists
{
    'trigger': r'Approve Already Exists',
    'template': """
⚠️ **Approve уже существует**
📍 Адрес: `{address}`
🌐 Домен: {hostname}
🔗 [Смотреть в блокчейне]({blockchain_link})

""",
    'patterns': {
        'hostname': r'Hostname:\s*`?\s*([^\n`]+)',
        'amount': r'Withdraw Minimal:\s*\$?([\d,]+\.?\d*)',
        'currency': r'Token:\s*(\w+)\s*\(',
        'address': r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})',
    }
},
]

# Шаблон по умолчанию (если ни один триггер не сработал)
DEFAULT_TEMPLATE = """
🔄 **Обработка данных**

📍 Адрес: `{address}`
🌐 Домен: {hostname}
🔗 [Смотреть в блокчейне]({blockchain_link})
"""

# ============================================
# ДОПОЛНИТЕЛЬНЫЕ НАСТРОЙКИ
# ============================================
IGNORE_SELF_MESSAGES = True      # Игнорировать свои сообщения
VERBOSE_LOGGING = True            # Подробные логи
CHECK_CAPTIONS = True             # Проверять подписи к фото/видео
ENABLE_CACHE = True               # Кэшировать чаты
SEND_DELAY = 0.5                  # Задержка между отправками