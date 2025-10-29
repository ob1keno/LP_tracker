import time
import json
from datetime import datetime
from krystal_api import KrystalAPI
from database import Database
from telegram_bot import TelegramBot
from config import CONFIG

class FinalBot:
    """Финальная версия бота для отслеживания LP позиций"""
    
    def __init__(self):
        self.api = KrystalAPI()
        self.db = Database()
        self.bot = TelegramBot()
        self.wallet_address = CONFIG['WALLET_ADDRESS']
        self.last_positions_count = 0
    
    def run(self):
        """Запуск основного цикла бота"""
        print("🚀 ЗАПУСК ФИНАЛЬНОГО БОТА KRYSTAL")
        print("=" * 70)
        print(f"Отслеживание кошелька: {self.wallet_address}")
        print(f"Интервал проверки: {CONFIG['POLLING_INTERVAL']} секунд")
        print("=" * 70)
        
        # Первоначальная проверка
        self.initial_check()
        
        # Основной цикл
        cycle = 0
        while True:
            try:
                cycle += 1
                print(f"\n🔁 Цикл {cycle} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                self.check_for_changes()
                
                print(f"⏳ Следующая проверка через {CONFIG['POLLING_INTERVAL']} секунд...")
                time.sleep(CONFIG['POLLING_INTERVAL'])
                
            except KeyboardInterrupt:
                print("\n⏹️ Бот остановлен пользователем")
                break
            except Exception as e:
                print(f"❌ Ошибка в основном цикле: {e}")
                time.sleep(CONFIG['POLLING_INTERVAL'])
    
    def initial_check(self):
        """Первоначальная проверка и настройка"""
        print("🔍 Первоначальная проверка...")
        
        # Получаем текущие позиции
        current_positions = self.api.get_open_positions(self.wallet_address)
        
        if not current_positions:
            print("❌ Не удалось получить позиции")
            return
        
        self.last_positions_count = len(current_positions)
        print(f"✅ Начальное состояние: {self.last_positions_count} открытых позиций")
        
        # Сохраняем начальный снимок
        self.db.save_snapshot(self.wallet_address, current_positions)
        print("💾 Начальный снимок сохранен в базу данных")
        
        # Отправляем приветственное сообщение
        welcome_message = f"""
🤖 <b>Krystal LP Tracker запущен!</b>

👤 Кошелек: {self.wallet_address[:8]}...{self.wallet_address[-6:]}
📊 Отслеживается: {self.last_positions_count} открытых позиций
⏰ Первая проверка: {datetime.now().strftime('%H:%M:%S')}

Бот будет уведомлять о изменениях в LP позициях.
        """
        self.bot.send_message(welcome_message)
    
    def check_for_changes(self):
        """Проверка изменений в позициях"""
        print("🔍 Проверяем изменения...")
        
        # Получаем текущие позиции
        current_positions = self.api.get_open_positions(self.wallet_address)
        
        if not current_positions:
            print("❌ Не удалось получить текущие позиции")
            return
        
        current_count = len(current_positions)
        print(f"📊 Текущее состояние: {current_count} позиций")
        
        # Получаем предыдущий снимок
        previous_positions = self.db.get_last_snapshot(self.wallet_address)
        
        if not previous_positions:
            print("📝 Предыдущий снимок не найден, сохраняем текущий")
            self.db.save_snapshot(self.wallet_address, current_positions)
            return
        
        # Сравниваем позиции
        changes = self.compare_positions(previous_positions, current_positions)
        
        # Обрабатываем изменения
        if changes:
            print(f"📢 Обнаружено изменений: {len(changes)}")
            self.process_changes(changes)
        else:
            print("✅ Изменений не обнаружено")
        
        # Сохраняем новый снимок
        self.db.save_snapshot(self.wallet_address, current_positions)
        self.last_positions_count = current_count
    
    def compare_positions(self, old_positions, new_positions):
        """Сравнивает два снимка позиций"""
        changes = []
        
        # Создаем словари для быстрого поиска
        old_dict = {pos['position_id']: pos for pos in old_positions}
        new_dict = {pos['position_id']: pos for pos in new_positions}
        
        # Находим новые позиции
        for pos_id in new_dict:
            if pos_id not in old_dict:
                changes.append(('new_position', new_dict[pos_id]))
        
        # Находим удаленные позиции
        for pos_id in old_dict:
            if pos_id not in new_dict:
                changes.append(('position_removed', old_dict[pos_id]))
        
        return changes
    
    def process_changes(self, changes):
        """Обрабатывает обнаруженные изменения"""
        for change_type, position_data in changes:
            self.send_notification(change_type, position_data)
    
    def send_notification(self, event_type, position_data):
        """Отправляет уведомление в Telegram"""
        message_data = {
            'wallet': self.wallet_address,
            'chain': position_data.get('chain', 'Unknown'),
            'protocol': position_data.get('protocol', 'Unknown'),
            'pool_name': position_data.get('pool_name', 'Unknown'),
            'value_usd': position_data.get('total_value_usd', 0),
            'tokens': position_data.get('tokens', []),
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }
        
        message = self.bot.format_position_message(event_type, message_data)
        
        if self.bot.send_message(message):
            print(f"✅ Уведомление отправлено: {event_type}")
        else:
            print(f"❌ Ошибка отправки: {event_type}")

def main():
    print("🎯 ФИНАЛЬНЫЙ БОТ ДЛЯ ОТСЛЕЖИВАНИЯ LP ПОЗИЦИЙ")
    print("=" * 70)
    
    bot = FinalBot()
    bot.run()

if __name__ == "__main__":
    main()