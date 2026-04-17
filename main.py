#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Телеграм Ретранслятор с Адресом и Хостнеймом
Исправлена проблема с обратными кавычками
"""

import asyncio
import re
import sys
from datetime import datetime
from telethon import TelegramClient, events
from config import *

# Кэш для чатов
chat_cache = {}

# Статистика
stats = {
    'processed': 0,
    'forwarded': 0,
    'ignored': 0,
    'errors': 0,
    'addresses_found': 0,
    'addresses_ignored': 0
}

def log(message, level="INFO"):
    """Красивый вывод логов"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    emoji = {
        "INFO": "📢",
        "SUCCESS": "✅",
        "ERROR": "❌", 
        "WARNING": "⚠️",
        "ADDRESS": "📍",
        "IGNORE": "🚫",
        "HOST": "🌐",
        "TRIGGER": "🎯"
    }.get(level, "📢")
    
    print(f"[{timestamp}] {emoji} {message}")

def extract_address(text):
    """Извлекает адрес кошелька после Wallet: (с учетом обратных кавычек)"""
    if not text:
        return None
    
    # Ищем паттерн Wallet: с возможными обратными кавычками
    match = re.search(r'Wallet:\s*`?\s*([T][a-zA-Z0-9]{33})', text)
    if match:
        address = match.group(1)
        if len(address) == 34:
            if address in IGNORED_ADDRESSES:
                stats['addresses_ignored'] += 1
                if VERBOSE_LOGGING:
                    log(f"🚫 Игнорирую токен: {address[:10]}...", "IGNORE")
                return None
            else:
                stats['addresses_found'] += 1
                if VERBOSE_LOGGING:
                    log(f"📍 Найден адрес: {address}", "ADDRESS")
                return address
    
    # Запасной вариант - ищем любой T-адрес
    any_address = re.search(r'([T][a-zA-Z0-9]{33})', text)
    if any_address:
        address = any_address.group(1)
        if len(address) == 34 and address not in IGNORED_ADDRESSES:
            stats['addresses_found'] += 1
            if VERBOSE_LOGGING:
                log(f"📍 Найден адрес (запасной): {address}", "ADDRESS")
            return address
    
    return None

def extract_hostname(text):
    """Извлекает hostname после Hostname: (с учетом обратных кавычек)"""
    if not text:
        return "Не указан"
    
    match = re.search(r'Hostname:\s*`?\s*([^\n`]+)', text, re.IGNORECASE)
    if match:
        hostname = match.group(1).strip()
        if VERBOSE_LOGGING:
            log(f"🌐 Найден hostname: {hostname}", "HOST")
        return hostname
    
    return "Не указан"

def select_template(text):
    """Выбирает шаблон по триггеру"""
    for template in MESSAGE_TEMPLATES:
        if re.search(template['trigger'], text, re.IGNORECASE):
            if VERBOSE_LOGGING:
                log(f"🎯 Выбран шаблон: {template['trigger']}", "TRIGGER")
            return template
    return None

def extract_data_by_patterns(text, patterns):
    """Извлекает данные по паттернам"""
    extracted = {}
    
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            if len(match.groups()) > 1:
                extracted[key] = match.group(1).strip()
                if key == 'amount' and len(match.groups()) >= 2:
                    extracted['currency'] = match.group(2).strip()
            else:
                extracted[key] = match.group(1).strip()
            if VERBOSE_LOGGING:
                log(f"  ✓ {key}: {extracted[key][:30]}...", "SUCCESS")
        else:
            extracted[key] = None
            if VERBOSE_LOGGING:
                log(f"  ✗ {key} не найден", "WARNING")
    
    return extracted

def format_message(original_text):
    """Форматирует сообщение по шаблону"""
    
    # Извлекаем адрес и hostname
    address = extract_address(original_text)
    hostname = extract_hostname(original_text)
    
    # Если адрес не найден - игнорируем
    if not address:
        return None
    
    # Создаем ссылку на блокчейн
    blockchain_link = f"https://tronscan.org/#/address/{address}"
    
    # Выбираем шаблон
    template = select_template(original_text)
    
    if template:
        # Извлекаем данные по паттернам
        extracted = extract_data_by_patterns(original_text, template.get('patterns', {}))
        
        # Добавляем служебные поля
        extracted['blockchain_link'] = blockchain_link
        extracted['address'] = address
        extracted['hostname'] = hostname
        
        # Если есть сумма, но нет валюты
        if 'amount' in extracted and extracted['amount'] and 'currency' not in extracted:
            currency_match = re.search(r'(USDT|TRX|BTC|ETH)', original_text)
            if currency_match:
                extracted['currency'] = currency_match.group(1)
        
        # Заменяем None на пустую строку
        for k, v in extracted.items():
            if v is None:
                extracted[k] = ""
        
        try:
            return template['template'].format(**extracted)
        except Exception as e:
            if VERBOSE_LOGGING:
                log(f"❌ Ошибка форматирования: {e}", "ERROR")
    
    # Возвращаем дефолтный шаблон
    return DEFAULT_TEMPLATE.format(
        address=address,
        hostname=hostname,
        blockchain_link=blockchain_link
    )

async def get_chat_entity(client, chat_identifier):
    """Получает entity чата с кэшированием"""
    if not ENABLE_CACHE:
        return await client.get_entity(chat_identifier)
    
    cache_key = str(chat_identifier)
    if cache_key not in chat_cache:
        try:
            chat_cache[cache_key] = await client.get_entity(chat_identifier)
        except Exception as e:
            log(f"❌ Ошибка загрузки чата {chat_identifier}: {e}", "ERROR")
            return None
    return chat_cache[cache_key]

async def print_stats():
    """Статистика каждую минуту"""
    while True:
        await asyncio.sleep(60)
        log(f"Статистика: всего {stats['processed']} | "
            f"отправлено {stats['forwarded']} | "
            f"адресов: {stats['addresses_found']} | "
            f"игнорировано токенов: {stats['addresses_ignored']} | "
            f"пропущено {stats['ignored']} | "
            f"ошибок {stats['errors']}")

async def main():
    client = TelegramClient('relay_session', API_ID, API_HASH)
    
    try:
        await client.start(phone=PHONE_NUMBER)
        me = await client.get_me()
        log(f"✅ Вход выполнен как {me.first_name}", "SUCCESS")
        
        # Получаем исходный чат
        try:
            source_entity = await client.get_entity(SOURCE_CHAT)
            chat_name = getattr(source_entity, 'title', SOURCE_CHAT)
            log(f"📡 Отслеживается: {chat_name}", "SUCCESS")
        except Exception as e:
            log(f"❌ Не найден исходный чат {SOURCE_CHAT}", "ERROR")
            return
        
        # Получаем целевой чат
        try:
            target_entity = await client.get_entity(TARGET_CHANNEL)
            target_name = getattr(target_entity, 'title', TARGET_CHANNEL)
            log(f"🎯 Отправляется в: {target_name}", "SUCCESS")
        except Exception as e:
            log(f"❌ Не найден целевой чат {TARGET_CHANNEL}", "ERROR")
            return
        
        log(f"📋 Загружено шаблонов: {len(MESSAGE_TEMPLATES)}")
        log("🚀 Система готова. Ожидание сообщений...")
        print("=" * 70)
        
        asyncio.create_task(print_stats())
        
        @client.on(events.NewMessage(chats=source_entity))
        async def handler(event):
            stats['processed'] += 1
            message = event.message
            
            if IGNORE_SELF_MESSAGES and event.out:
                stats['ignored'] += 1
                return
            
            # Получаем текст
            text = ""
            if message.text:
                text = message.text
            elif CHECK_CAPTIONS and message.caption:
                text = message.caption
            else:
                stats['ignored'] += 1
                return
            
            if VERBOSE_LOGGING:
                first_line = text.split('\n')[0][:50]
                log(f"📨 Получено: {first_line}...", "INFO")
            
            # Форматируем сообщение
            formatted_text = format_message(text)
            
            # Если не удалось отформатировать - пропускаем
            if not formatted_text:
                stats['ignored'] += 1
                if VERBOSE_LOGGING:
                    log(f"⏭ Нет адреса или это токен, пропускаю", "WARNING")
                return
            
            # Отправляем
            try:
                if SEND_DELAY > 0:
                    await asyncio.sleep(SEND_DELAY)
                
                await client.send_message(target_entity, formatted_text)
                stats['forwarded'] += 1
                
                if VERBOSE_LOGGING:
                    log(f"✅ Отправлено", "SUCCESS")
                
            except Exception as e:
                stats['errors'] += 1
                log(f"❌ Ошибка отправки: {e}", "ERROR")
        
        await client.run_until_disconnected()
        
    except KeyboardInterrupt:
        log("🛑 Остановка программы...", "WARNING")
    finally:
        await client.disconnect()
        log("\n" + "=" * 70)
        log("ИТОГОВАЯ СТАТИСТИКА:")
        log(f"  Всего обработано: {stats['processed']}")
        log(f"  Отправлено: {stats['forwarded']}")
        log(f"  Найдено адресов: {stats['addresses_found']}")
        log(f"  Игнорировано токенов: {stats['addresses_ignored']}")
        log(f"  Пропущено: {stats['ignored']}")
        log(f"  Ошибок: {stats['errors']}")

if __name__ == '__main__':
    print("=" * 70)
    print("     ТЕЛЕГРАМ РЕТРАНСЛЯТОР")
    print("     С адресом и хостнеймом")
    print("=" * 70)
    
    # Проверка конфигурации
    if API_ID == 1234567 or API_HASH == 'вставь_свой_api_hash_сюда':
        print("❌ Ошибка: Не заполнены API_ID или API_HASH!")
        sys.exit(1)
    
    if SOURCE_CHAT == '@имя_исходного_чата':
        print("❌ Ошибка: Не указан исходный чат!")
        sys.exit(1)
    
    if TARGET_CHANNEL == '@куда_пересылать':
        print("❌ Ошибка: Не указан целевой чат!")
        sys.exit(1)
    
    asyncio.run(main())