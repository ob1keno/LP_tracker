import time
import json
import sys
from datetime import datetime
from krystal_api import KrystalAPI
from database import Database
from telegram_bot import TelegramBot
from config import CONFIG

class MobileBot:
    """Версия бота оптимизированная для мобильного запуска"""
    
    def __init__(self):
        self.api = KrystalAPI()
        self.db = Database()
        self.bot = TelegramBot()
        self.wallet_address = CONFIG['WALLET_ADDRESS']
        self.polling_interval = CONFIG['POLLING_INTERVAL']
        
    def run(self):
        """Запуск мобильной версии бота"""
        print("📱 ЗАПУСК МОБИЛЬНОГО БОТА KRYSTAL")
        print("=" * 50)
        print(f"👤 Кошелек: {self.wallet_address}")
        print(f"⏰ Интервал: {self.polling_interval} сек ({self.polling_interval//60} мин)")
        print("=" * 50)
        
        # Отправляем стартовое сообщение
        start_msg = f"""
🤖 <b>Мобильный Krystal Bot запущен!</b>

👤 Кошелек: {self.wallet_address[:8]}...{self.wallet_address[-6:]}
⏰ Интервал проверки: {self.polling_interval//60} минут
📱 Запущено на мобильном устройстве

Бот будет уведомлять об изменениях в LP позициях.
        """
        self.bot.send_message(start_msg)
        
        cycle = 0
        last_success_time = datetime.now()
        
        while True:
            try:
                cycle += 1
                current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"\n🔄 Цикл {cycle} - {current_time}")
                
                # Проверяем изменения
                success = self.check_for_changes()
                
                if success:
                    last_success_time = datetime.now()
                    print(f"✅ Проверка завершена успешно")
                else:
                    print(f"⚠️ Проверка завершена с проблемами")
                
                # Рассчитываем оставшееся время до следующей проверки
                next_check = datetime.now().timestamp() + self.polling_interval
                next_check_time = datetime.fromtimestamp(next_check).strftime('%H:%M:%S')
                
                print(f"⏰ Следующая проверка в: {next_check_time}")
                print(f"💤 Ожидание {self.polling_interval} секунд...")
                
                # Ожидание с прогресс-баром
                self.wait_with_progress(self.polling_interval)
                
            except KeyboardInterrupt:
                print("\n🛑 Остановлено пользователем")
                stop_msg = f"🛑 <b>Krystal Bot остановлен</b>\n👤 Кошелек: {self.wallet_address[:8]}...{self.wallet_address[-6:]}"
                self.bot.send_message(stop_msg)
                break
            except Exception as e:
                print(f"❌ Критическая ошибка: {e}")
                error_msg = f"❌ <b>Ошибка в боте:</b>\n{str(e)[:200]}..."
                self.bot.send_message(error_msg)
                time.sleep(60)  # Ждем минуту перед повторной попыткой
    
    def wait_with_progress(self, seconds):
        """Ожидание с визуальным прогресс-баром"""
        interval = 1740  # Обновлять каждые 1740 секунд
        total_intervals = seconds // interval
        
        for i in range(total_intervals):
            time.sleep(interval)
            progress = (i + 1) * interval
            remaining = seconds - progress
            print(f"   ⏳ Осталось: {remaining//60} мин {remaining%60} сек")
    
    def check_for_changes(self):
        """Проверка изменений в позициях"""
        try:
            # Получаем текущие позиции
            current_positions = self.api.get_open_positions(self.wallet_address)
            
            if not current_positions:
                print("❌ Не удалось получить позиции")
                return False
            
            # Получаем предыдущий снимок
            previous_positions = self.db.get_last_snapshot(self.wallet_address)
            
            if not previous_positions:
                print("📝 Первый запуск - сохраняем снимок")
                self.db.save_snapshot(self.wallet_address, current_positions)
                return True
            
            # Сравниваем позиции
            changes = self.compare_positions(previous_positions, current_positions)
            
            # Обрабатываем изменения
            if changes:
                print(f"📢 Обнаружено изменений: {len(changes)}")
                self.process_changes(changes)
                
                # Отправляем сводку
                summary_msg = self.create_summary_message(changes, current_positions)
                self.bot.send_message(summary_msg)
            else:
                print("✅ Изменений не обнаружено")
            
            # Сохраняем новый снимок
            self.db.save_snapshot(self.wallet_address, current_positions)
            return True
            
        except Exception as e:
            print(f"❌ Ошибка при проверке: {e}")
            return False
    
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
            'profit_loss': position_data.get('profit_loss', 0),
            'unclaimed_fees': position_data.get('unclaimed_fees', 0),
            'apr': position_data.get('apr', 0),
            'tokens': position_data.get('tokens', []),
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }
        
        message = self.bot.format_position_message(event_type, message_data)
        
        if self.bot.send_message(message):
            print(f"✅ Уведомление отправлено: {event_type}")
        else:
            print(f"❌ Ошибка отправки: {event_type}")
    
    def create_summary_message(self, changes, current_positions):
        """Создает сводное сообщение об изменениях"""
        new_positions = [c[1] for c in changes if c[0] == 'new_position']
        removed_positions = [c[1] for c in changes if c[0] == 'position_removed']
        
        total_value = sum(p['total_value_usd'] for p in current_positions)
        
        message = f"""
📊 <b>Сводка изменений</b>

🆕 Новых позиций: {len(new_positions)}
🗑️ Закрытых позиций: {len(removed_positions)}
📈 Всего позиций: {len(current_positions)}
💰 Общая стоимость: ${total_value:,.2f}

⏰ Время: {datetime.now().strftime('%H:%M:%S')}
        """
        
        return message

def main():
    print("📱 МОБИЛЬНЫЙ БОТ KRYSTAL LP TRACKER")
    print("=" * 50)
    print("Оптимизирован для запуска на мобильных устройствах")
    print("=" * 50)
    
    bot = MobileBot()
    bot.run()

if __name__ == "__main__":
    main()